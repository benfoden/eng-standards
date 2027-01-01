# eng-standards

[Engineering standards](./eng-standards.md) covers Git hygiene, type discipline, boundary
validation and verification. It currently uses web development as the default, with notes for
other project types.

[Portable engineering setup](./PLAN.md) is the working plan for turning these standards into a
reusable bundle of tools, skills and checks. The plan is not required reading for agents.

## Set up a machine

This repository is public. Keep personal rules, local settings and credentials outside the
checkout. The default is **T3 Code with Goose**, but the standards and project checks work
without either. To get help from an agent, start with [Agent-assisted setup](./SETUP.md):

> Read SETUP.md. Check this machine for an existing setup and propose what to reuse or import
> locally. Show me a redacted plan before making any changes.

## Why this exists

Project playbooks kept repeating the same rules alongside stack-specific guidance. Fix a rule
in one repo and the other copies drift. Keep shared practices here and project-specific
commands, constraints and exceptions in the project.

## Use

Link to the standards from a project's `AGENTS.md` or `CLAUDE.md` without assuming a
particular checkout location:

```md
[Engineering standards](https://github.com/benfoden/eng-standards/blob/main/eng-standards.md)
```

A link is a reference, not enforcement. Keep required checks in the project's CI.

First consumer: [web-starter](https://github.com/benfoden/web-starter).
