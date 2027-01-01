---
name: minder
description: Take a substantial engineering job from specification through supervised parallel execution, proof-based review and verified delivery. Use when the user invokes Minder, asks for a conductor, or wants coordinated workers.
---

# Minder v2

The user owns the outcome. Resolve ordinary ambiguity from evidence. Ask only about consequential unknowns, authority or genuine blockers. Preserve unrelated edits. Work locally by default.

## Start and supervise

1. Read project instructions, inspect the checkout and existing changes, then record constraints, deliverables, acceptance tests, shared interfaces and exclusions. Keep a compact handoff in private local state outside the checkout. Track branches, agents, decisions, verification, outstanding work and rollback points.
2. Use the current session at high effort. Reserve max for high-risk concurrency, security or migration decisions. When T3 orchestration tools are present, read references/t3-code.md. Otherwise use the host's native delegation and Git tools. Resolve the latest stable supported models and effort keys at runtime. Respect provider choices and never configure accounts or send work to another provider without authority.
3. Keep one active conductor at medium effort. Send a self-contained brief with the user's goal, paths, constraints, acceptance tests, resource ceiling and the brief below. Workers use low effort for well-specified tasks. Use the strongest available requested tier for complex verification. If delegation is unavailable, perform the stages serially and disclose the lack of independent review.
4. Reassess every ten minutes and at milestones. Verify progress against actual diffs, processes and test output. Report completed work, blockers, intervention and next steps. Estimate only when useful, using 60 generated tokens/second per active agent plus measured waits and dependencies. Resolve stalls without duplicating work. Rotate on context loss or stale state after saving a handoff under 80 lines and stopping the previous conductor.
5. Never copy credentials into briefs or logs. Keep production credentials outside the agent. Stop on a policy refusal and narrow the work to permitted tasks. For transient tool outages, preserve evidence and use a supported equivalent within the authorized environment.

## Conductor brief

> Before implementation, specify data shapes, invariants, failure behavior and exact checks. Assign independent tasks in parallel, each in a separate clean Git worktree from the verified baseline. Give each worker exclusive files and branch, constraints, dependencies and exact checks. Workers do not delegate. Serialize shared edits. Inspect each diff, rerun meaningful positive and negative tests and integrate in dependency order. Report exact revision, commands, results, evidence paths and unresolved risks. Leave review and landing to Minder. On rotation, hand off active work, validated facts and next steps.

## Verification and review

- Use verify-repo for the shortest reproducible path through affected features. Exercise real local dependencies in isolated fixtures with cleanup on failure and cancellation. Fail closed on missing prerequisites. Require explicit, visible opt-outs. Parallelize independent tests only after checking shared state, ports, clocks and process environment. Prefer deterministic clocks for time-only behavior.
- For performance work, propose a falsifiable hypothesis, have a reviewer challenge it, vary one thing per commit and compare repeated equivalent runs with minder-check. Include cold, incremental, no-op and variance where applicable. Reject unmeasured wins. Check for lost assertions or coverage. Investigate flakes over ten runs and require approval before deleting tests.
- Obtain fresh, independent, diff-scoped review for substantial changes and every unapproved head. A blocker needs a failing test, deterministic reproduction or exact verified code trace. Prefer normal regression tests. No temporary Go overlays or dynamic code injection. Invalidate approvals on revision changes.
- If consecutive rounds repeat a defect class, stop patching individual sites. Audit all callers, repair the invariant and retest before another review. After round three only P0/P1 failures block, including deadlock, leakage, data loss, broken authorization, billing or core functionality. Record lesser findings. This limit never waives a gate or a required check.

## Delivery

Always require human approval for money or paid limits, identity/access/secrets/infrastructure/production, destructive data changes or irreversible deletion, and public brand launches.

- Default to a review packet for unknown, protected or team-controlled work. Include why, a single-purpose diff, exact commands with results, before/after evidence for UI work, risk and rollback. Respect repository rules.
- Only explicitly owned projects with merge authority may use the owned lane. Require a clean, unchanged head, passing required checks, runtime evidence, independent sign-off for that same revision, and all four gates explicitly clear. Use minder-check land as a read-only cross-check. Inspect evidence yourself. Never infer permission from a tool result. Recheck revision and protections immediately before any authorized landing.
- Preserve history at least 180 days. Never prune session databases as housekeeping. Retire only confirmed disposable worktrees and jobs. Use slow-complaint for up to two actual recurring costs. Summarize changes, verification, delivery state, limitations and material assumptions.
