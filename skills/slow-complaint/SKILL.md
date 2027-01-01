---
name: slow-complaint
description: When finishing a task, report up to two of the worst slowdowns encountered (flaky tests, broken scripts, stale docs, irrelevant or outdated code comments) and log each in todo-fix-slowness.md with what happened, how to reproduce, and what it cost, without fixing them now. Use at the end of a task when something slowed you down, or whenever the user invokes slow-complaint.
---

# Slow Complaint

At task end, append at most two real friction entries to `todo-fix-slowness.md` at the repo root (do not fix them now; if nothing slowed you down, skip; deduplicate by adding a recurrence note):

## [YYYY-MM-DD] Short title
- **What happened**: Concrete files, commands, scripts, tests, or docs.
- **How to reproduce**: Exact command or file:line reference.
- **What it cost**: Concrete turns, retries, workarounds, or wall time lost.
