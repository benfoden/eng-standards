# eng-standards

A single, stack-agnostic engineering-practices doc — [`eng-standards.md`](./eng-standards.md).
Git hygiene, type discipline, boundary validation, verify-after-every-edit, and the like.
Things that hold true for **any** project: web, CLI, library, service.

## Why this exists

Project playbooks (`CLAUDE.md` and friends) kept re-stating the same general rules — commit
conventions, "no `any`", "validate at the boundary" — alongside their genuinely
stack-specific guidance. That duplication drifts: fix a rule in one repo, the others rot.

The fix is MECE separation. General practices live here, once. Each project's playbook keeps
**only** what's specific to its stack and references this doc (Claude Code `@`-include, or a
plain link). Add a new cross-cutting rule here; add stack-specifics in the project. Nothing
is said in two places.

Kept deliberately minimal — only what's true regardless of language or framework. Less is
more.

## Use

Reference it from a project's `CLAUDE.md`:

```md
@/home/ben/code/eng-standards/eng-standards.md
```

First consumer: [web-starter](https://github.com/benfoden/web-starter).
