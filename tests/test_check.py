"""End-to-end tests in disposable local Git repositories."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).resolve().parents[1] / "bin" / "minder-check"


class Check(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.repo = self.work / "repo with spaces"
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                        HOME=str(self.work), XDG_CONFIG_HOME=str(self.work))
        self.git("init", "-q")
        self.legacy = "legacy \u2014\n" + "unchanged" * 20 + "\n"
        (self.repo / "tracked").write_text(self.legacy)
        self.git("add", "tracked")
        self.git("commit", "-qm", "start")
        self.head = self.git("rev-parse", "HEAD")

    def git(self, *args, **extra):
        return subprocess.check_output(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid", *args],
            cwd=self.repo, env={**self.env, **extra}, text=True).strip()

    def cli(self, command, *args, expected=0):
        argv = [CHECK, command]
        if command != "compare":
            argv.extend(["--repo", self.repo])
        result = subprocess.run([*argv, *args], capture_output=True, text=True, timeout=20,
                                cwd=self.work, env=self.env)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        if expected == 2:
            self.assertNotIn("Traceback", result.stderr)
            self.assertIn("error:", result.stderr)
            return result.stderr
        return json.loads(result.stdout)

    def file(self, name, value):
        path = self.work / name
        path.write_text(json.dumps(value))
        return path

    def test_run_literal_args_and_repetition(self):
        literal = "$(touch bad)"
        result = self.cli("run", "--output", "sample.json", "--", sys.executable, "-c",
                          "import sys; print('noise'); assert sys.argv[1] == '$(touch bad)'", literal)
        self.assertFalse((self.repo / "bad").exists())
        self.assertEqual(result, json.loads((self.work / "sample.json").read_text()))
        self.assertEqual(result["summary"]["passed"], 10)
        self.assertEqual(result["sha"], self.head)
        self.assertFalse(result["dirty"])
        self.assertTrue(all(run["duration_s"] > 0 for run in result["runs"]))
        self.cli("run", "--repeat", "0", "--", "unused", expected=2)
        self.cli("run", "--repeat", "1", "unused", expected=2)
        self.cli("run", "--repeat", "1", "--", "missing-minder-executable", expected=2)

    def test_flake_and_timeout(self):
        script = ("from pathlib import Path; marker = Path('marker'); "
                  "first = not marker.exists(); marker.touch(); raise SystemExit(7 if first else 0)")
        result = self.cli("run", "--repeat", "2", "--output", "flake", "--", sys.executable,
                          "-c", script, expected=1)
        self.assertEqual([r["exit_code"] for r in result["runs"]], [7, 0])
        self.assertEqual(result["summary"]["failed"], 1)
        self.assertTrue(result["dirty"])
        self.cli("compare", "flake", "flake", expected=2)
        result = self.cli("run", "--repeat", "1", "--timeout", "1", "--", sys.executable,
                          "-c", "import time; time.sleep(60)", expected=1)
        self.assertTrue(result["runs"][0]["timed_out"])
        self.assertNotEqual(result["runs"][0]["exit_code"], 0)

    def test_compare(self):
        data = self.cli("run", "--repeat", "1", "--output", "before", "--", sys.executable, "-V")
        result = self.cli("compare", "before", "before")
        self.assertEqual(result["change_pct"], 0)
        self.assertFalse(result["command_changed"])
        data["command"][-1] = "--version"
        data["repo"] += "2"
        data["dirty"] = True
        self.file("after", data)
        self.cli("compare", "before", "after", expected=2)
        result = self.cli("compare", "before", "after", "--allow-command-change")
        self.assertTrue(result["command_changed"] and result["repo_changed"] and result["dirty"])
        data["timeout"] += 1
        self.cli("compare", "before", self.file("after", data), "--allow-command-change", expected=2)
        data["summary"]["passed"] = 5
        self.cli("compare", "after", self.file("invalid", data), expected=2)

    def test_audit_dates_and_notes(self):
        date = "2000-01-01T09:00:00Z"
        self.git("commit", "--allow-empty", "-qm", "old", GIT_COMMITTER_DATE=date)
        self.git("commit", "--allow-empty", "-qm", "Undo", "-m", f"This reverts commit {self.head}.")
        (self.repo / "todo-fix-slowness.md").write_text("slow")
        (self.repo / ".minder").mkdir()
        (self.repo / ".minder/dev-friction.md").symlink_to(self.file("outside", {}))
        result = self.cli("audit")
        self.assertEqual(result["days"], 30)
        self.assertEqual([c["subject"] for c in result["commits"]], ["Undo", "start"])
        self.assertEqual(result["reverts"], [result["sha"]])
        self.assertEqual(result["friction"], {"todo-fix-slowness.md": "slow"})

    def test_lint_added_lines_only(self):
        self.assertEqual(self.cli("lint")["findings"], [])
        self.git("mv", "tracked", "renamed")
        self.assertEqual(self.cli("lint")["findings"], [])
        self.git("commit", "-qm", "move")
        name = 'quote" tab\t'
        (self.repo / name).write_text("+++ marker \u2014\n")
        self.git("add", name)
        self.git("commit", "-qm", "new")
        (self.repo / "renamed").write_text(self.legacy + "// Your code goes here\n")
        self.git("add", "renamed")
        with (self.repo / "renamed").open("a") as f:
            f.write("++ \u2014\nimport private\n")
        (self.repo / "new.py").write_text("import private\n")
        (self.repo / "blob").write_bytes(b"\0" + "\u2014".encode())
        (self.repo / "link").symlink_to(self.repo / "new.py")
        rules = {"boundaries": [{"id": "import", "path": "*.py", "pattern": "^import private"}]}
        result = self.cli("lint", "--base", self.head, "--rules", self.file("rules", rules), expected=1)
        self.assertCountEqual([(i["rule"], i["path"], i["line"]) for i in result["findings"]],
                              [("em-dash", name, 1), ("comment-slop", "renamed", 3),
                               ("em-dash", "renamed", 4), ("import", "new.py", 1)])
        self.cli("lint", "--base", "--help", expected=2)
        self.cli("lint", "--rules", self.file("bad", {"boundaries": [False]}), expected=2)

    def proof(self):
        record = dict(sha=self.head, status="pass", evidence="local result")
        gates = dict(billing=False, auth_secrets_prod=False, destructive=False, public_launch=False)
        return dict(sha=self.head, gates=gates, ci=record.copy(), runtime=record.copy(), review=record.copy())

    def land(self, proof, expected=1):
        return self.cli("land", "--proof", self.file("proof", proof), "--owned", expected=expected)

    def test_eligibility_requires_ownership_and_all_gates_clear(self):
        self.assertEqual(self.land(self.proof(), 0)["decision"], "eligible")
        self.assertEqual(self.cli("land", "--proof", "proof", expected=1)["decision"], "handoff")
        for gate in self.proof()["gates"]:
            proof = self.proof()
            proof["gates"][gate] = True
            self.assertIn(gate, self.land(proof)["reasons"])
        self.assertEqual(self.git("rev-parse", "HEAD"), self.head)
        self.assertEqual(self.git("status", "--porcelain"), "")
        (self.repo / "extra").touch()
        self.assertIn("dirty worktree", self.land(self.proof())["reasons"])

    def test_stale_partial_and_invalid_proof(self):
        for name in ("ci", "review", "runtime"):
            for field, value, expected in (("sha", "1" * 40, 1), ("status", "pending", 1),
                                           ("status", "fail", 1), ("status", True, 2),
                                           ("evidence", " ", 2), ("sha", "HEAD", 2)):
                with self.subTest(name=name, field=field, value=value):
                    proof = self.proof()
                    proof[name][field] = value
                    self.land(proof, expected)
            proof = self.proof()
            del proof[name]
            self.land(proof, 2)
        proof = self.proof()
        proof["gates"]["billing"] = 0
        self.land(proof, 2)
        duplicate = self.work / "duplicate"
        duplicate.write_text('{"sha": 1, "sha": 2}')
        self.assertIn("duplicate JSON", self.cli("land", "--proof", duplicate, expected=2))
        self.git("commit", "--allow-empty", "-qm", "next")
        self.assertIn("stale proof", self.land(self.proof())["reasons"])

    def test_repository_root_required(self):
        nested = self.repo / "nested"
        nested.mkdir()
        self.assertIn("worktree root", self.cli("audit", "--repo", nested, expected=2))


if __name__ == "__main__":
    unittest.main()
