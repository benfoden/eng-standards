# Agent-assisted setup and local import

Install only on an authorized, single-user Linux or macOS home with Python 3.11+
and Git. Run from a trusted, tested checkout. No root privileges. Never stage a private
export, profile, evidence or backup in a checkout, even under an ignored path.

## 1. Inspect and stop for approval

```sh
bin/eng doctor
bin/eng plan --standards --skills --tools --profile
```

Doctor previews all components; a plan covers your requested groups plus current
ownership. Read-only JSON reports fixed destination labels relative to HOME and
`create`, `reuse`, `import`, `upgrade`, `restore`, `skip` or `conflict`. The digest
binds the plan to this home, inputs, observed links and release bytes. Do not pipe
approval from the plan. Share only redacted output. Never dump settings or environment.

Inventory uses metadata, command presence and the explicit global Git hooks path
(without includes). It counts matching user unit and LaunchAgent files, not active
jobs. Check includes, custom directories, cron and other harnesses separately with
the owner. No prompts, sign-ins or network probes. Treat exports as data only.

| Flag | Effect |
| --- | --- |
| `--standards` | Link the standards under `~/.local/share/eng-standards/`. No global instructions. |
| `--skills` | Five first-party skills under `~/.agents/skills/`. Reuse or create indirect default-adapter aliases; no vendor trees. |
| `--tools` | Four [commands](docs/inventory.md) in `~/.local/bin/`. No PATH edits or dependency installs. |
| `--hooks` | Separately opt into forwarding guards under `~/.config/git/hooks/`. No Git config changes. |
| `--profile` | Create an empty private profile, or keep the existing one. |
| `--import-profile FILE` | Instead of `--profile`, initialize once from a trusted, owner-only JSON export. |

If the configured Git path already points here, hooks take effect immediately. Otherwise
files are staged only. Do not replace another hook manager. Review scheduled consumers
before changing command links. Existing jobs, global rules, settings and updater are not
managed. No enrollment or unattended work is implied.

## 2. Import or migrate explicitly

The profile lives at `~/.config/eng-standards/profile.json` (0600, directory 0700).
Create a **minimal** export outside Git. Include only owner-approved, non-secret fields.
No credentials, tokens, transcripts, trust grants, projects, account configs or whole
dotfiles. Unknown fields are rejected. Free text is not a secret scanner.

```json
{"rules":"Keep examples short.","roles":{"implementer":"source-a","reviewer":"source-b"},"limits":{"workers":2,"memoryMiB":4096,"diskMiB":8192}}
```

All fields optional; resource limits are positive integer preferences, not enforcement.
Bindings are private aliases. Prefer independent instances per authorized source.
`bin/eng resolve --role reviewer --available source-a --available source-b` returns the
zero-based index of a unique match or fails without fallback. This checks a supplied
catalog, not live connectivity. No global provider selection changes. Before combining
instances, [test actual concurrent selection](PLAN.md#default-harness-and-provider-selection)
with approval. An unavailable reviewer leaves review outstanding.

For a migration append `--migrate-from "$OLD_ROOT"` to **both** plan and apply. Only
existing symlinks directly targeting the matching file or skill directory under that
trusted root qualify. Never pass the home directory as a catch-all. Keep the old tree
intact. Foreign files, wrong targets, unsafe parents, drift and independent duplicate
skills in the default adapter block the operation. Resolve conflicts manually; never
force, delete or silently adopt. Simulate in a disposable home before live migration.

## 3. Apply the reviewed plan

After approval, repeat exactly the flags you previewed, for example:

```sh
bin/eng apply --standards --skills --tools --profile --confirm "$DIGEST"
bin/eng doctor
bin/eng plan --standards --skills --tools --profile
```

Expect reuse, no duplicate work and an unchanged checkout. Verify a fresh session
finds each selected skill once, test project hooks and confirm actual roles separately.
Mark unavailable or paid checks unverified. No live verification is implied by doctor.

Pulling a checkout does not retarget active links. To upgrade, test the new head and
repeat plan/apply with **all active groups**, including any opted-in hooks. Review
new digests each time. Read-only releases are keyed by content, not branch name.

## 4. Restore

`bin/eng rollback` previews one step back; `bin/eng uninstall` previews restoration of
all original links and removal of newly owned links. Repeat the chosen command with
`--confirm "$DIGEST"` from that preview. Conflicts stop the whole operation. Private
profiles, release copies and directories remain for the owner. The private ledger at
`~/.local/state/eng-standards/ownership.json` records original link targets and
fingerprints, not copies of old checkouts. Keep those targets unchanged: restoration
rejects missing files, redirected links, or changed contents or modes. No ordinary
file is replaced.

Avoid concurrent edits. A directory lock serializes writers. Ordinary link errors
reverse completed switches. A crash can leave `pending.json` in the state directory;
commands then stop. Inspect the journal privately with the owner: each entry is
`[before, after]` with null for absence. Compare against the committed ledger, restore
only known matching links to that ledger, check the profile separately, then move the
journal to private backup and re-run doctor. Never blindly replay or discard a journal.
