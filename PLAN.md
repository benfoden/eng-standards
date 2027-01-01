# Portable engineering setup | working plan v0.3

**Goal:** On a fresh Mac or Linux machine, install the same engineering habits and tools, open a repo, and prove a change works. On explicitly authorized personal repos, aim for zero routine human PR review. A teammate or CI runner should be able to verify the same change without installing my personal environment.

This is a design draft, not an agent instruction file or permission to act. [Engineering standards](eng-standards.md) remain the current contract. Nothing below requires enrolling a project, changing global settings or granting merge access.

## What the bundle owns

| Layer | Contents | Boundary |
| --- | --- | --- |
| Shared standards | Short engineering principles, testable rules and portable checks | No machine paths, vendor commands or personal preferences in the core |
| Project profiles | Web/TypeScript first, then Go services, CLIs, libraries and extensions as needed | Supply defaults and fixtures. The project owns its commands, exceptions and CI |
| Optional workflow | Minder, verification and maintenance skills, reusable Git guards | Install by choice. Never impose personal defaults on a team repo |
| Adapters | Default: T3 Code with Goose. Other harnesses can use the same standards, skills and checks | Keep orchestration, browser, packaging and scheduling differences here |
| Private local state | Personal rules, provider mappings, project allowlist, permissions, credential references, resource limits, evidence, history, backups | Outside the checkout, even for ignored files. Empty allowlist by default. No agent-held production credentials |

One public source for reusable code and sanitized examples, not a mirror of a home directory. Start with the existing Python installer, Git hooks, five first-party skills and `minder-*` tools. Review provenance, licenses, paths and sensitive content before importing selected files with their tests. Do not import local Git history, private reports or upstream skill trees wholesale. Keep existing command names until a replacement earns its cost.

## Default harness and provider selection

Use **T3 Code for orchestration and Goose as the default harness**. These are adapter choices, not prerequisites for the standards, project checks or CI. Shared workflows request roles such as implementer and reviewer. A private machine profile binds those roles to authorized providers and models. Do not hardcode account names, instance IDs or model versions in shared skills.

Start with separate Goose instances in T3 Code for each LLM source that needs independent selection. Reuse an instance for models from the same source when possible. This does not require separate binary installs. Consider consolidating only when the installed integration can select a source per task, keep concurrent sessions independent and report the actual provider and model. Test with two simultaneous roles and an unavailable source: neither task may change the other's selection or silently switch providers. A missing reviewer means the review remains outstanding.

## Two independent ways to use it

**New machine.** A read-only `doctor` identifies existing owners of links, Git hooks, settings and scheduled jobs. A plan shows exactly what would change for selected components. Apply only that plan, back up prior state and record what the installer owns. A second apply makes no changes. Uninstall restores only owned, unchanged entries and reports conflicts. Keep the previous installation usable through migration and rollback. Updating a working checkout must not silently change active hooks or skills: activate a tested revision explicitly.

**New project.** Start with its existing scripts and CI. Map one critical user journey to its entry point, fixture, command, expected outcome and proof. Give it one native verification entry point that runs locally and in CI from a clean clone. Keep project instructions to exceptions and pointers. No absolute home-directory includes, mandatory agent runtime or second task runner. Enrollment for scheduled work or landing is a separate private decision, never granted by repository content.

## What happens on a change

1. **Put each rule where it works best.** Prefer architecture and typed interfaces, then static checks with actionable failures, then runtime evidence. Reserve prose for judgment. After two occurrences of a mistake, look for one durable fix and delete the redundant reminder.
2. **Keep the edit loop short.** Format, lint and typecheck touched code. No new pre-commit test suite. Optional `pre-push` and `commit-msg` guards catch direct default-branch pushes and U+2014 while preserving existing hooks. CI and branch protections remain authoritative.
3. **Prove behavior.** Spend most verification effort on real boundaries: isolated Postgres, browser flows, deterministic clocks or property checks where useful. Fail visibly on missing prerequisites, clean up on interruption, and demonstrate that a deliberate regression fails. UI work gets background desktop/mobile checks, accessibility evidence and before/after images kept out of Git.
4. **Scale only substantial jobs.** Small work stays single-agent. Minder supervises one conductor who states data shapes, invariants and exact checks before dispatch. Workers own isolated changes; serialize overlaps. Limit parallelism by available memory and disk, reserving space for builds and browsers. Resolve supported models and effort at runtime. Prefer an authorized independent provider for review. Handle outages separately from policy stops; never reroute to evade a restriction.
5. **Review evidence, not taste.** A blocker needs a failing test, reproducible command or verified code trace. Two consecutive rounds finding the same class trigger a whole-invariant fix. After round three, defer lesser issues; serious defects, missing evidence, failed checks and approval gates still block. Bind review and runtime evidence to the exact head. A new head invalidates prior approval.

## Fast CI without weaker checks

Optimize time from push to the first actionable failure and to a trustworthy green result. Track both at median and p95, plus runner minutes per change. Separate queue, setup, cache transfer and execution time. Optimize the longest chain of dependent work, not the sum of parallel jobs. Cancel superseded PR runs, never required release work.

**Do first, on existing hardware:**

