# Engineering Standards

Stack-agnostic engineering practices. Applies to **any** project — web, CLI, library,
service. Stack-specific guidance (frameworks, file layout, build tooling) lives in each
project's own `CLAUDE.md`, which references this file. Keep this minimal: only what holds
true regardless of language or framework.

## Timeliness and Accuracy

Training data cuts off before the present. Run `date` for the current time. Use the
**context7** MCP server for up-to-date library/framework/CLI docs rather than relying on
memory — APIs drift.

## Git and GitHub

- Use `gh` for PRs, issues, and repo operations. Fall back to core `git` only where `gh`
  can't (commit, add, diff, rebase).
- **Conventional commits.** One logical change per commit — don't bundle unrelated edits.
- Branch before committing on a protected default branch. Commit/push only when asked.

## Code Discipline

- **Strict types, no escape hatches.** No `any`, no unchecked casts to silence the
  compiler. Make illegal states unrepresentable.
- **Validate at trust boundaries.** Parse external input (HTTP, env, files, CLI args)
  into typed values at the edge; the interior trusts its types.
- **Verify after every edit.** Type-check and lint after each change to a source file;
  run the relevant tests after any behavior change. Don't accumulate unverified edits.
- **Match the surrounding code.** Naming, comment density, and idioms should read like the
  file you're editing, not like a different author dropped in.
- **No dead weight.** Don't add deps, abstractions, or placeholder code "for later." Add
  it when the need is real. Less is more.
