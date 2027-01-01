---
name: verify-repo
description: Build and exercise a concise repository feature map and a repeatable local verification command with real evidence.
---

Read manifests, existing checks and entry points. Trace each critical user journey from input through its boundary to an observable outcome. Record the path, fixture, command, expected assertion and proof location in docs/feature-map.md or the project's existing map. Reuse the native toolchain.

Provide a one-command verifier with explicit prerequisites, loopback-only defaults, isolated state, no live credentials, timeouts and cleanup on success, failure and signals. Fail on missing dependencies and broken assertions. Verify failure propagation with an intentional local regression. For UI checks use minder-pages with a local manifest or the project's own browser tests. Exercise desktop and mobile, keyboard access, loading, empty and error states where relevant. Prefer accessibility snapshots and capture before/after screenshots. Use Hallmark for marketing and No Slop UI for application surfaces when installed. Run the real flow, record its evidence and update the map as routes change.

Read only the relevant surface guide. Resolve its local path with minder-surface app for dashboards, forms and tables or minder-surface marketing for brand pages. Keep these guides out of unrelated tasks.
