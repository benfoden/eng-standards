"""Exercise the scheduler with disposable fixtures and a stand-in for minder-check."""

import fcntl
import json
import os
import shutil
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STUB = """#!/usr/bin/env python3
import json
import sys
from pathlib import Path

args = sys.argv[1:]
repo = Path(args[args.index('--repo') + 1])
settings = json.loads((repo / 'settings').read_text())
with (repo / 'calls').open('a') as log:
    print(json.dumps(args), file=log)
if args[0] == 'audit':
    print(json.dumps({'commits': [{'subject': 'SECRET'}], 'reverts': [], 'friction': {'a': 'SECRET'}}))
else:
    count = int(args[args.index('--repeat') + 1])
    failed = settings.get('failed', 0)
    path = Path(args[args.index('--output') + 1])
    path.write_text(json.dumps({'command': args, 'dirty': settings.get('dirty', False), 'timeout': 900,
        'summary': {'failed': failed, 'passed': count - failed, 'median_s': settings.get('time', 2)}}))
    print('SECRET', file=sys.stderr)
    sys.exit(1 if failed else 0)
"""


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = {"PATH": os.environ["PATH"], "HOME": str(self.root),
                    "XDG_CONFIG_HOME": str(self.root / "cfg"), "XDG_STATE_HOME": str(self.root / "state")}
        self.config = self.root / "cfg/minder/projects.json"
        self.config.parent.mkdir(parents=True)
        self.config.touch(mode=0o600)
        self.state = self.root / "state/minder/maintenance"
        self.repo = self.root / "private repo"
        self.repo.mkdir()
        self.settings = self.repo / "settings"
        self.settings.write_text("{}")
        self.project = {"name": "demo", "path": str(self.repo)}
        self.cli = self.root / "minder-maintain"
        shutil.copy2(ROOT / "bin/minder-maintain", self.cli)
        stub = self.root / "minder-check"
        stub.write_text(STUB)
        stub.chmod(0o700)

    def invoke(self, mode, code=0):
        result = subprocess.run([self.cli, mode], env=self.env, capture_output=True,
                                text=True, timeout=10)
        self.assertEqual(result.returncode, code, result)
        self.assertNotIn("SECRET", result.stdout + result.stderr)
        if code in (0, 1):
            path = Path(result.stdout.strip())
            self.assertEqual(path.parent, self.state)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            text = path.read_text()
            self.assertNotIn("SECRET", text)
            self.assertNotIn(str(self.repo), text)
            return json.loads(text)

    def test_only_configured_projects_and_explicit_test_argv(self):
        self.invoke("weekly", 2)
        self.config.write_text('{"projects":[]}')
        self.assertEqual(self.invoke("weekly")["projects"], {})
        self.assertFalse((self.repo / "calls").exists())
        self.config.write_text(json.dumps({"projects": [self.project]}))
        self.assertEqual(self.invoke("weekly")["projects"]["demo"]["commits_30d"], 1)
        self.assertEqual(json.loads((self.repo / "calls").read_text()),
                         ["audit", "--repo", str(self.repo), "--days", "30"])
        self.project["test"] = ["unit", "SECRET", "$(exit 1)"]
        self.config.write_text(json.dumps({"projects": [self.project]}))
        self.assertEqual(self.invoke("weekly")["projects"]["demo"]["passed"], 10)
        args = json.loads((self.repo / "calls").read_text().splitlines()[-1])
        self.assertEqual(args[args.index("--") + 1:], self.project["test"])

    def test_rolling_review_and_performance_baseline(self):
        self.project["test"] = ["unit"]
        self.config.write_text(json.dumps({"projects": [self.project]}))
        self.invoke("weekly")
        self.settings.write_text('{"failed":1}')
        mixed = self.invoke("weekly", 1)["projects"]["demo"]
        self.assertTrue(mixed["mixed_results"])
        self.assertNotIn("median_change_pct", mixed)
        self.settings.write_text('{"time":3}')
        self.assertEqual(self.invoke("weekly")["projects"]["demo"]["median_change_pct"], 50)
        self.settings.write_text('{"time":4, "dirty":true}')
        self.assertNotIn("median_change_pct", self.invoke("weekly")["projects"]["demo"])
        calls = (self.repo / "calls").read_bytes()
        summary = self.invoke("monthly")["projects"]["demo"]
        self.assertEqual(summary["mixed_weeks"], 1)
        self.assertEqual(summary["latest_commits_30d"], 1)
        self.assertEqual(summary["latest_change_pct"], 50)
        self.assertEqual((self.repo / "calls").read_bytes(), calls)
        self.project["test"] = ["other"]
        self.config.write_text(json.dumps({"projects": [self.project]}))
        self.assertNotIn("median_change_pct", self.invoke("weekly")["projects"]["demo"])

    def test_history_metadata_only_across_schemas(self):
        t3, goose = self.root / "t3 data?.sqlite", self.root / "goose.db"
        with sqlite3.connect(t3) as db:
            db.executescript("""
                CREATE TABLE orchestration_v2_projection_runs(requested_at, status, payload);
                INSERT INTO orchestration_v2_projection_runs VALUES
                    (datetime('now'), 'failed', 'SECRET'),
                    (unixepoch('now') * 1000, 'cancelled', 'SECRET'),
                    (unixepoch('now','-60 days'), 'SECRET', 'SECRET'),
                    (unixepoch('now','-181 days'), 'error', 'SECRET');
                CREATE TABLE agent_feedback(created_at, error_code);
                INSERT INTO agent_feedback VALUES(datetime('now'), 'SECRET');
                CREATE VIEW projection_threads AS SELECT 'SECRET' AS created_at;
                CREATE TABLE messages(content TEXT);
                INSERT INTO messages VALUES ('SECRET');
            """)
        db.close()
        with sqlite3.connect(goose) as db:
            db.executescript("""
                CREATE TABLE sessions(id TEXT, created_at DATETIME, total_tokens INTEGER, description TEXT);
                INSERT INTO sessions VALUES('SECRET', datetime('now'), 50001, 'SECRET');
                CREATE TABLE messages(session_id, content_json);
                INSERT INTO messages VALUES('SECRET', 'SECRET');
            """)
        db.close()
        self.config.write_text(json.dumps({"history": {"t3": str(t3), "goose": str(goose)}}))
        before = [path.read_bytes() for path in (t3, goose)]
        report = self.invoke("history")["history"]
        metrics = report["t3"]["metrics"]
        runs = metrics["orchestration_v2_projection_runs"]
        self.assertEqual(runs["30d"], {"total": 2, "failed": 1, "interrupted": 1})
        self.assertEqual(runs["180d"]["total"], 3)
        self.assertNotIn("projection_threads", metrics)
        self.assertEqual(len(report["t3"]["eval_candidates"]), 3)
        self.assertEqual(report["goose"]["eval_candidates"][0]["signal"], "high_token_sessions")
        self.assertEqual(before, [path.read_bytes() for path in (t3, goose)])

    def test_history_sees_uncheckpointed_wal(self):
        path = self.root / "live.sqlite"
        db = sqlite3.connect(path)
        self.addCleanup(db.close)
        db.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE projection_threads(created_at TEXT);
            INSERT INTO projection_threads VALUES(datetime('now'));
        """)
        self.config.write_text(json.dumps({"history": {"t3": str(path)}}))
        data = self.invoke("monthly")["history"]["t3"]
        self.assertTrue(data["wal_present"])
        self.assertEqual(data["metrics"]["projection_threads"]["30d"]["total"], 1)

    def test_missing_and_unknown_databases_fail_closed(self):
        missing = self.root / "absent.sqlite"
        unknown = self.root / "unknown.db"
        with sqlite3.connect(unknown) as db:
            db.execute("CREATE TABLE messages(payload)")
        db.close()
        self.config.write_text(json.dumps({"history": {"t3": str(missing), "goose": str(unknown)}}))
        report = self.invoke("history", 1)
        self.assertTrue(all("error" in v for v in report["history"].values()))
        self.assertFalse(missing.exists())

    def test_reject_bad_config_and_overlap(self):
        for invalid in [{"test": "sh SECRET"}, {"test": []}, {"name": "../bad"},
                        {"path": "relative"}, {"command": ["sh"]}]:
            self.config.write_text(json.dumps({"projects": [self.project | invalid]}))
            self.invoke("weekly", 2)
        self.config.write_text(json.dumps({"projects": [self.project]}))
        self.config.chmod(0o666)
        self.invoke("weekly", 2)
        self.config.chmod(0o600)
        self.state.mkdir(parents=True, mode=0o700, exist_ok=True)
        with (self.state / "maintenance.lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.invoke("weekly", 75)
        self.assertFalse((self.repo / "calls").exists())
