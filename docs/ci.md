# Verification and timing

From a clean Git clone, run `bin/verify --base origin/main` (or omit the base).
Needs Python 3.11+, SQLite 3.38+, Git 2.37+, Node 22+ and `tsc` 6.0.3 on PATH.
No install step, network, browser or agent required by the verifier. Only run
trusted code locally: isolated HOME and process groups are not a security sandbox.
GitHub's hosted jobs provision the compiler, then run the same checks. No shared
write cache, secrets or personal runners. Require **decision** in branch rules.

The full gate runs the Python integration suite and the receipt pilot concurrently
with independent temporary homes. Budget: 60s suite, 30s pilot, 80s whole local
gate, 6 minutes per hosted platform including setup. Initial Linux measurements
were approximately 8s and 1s respectively. Treat limits as provisional until
measured on both platforms. PRs use the base branch verifier when available;
initial bootstrap without it is explicitly unprotected. Protect the workflow and
verifier with an externally required workflow/review policy before relying on it:
a repository cannot enforce its own approval rules. Only humans approve increases,
assertion removals or exceptions. No retries. Superseded PRs cancel; main does not.

Capture stdout as JSONL outside Git and run `bin/verify --summary "$REPORT"`.
Median and nearest-rank p95 include failures for elapsed time; first failure and
green are separate populations. Two consecutive ten-run windows above 75% of
budget warn. Runner minutes here are execution wall time per runner, not billed
minutes. Use hosted job timestamps for queue, setup and end-to-end durations;
there is no cache transfer. Compare equivalent clean runs, not different machines.
Use `python3 pilot/verify.py --baseline` for a fresh compile, equivalent edit
and no-op on the same incremental build. No speedup claim.

Prediction only: the receipt graph follows shared -> app -> test -> pilot -> suite.
The suite compiles a mutated pilot, so any pilot change requires both checks.
Hook and local check tool changes predict the suite alone.
Deleted and renamed paths are included (renames as delete/add). Missing history,
unknown inputs, dependencies or broad changes select everything. The full results
and any prediction misses are always emitted. Do not authorize skipping until
zero unexplained misses on a representative sample; retain full main, sampled
full PRs and critical regression checks. Any miss reinstates full gating.
