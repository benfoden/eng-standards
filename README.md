# eng-standards

[Engineering standards](eng-standards.md) and optional tools for proving changes locally
and in CI. Projects own their commands and exceptions. No agent, provider, account or
machine installation is required for project checks.

## Verify a clean clone

With Git 2.37+, Python 3.11+ (SQLite 3.38+), Node 22+ and TypeScript 6.0.3 on PATH:

```sh
bin/verify
```

The [feature map](docs/feature-map.md) points to fixtures and expected results.
[CI](docs/ci.md) always runs the full gate. [Minder checks](docs/check.md) can
measure a command or rehearse a landing decision; they never authorize a merge.

## Set up a machine

```sh
bin/eng doctor
bin/eng plan --standards --skills --tools --profile
```

Both commands are read-only. Review [setup and recovery](SETUP.md) before applying.
T3 Code with Goose is the default workflow, not a prerequisite. [Inventory](docs/inventory.md)
lists the optional tools and exclusions. [PLAN.md](PLAN.md) describes rollout goals,
not permission to act. No private profile, updater or scheduled jobs ship in this repo.

To ask an agent for help:

> Read SETUP.md. Check this machine for an existing setup and propose what to reuse or import
> locally. Show me a redacted plan before making any changes.

## Use in another project

Link from the project's own instructions, keeping local paths and account settings out:

```md
[Engineering standards](https://github.com/benfoden/eng-standards/blob/main/eng-standards.md)
```

A link is a reference, not enforcement. Keep required checks in the project's CI.
