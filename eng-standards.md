# Engineering standards

Keep project-specific commands, constraints, architectural boundaries and exceptions in
the project. Prefer a type or architectural constraint over a lint rule, a repeatable
check over a reminder, and prose for judgment. After two examples of a mistake, look for
one fix across all callers and retire the redundant instruction.

## Change discipline

- Verify changing APIs against current primary documentation. Respect existing project
  conventions. Keep changes narrow, remove dead code and explain real exceptions locally.
- Branch before committing to a protected default. Use conventional commits, one logical
  change each. Agents need authorization to commit, push or land. Preserve unrelated edits.
- Validate inputs at trust boundaries (files, arguments, environment, requests). Use strict
  types, narrow unknown values and make invalid states unrepresentable. Isolate unavoidable
  untyped dependencies instead of disabling checks globally.
- Never commit credentials or private state. Examples contain keys, not values. Prefer the
  standard library. Pin and audit dependencies; commit applicable lockfiles and resolve
  high-severity vulnerabilities before shipping.

## Verification

- Format, lint and typecheck touched code in the edit loop. No new pre-commit suite. Enforce
  formatting, lint, types, tests and critical journeys in CI. Use one project-native command
  from a clean clone, without requiring a personal agent setup.
- Map a user journey to its entry point, isolated fixture, command, expected assertion and
  proof. Test real boundaries, invalid input and a deliberate regression. Use deterministic
  clocks, bounded event waits and cleanup on interruption. Missing prerequisites, timeouts
  and absent results fail visibly. Keep private evidence outside Git.
- For UI changes, exercise desktop and mobile, keyboard navigation, accessibility, loading,
  empty and error states. Capture before and after evidence in the background.
- Bind runtime proof, checks and independent review to the exact head. New revisions invalidate
  earlier approvals. A blocker needs a failing test, reproducible command or verified trace.
  Missing authority or uncertain evidence means handoff. Require human approval for spending,
  access or production changes, irreversible destruction and public brand launches.

## Project profiles

Web applications should test one critical journey through the shipped build. Start with the
[TypeScript pilot](https://github.com/benfoden/eng-standards/blob/main/docs/feature-map.md) for a smaller command-line example. Services exercise
isolated dependencies. Extensions minimize permissions and treat page input as untrusted.
CLIs document exit codes and work without a terminal. Libraries protect the public contract
and avoid application-only dependencies. One-off scripts can omit app scaffolding, not
validation or evidence that they work.
