# Bundle inventory

First-party source: selected files from the owner's local Minder implementation,
not a Git import. No separate upstream license or third-party assets included;
confirm publication rights before redistribution. Installer rewritten for this repo.

* Five optional skills: `minder` (conductor and review, including T3 adapter),
  `verify-repo`, `correct`, `slow-complaint`, `no-prose`. Keep friction notes
  sanitized. Skills are guidance, not authorization.
* `chain`, `forward`, `commit-msg`, `pre-push`: forward ordinary project hooks
  from the common Git directory. Reject U+2014 in messages and direct pushes to
  main/master (authorized exception: `ALLOW_MAIN_PUSH=1`). Not branch protection.
* [minder-check](check.md): measurements, audit, changed-line lint and advisory
  landing rehearsal. Set PRIVATE to a private directory outside any checkout.
* `minder-maintain weekly|monthly` produces private reports only, no scheduler.
  Use a private `--config FILE` containing `{"projects":[]}` and `--state-dir DIR`
  (0700), outside repositories. Defaults use XDG config `minder/projects.json`
  and state `minder/maintenance`. Each project needs name and absolute path;
  an optional test argv executes ten times with your privileges. Only opt in
  trusted offline commands. Monthly summarizes weekly reports. Optional `history`
  mode reads aggregate metadata from explicitly configured SQLite sources
  (3.38+); no databases, reports, project lists or settings ship here.
* `minder-pages MANIFEST NEW_DIR`: optional trusted loopback page checks, Node
  with Playwright and Chromium already installed under MINDER_BROWSER_DIR.
  Run `python3 -m unittest discover -s optional` separately. Not a network sandbox.
  `minder-surface app|marketing` only locates existing optional guides.
* Excluded: updater, global rules, vendor skills, service units, account configs,
  personal preferences and history. Keep any existing updater local; do not let
  it retarget managed links. Inspect existing scheduled consumers before migration.