- Give each check and the whole PR a hard time limit based on measured healthy runs with headroom. Warn on sustained p95 drift before hitting the limit. A timeout fails the check. Enforce limits from protected policy outside the candidate diff. Only a human can approve increases or exceptions. Splitting a job, retrying it or dropping assertions must not evade the budget.
- Run independent lint, type, build and test jobs concurrently within measured CPU, memory and I/O limits. Isolate databases, ports and output directories. Use recent durations to distribute long tests across workers first, then fill gaps with short ones. Keep cheap high-signal failures early.
- Replace fixed sleeps used for synchronization with bounded waits for observable events. Use controlled clocks for time-dependent behavior. Report the last observed state on timeout.

**Prove what can be skipped:**

1. Keep the full PR gate as the default. From the merge base, select affected targets and all downstream consumers using the project's dependency graph, including generated inputs and test fixtures. Account for deletions and renames. Run everything on missing history, uncertain dependencies or broad changes such as lockfiles, shared configuration or CI logic.
2. Always run one required decision check. Record the base, head, selected checks and reasons for exclusions. Missing results are not passes. First predict selections alongside the full suite on the same revision. Seed a shared-library regression that only a downstream test catches. Require zero unexplained misses before authorizing selective runs per project.
3. After rollout, sample full PR runs and run the full suite on main. A missed failure restores full gating until fixed. Keep critical journeys and targeted regression cases on PRs. Move exhaustive fuzzing and simulations to scheduled runs with reproducible seeds and an owner for failures. Keep a small deterministic sample on PRs. Use cheaper builds only where equivalent for the change; test production builds on packaging, bundling or release-sensitive PRs and on main before release.

**Invest only where measurements justify it:** Cache expensive, repeatable work when reuse beats restore cost. Key it by relevant inputs, toolchain and platform. Check clean-build parity. Use the graph to find high-impact cycles and oversized modules before refactoring. If provisioning or transfer still dominates, try persistent local caches, then warm isolated workers or prebuilt dependency images. Prefer a trusted main build as a read-only incremental baseline over baking every commit into a new image. Never let untrusted PRs write trusted caches or reuse privileged workspaces. Count idle compute and image maintenance in the cost.

## Landing policy

Default to local work and a review packet. Unknown, shared and organization-controlled repos retain their review requirements. No push or merge without explicit authority. The current landing checker validates declarations, not their source. Keep it advisory.

For an opted-in owned repo, first run the decision without merging. Independently verify the current remote head, required checks, runtime proof, reviewer identity and approval, branch rules and gate classifications. Missing, stale or ambiguous evidence means handoff. Recheck immediately before an authorized merge and require the expected SHA. Log the decision and provide a per-repo off switch.

Always stop for human approval on **money or paid limits**, **auth, IAM, secrets, infrastructure or production deploys**, **destructive data changes or irreversible deletion**, and **external brand launches**. Changes to trust policy cannot authorize themselves.

## Build order and exit tests

| Milestone | Work | Move on when |
| --- | --- | --- |
| 0. Inventory and recovery | Map the current install, dependencies and conflicts. Build read-only diagnostics and disposable-home fixtures first. | Fresh, existing and conflicting setups are distinguished without writing to the real home or exposing secrets. |
| 1. Portable install | Bring over the smallest tested subset: rules, skills and hook forwarding. Separate OS and harness adapters. Simulate migration before switching any live links. | Install twice, upgrade, roll back and uninstall on Linux and macOS. Unrelated settings, existing hooks and user edits survive. A fresh session can find the intended skills once. |
| 2. One real project | Pilot [fast CI](#fast-ci-without-weaker-checks) on a TypeScript app with an existing verify command. Baseline cold, incremental and no-op times. Compare repeated equivalent runs, one change at a time. | Local and CI checks catch the same seeded regression. A timed-out job fails even if its PR requests a higher limit. Repeat suspect suites ten times. Treat 3x to 6x as a hypothesis, not a quota. |
| 3. Review rehearsal | Exercise Minder on a real change. Replay clean, stale-head, missing-proof, gated and unauthorized cases without merging. | Every unsafe fixture hands off. Compare decisions with actual outcomes before opting in one low-risk repo. |
| 4. Selective automation | Add compute only for measured bottlenecks. Start maintenance in report-only mode, one scheduler per job. | No duplicate jobs, untrusted PRs on personal runners or implicit spending. Enable writing PRs and automatic landing separately, each reversible. |

## Keep the setup small

- **Weekly:** record up to two real slowdowns per substantial task, with reproduction and cost. Deduplicate, run `correct` and `no-prose`, investigate flakes and compare CI timings. Require before/after evidence for performance changes.
- **Monthly:** turn repeated failures into sanitized regression cases. Compare skills with and without their guidance. Drop rules that do not improve outcomes. Keep at least 180 days of local history where permitted; do not copy transcripts into the bundle.
- **Updates:** track stable upstream tools and models, test candidates against the same fixtures, record the known-good revision and retain rollback. Keep UI critique and motion skills optional, load surface-specific guides on demand, and evaluate `ftl-ts` against the TypeScript baseline before adopting it.
- **Machine extras:** background browser tooling, local dictation and a 1Password integration are optional. Headless verification must not require desktop apps. Cloud provisioning and cleanup of old clones are separate operator decisions.

## Next iteration

First deliverable: automate the read-only inventory and migration preview in [Agent-assisted setup](SETUP.md). Test it with synthetic local profiles containing unique markers. Fail if a marker appears in the public checkout or the shareable report. Verify a clean clone still works without any private profile. Add new ideas to the layer they affect with a concrete test for keeping or removing them.
