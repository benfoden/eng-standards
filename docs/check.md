# Local quality checks

Use `bin/minder-check` with Python 3.10+, Git 2.37+ and a POSIX shell. Pass
the root of a local Git worktree with a commit. Only use trusted repositories
and commands. The tool prints JSON on stdout. Child output and errors go to
stderr. Keep evidence outside the worktree.

| Exit | Meaning |
| --- | --- |
| 0 | Completed checks passed, or the recorded proof is eligible |
| 1 | A run failed or timed out, lint found issues, or a handoff is needed |
| 2 | Invalid input, incompatible results, unavailable Git data or execution error |

## Measure a change

Run the same test command on two checkouts under comparable conditions.

```sh
bin/minder-check run --repo "$BEFORE" --repeat 10 --output "$PRIVATE/before.json" -- python3 -m unittest discover -s tests
bin/minder-check run --repo "$AFTER" --repeat 10 --output "$PRIVATE/after.json" -- python3 -m unittest discover -s tests
bin/minder-check compare "$PRIVATE/before.json" "$PRIVATE/after.json"
```

`run` executes the arguments following `--` directly in the supplied checkout.
It defaults to 10 sequential runs and `--timeout 900` seconds per run. A timeout
kills the command's process group. Ordinary failures and timeouts leave the
remaining repetitions enabled. The command and arguments appear in evidence,
so keep secrets out of them. `--output` writes the same JSON to a file relative
to the caller, replacing any prior contents.

Schema 1 records the checkout, full commit ID, dirty flag, command, timeout,
and each run's wall time in seconds, exit code and timeout flag. Summary
statistics include every run and report sample standard deviation (zero for
one sample). A changed HEAD between repetitions aborts measurement.

`compare` checks the recorded summaries against raw samples. It rejects failed
runs, unequal counts or timeouts, and command changes unless explicitly allowed
with `--allow-command-change`. Positive `delta_s` and `change_pct` mean a slower
median. A zero baseline yields a null percentage. Check `dirty`, `repo_changed`
and `command_changed` before attributing a difference to the code.

## Inspect history and added lines

```sh
bin/minder-check audit --repo . --days 30
bin/minder-check lint --repo .
bin/minder-check lint --repo . --base "$BASE" --rules "$RULES"
```

`audit` lists locally available commits reachable from HEAD within the last
30 days by default. It flags likely reverts by subject or Git's standard
revert message. It includes the current text of `todo-fix-slowness.md` and
`.minder/dev-friction.md` when present, skipping symlinks. The day limit
applies to commits. Treat the report as private.

`lint` compares the final worktree to `--base` (default HEAD), including
staged and unstaged changes and nonignored untracked text files. It reports
one-based line numbers for additions. Git determines rename and binary
detection for tracked files. Submodule contents are excluded. The built-in
`em-dash` rule catches U+2014. `comment-slop` checks comment prefixes for
AI self-identification, code placeholders and omitted-code boilerplate.

Optional rules use a case-sensitive `fnmatch` glob on the whole relative
path (`*` can cross directories) and Python regex search on each added line.
Use trusted, bounded patterns. Each rule needs a distinct ID. For example,

```json
{
  "boundaries": [
    {"id": "ui-storage", "path": "ui/*.py", "pattern": "^from storage import "}
  ]
}
```

## Decide whether to hand off

`bin/minder-check land --repo . --proof "$PROOF" --owned` evaluates a local
record. It never pushes, merges, calls a hosted service or writes a decision
to Git. Omit `--owned` for a human handoff. Use that flag only for a repository
you own and are authorized to land changes in.

Supply full lowercase commit IDs in place of each `HEAD_SHA`. Each status
must be `pass`, `fail` or `pending` with a nonempty evidence reference.

```json
{
  "sha": "HEAD_SHA",
  "ci": {"sha": "HEAD_SHA", "status": "pass", "evidence": "checks.log"},
  "runtime": {"sha": "HEAD_SHA", "status": "pass", "evidence": "runtime.json"},
  "review": {"sha": "HEAD_SHA", "status": "pass", "evidence": "review.md"},
  "gates": {
    "billing": false,
    "auth_secrets_prod": false,
    "destructive": false,
    "public_launch": false
  }
}
```

Set a gate to true if the change involves the corresponding category.

| Gate | Human approval required for |
| --- | --- |
| `billing` | Money, billing or paid limits |
| `auth_secrets_prod` | Authentication, IAM, secrets, Terraform or production deployments |
| `destructive` | Destructive operations, destructive migrations or irreversible deletion |
| `public_launch` | External or public-facing brand launches |

An `eligible` result requires ownership, a clean worktree, all records passing
at the current HEAD, and every gate explicitly false. Other valid records
return `handoff` with reasons. Missing or malformed data fails validation.
The caller must verify evidence and gate classifications independently.
The command checks the supplied declarations and does not authenticate their
source or open their references.

Run the CLI tests with `python3 -m unittest discover -s tests -p test_check.py -v`.
