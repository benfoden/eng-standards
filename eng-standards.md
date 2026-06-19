# Engineering Standards

Default context is **web development** (TypeScript/Node, React/Next-style apps); these practices
assume that stack. Other project types — local scripts, browser extensions, CLI tools, libraries —
relax specific rules; see **Project Types** at the end. Stack-specific detail (frameworks, file
layout, build tooling) lives in each project's own `CLAUDE.md`, which references this file. Keep
this minimal: principles, not config. Rules tagged **(agents)** are for AI agents specifically.

## Timeliness and Accuracy (agents)

Training data cuts off before the present. Run `date` for the current time. Use the **context7**
MCP server for up-to-date library/framework/CLI docs rather than relying on memory — APIs drift.

## Git and GitHub

- Use `gh` for PRs, issues, and repo operations. Fall back to core `git` only where `gh` can't
  (commit, add, diff, rebase).
- **Conventional commits.** One logical change per commit — don't bundle unrelated edits.
- Branch before committing on a protected default branch. **(agents)** Commit/push only when asked.

## Code Discipline

- **Strict types, no escape hatches.** No `any`. Prefer `unknown` + narrowing at the boundary. A
  real escape hatch (untyped third-party, incremental migration) must be localized and commented
  with why — never a blanket silence. Make illegal states unrepresentable.
- **Validate at trust boundaries.** Parse external input (HTTP, env, files, CLI args) into typed
  values at the edge; the interior trusts its types.
- **Match the surrounding code.** Naming, comment density, and idioms should read like the file
  you're editing, not like a different author dropped in.
- **No dead weight.** Don't add deps, abstractions, or placeholder code "for later." Add it when
  the need is real. Less is more.

## Secrets and Dependencies

- **Never commit secrets.** `.env` is gitignored; commit a `.env.example` with keys and no values.
  Read config from env at the boundary, never hardcode.
- **Commit the lockfile.** Add/pin deps deliberately; run the audit (`npm audit` or equivalent)
  and don't ship known-high vulns. Prefer the platform/stdlib over pulling a new dependency.

## The Quality Loop: on-save vs PR

Two tiers. On-save is the fast local loop — developer experience and first-line catch. The PR
check is the **enforcement gate**: on-save is unenforceable (per-machine, per-editor, skippable),
so anything that must hold has to run in CI. **No pre-commit hooks** — they're slow, bypassed with
`--no-verify`, and just duplicate the gate.

- **On save (local, fast):** format (Prettier), lint with auto-fix (ESLint), and typecheck via the
  editor's language server (red squiggles). Humans: enable format-on-save + ESLint fixAll in your
  editor (e.g. VS Code `"editor.formatOnSave": true` +
  `"editor.codeActionsOnSave": { "source.fixAll.eslint": "explicit" }`). **(agents)** Run
  format + lint `--fix` + typecheck on every file you touch before the edit counts as done.
- **At the PR (CI gate, authoritative):** `prettier --check`, `eslint`, full `tsc --noEmit`, unit
  tests, and e2e. The PR fails on any format / lint / type / test drift. This — not a local hook —
  is what blocks bad code from merging. e2e runs here only (too slow for the save loop); typecheck
  runs both places (instant feedback locally, enforced in CI). Style is never a review comment.

Tooling is **shared, not re-rolled per project**: pull a common base config (Prettier / ESLint /
`tsconfig`) rather than hand-editing rules per repo, so projects don't drift apart.

## Project Types (deviations from the web default)

- **Local scripts / one-off tools:** skip app structure, e2e, and the CI gate. Still format + lint
  + strict types; still no committed secrets. A single typed file is enough.
- **Browser extensions:** web rules apply, plus minimal manifest permissions (request the narrowest
  scope), store-review constraints, and treating page/content-script input as a trust boundary.
- **CLI tools:** validate args at the boundary, use typed/meaningful exit codes, and don't assume an
  interactive TTY in scripts.
- **Libraries:** the public API is the contract — strict types at the surface, semver discipline,
  and no app-only deps leaking into `dependencies`.
