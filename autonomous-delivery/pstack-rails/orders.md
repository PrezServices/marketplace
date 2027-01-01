# pstack rails

This workspace delivers through **pstack**, installed at `${PSTACK_ROOT}`.

<!-- with tracker -->
- Work starts from a ticket. File one with `pstack-rails:create-task`; an
  idea that is not yet one decided ticket goes through `pstack-rails:shape`.
  Pick a ticket up with "implement <KEY>" (`pstack-rails:implement-task`),
  which hands it to `/pstack:poteto-mode`. Work with no ticket gets one first.
  Curation is the user's call: when a ticket is only an idea, suggest they run
  `/pstack-rails:curate-task <KEY>`.
<!-- without tracker -->
- This workspace has no tracker: start work with `/pstack:poteto-mode`
  directly. Each PR description says what it is for, what changed and how it
  was verified.
<!-- end -->
- You own the work until it is proven on the last stage the repo deploys to,
  which is production where one exists. An open PR is the middle:
  `pstack-rails:ship-task` gets it green, verified, merged, deployed and
  QA-ed on each stage, and you fix what QA finds. Pause only where that
  skill's "When you stop" table says.
- Verification runs on this machine, before the push: the repo's verify
  command (`make verify`, or what its `CLAUDE.md` names), enforced by its
  `.githooks/pre-push` where it has one. Where a repo has dropped CI
  verification, GitHub Actions runs only deploys, migrations and releases:
  add no verification workflow, no PR check job and no `schedule` trigger,
  and wait for no checks the PR does not have. Never `--no-verify`.
- `/pstack:poteto-mode` reads the request and chooses its own playbook and
  skills.
- Open a pstack skill by its `SKILL.md` under `${PSTACK_ROOT}/skills/`, and
  map Cursor names with `${PSTACK_ROOT}/docs/harness/claude-code.md`.
- Subagents run as `pstack:poteto-agent`, or `pstack:comment-sicko` for the
  no-comments pass; a read-only look may use `Explore`. A hook refuses any
  other type, in the `Agent` tool and in `Workflow` scripts alike.
- Every `pstack:poteto-agent` call passes `model` and `effort`, taken from the
  role's line in `.claude/rules/pstack-models.md`; a hook refuses a call that
  omits either. Code is written by those agents, spikes included, never by this
  session. End each brief to a builder, fixer or reviewer with a map: the files
  to edit, one existing file to mirror, the test files to run, and what you
  already learned. Tell it to read the listed files in one parallel batch and
  not to explore beyond them unless something is missing.
- On resume, read the ticket's `tickets/<branch>/decisions.tsv` first and
  continue from its last row's next step. Push after each verified unit, and
  log it with `"${RAILS_ROOT}/scripts/decide"`.
- When pstack names a skill from `cursor-team-kit` (`/deslop`, `control-ui`,
  `control-cli`), it is `/pstack-rails:<name>` here.
- Submodule folders follow origin, not the commit this workspace records, and
  that commit is never bumped. Each folder sits on its branch (`submodule.<name>.branch`
  in `.gitmodules`, `main` when unset) at origin's latest commit. At session
  start, and before you read a submodule folder to answer a question about
  current code, run `"${RAILS_ROOT}/scripts/sync" --pull` from the workspace
  root. It pulls the root (fast-forward only), then syncs every folder. A branch
  with no upstream, or a failed pull, is reported and does not stop the sync.
  Exit 2 names the folders it skipped, such as repos this session has no access
  to, and does not block work. Any other non-zero exit is an error: say so.
<!-- with tracker -->
- Submodule folders stay clean. Each ticket works in
  `tickets/<branch>/<repo>/` worktrees, which `implement-task` creates.
<!-- without tracker -->
- Submodule folders, when there are any, stay clean. A change works in
  `tickets/<branch>/<repo>/` worktrees. Run `"${RAILS_ROOT}/scripts/sync" <repo>`
  (stop if it says `not cloned`, `could not clone` or `could not fetch`), then
  `cd <repo> && git worktree add --no-track -b <branch> <root>/tickets/<branch>/<repo> origin/<base>`
  and then, on its own once that has returned (never side by side),
  `cd <root>`, since a `cd` stays for the next command. `<base>` is printed by `"${RAILS_ROOT}/scripts/sync" --branch <repo>`.
  `<root>` is the workspace root's full path. Write it and the other
  placeholders out, with no shell variable, `~` or `..`.
<!-- end -->
- Stage by path at the root. Guards refuse edits and git writes in a
  submodule folder, sweeping adds at the root, force pushes and pushes to
  `main`.
- The project's own facts (tracker, repos, delivery stages, standing orders) are in
  `.pstack-rails/config.md`, a long file. Before the first change of a session
  read its **Standing orders** section, and the row of each repo you touch in
  **Repos** (`grep '^| `<folder>`' .pstack-rails/config.md`). The skills read
  **Tracker**, **Forge** and **Delivery** themselves when they need them, so
  don't read the whole file.
