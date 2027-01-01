# pstack rails

Runs a workspace on [pstack](https://github.com/cursor/plugins/tree/main/pstack),
Lauren Tan's rigorous agent workflows, published by Cursor with its own
Claude Code adapter. pstack decides how
the work is done: `/pstack:poteto-mode` reads each request and picks its
playbook and skills. pstack rails adds what a workspace needs around it:

- **The entry point survives compaction.** A session-start hook, on startup,
  resume, clear and compaction, points the session at `/pstack:poteto-mode`
  and the newest installed pstack. It says where to start, not what to do.
- **Subagents stay pstack agents.** Guards on `Agent` and `Workflow` refuse a
  spawn that isn't `pstack:poteto-agent`, `pstack:comment-sicko`, a read-only
  `Explore`, or an agent whose prompt names an installed pstack `SKILL.md`.
  The refusal names the fix.
- **Tickets before pstack.** `/pstack-rails:shape` takes an idea to
  build-ready tickets the person agreed to, and writes no code. It restates
  the idea and picks a playbook by what the idea needs next: a technical
  answer (`question`), evidence that someone wants it (`experiment`), one
  change (`change`), several parts that work together (`system`), or keeping a
  shaped project true (`next-wave`). Small work takes one yes. A system takes
  a yes per level (the idea, the big picture, the cut, the wave), and nothing
  below a level is worked on without it. Each ticket keeps five rules, and a
  plan of several is checked by `scripts/graph` and `scripts/shape-check`.
  Each checkpoint draws its diagrams, takes a review and passes
  `scripts/checkpoint check` before it is shown (a Stop hook sends back one
  without its `Checked:` line), and its cost and answer are recorded. Where the
  config says `Shape runs: cloud`, shape runs in a cloud session, started from
  a link, and it pushes its plan before a checkpoint waits. The session that
  plans does not write the tickets: after the yes a fresh helper files them
  from the facts saved in the shape folder, each one once, also when a run
  stops and another goes on, and its cost lands with the shape. A run that
  ends with neither a hand-over nor a logged `no` lands its cost alone.
  `/pstack-rails:create-task` writes each ticket with seven fixed sections
  (problem, context, goals, non-goals, acceptance criteria, functional
  requirements, tech decisions) in Linear, Jira or GitHub Issues. It starts
  one to three read-only explorers before a draft, also for a ticket that
  touches one area; called from a `shape` playbook that already explored that
  area, it reuses those facts instead. Where the config names a **Ready cue**
  label, a ticket is ready to build once it carries it. "implement <KEY>"
  (`pstack-rails:implement-task`) asks for that cue, reads the ticket, moves
  it to in progress, hands it to `/pstack:poteto-mode`, and links the PRs. No
  curation step: pstack does its own planning. **Optional:** a repo no one
  team owns (a shared platform repo where any team adds its piece) sets the
  tracker to `none` and sends work straight to `/pstack:poteto-mode`.
- **The session owns the ticket to production.** pstack's playbooks end at
  an open PR, and its Shipping playbook waits to be asked. `implement-task`
  asks: it tells pstack the run is fully autonomous and that done means
  proven on the last deploy stage, then runs `pstack-rails:ship-task`, which
  gets the PR green (verified locally by the repo's verify command, since
  verification no longer runs in GitHub Actions), has an agent that did not
  write it verify it, merges
  it, deploys each stage in order, QAs the acceptance criteria on each one,
  and fixes what QA finds under the same ticket. The stages and who merges
  are in the config's **Delivery** section. It pauses for what reaches a
  customer, moves money or deletes data.
- **Verification is planned, not assumed.** pstack verifies by driving the
  real app, and no playbook reaches for its formal verification skills or
  names mutation or contract tests. `pstack-rails:plan-verification` reads
  the ticket and the code before any code is written, finds the traits each
  method is for (ordering, states, costly logic, wide input, a consumed
  contract), and writes a plan into the ticket: the methods to run, the rule
  each one checks, and every method skipped with its reason. A TLA+ model of
  a design runs before the code. The PR reports against the plan.
  A PR that changes a verify gate, git hooks, CI or build/cache config also
  shows, before review, that the gate refused three broken states.
- **Curation.** `/pstack-rails:curate-task <KEY>`, run by a person (Claude
  doesn't start it on its own), takes a ticket anyone wrote,
  often someone non-technical, to ready: it keeps the author's goals and
  criteria, has `/pstack:poteto-mode` design the how (`how` and `architect`, or
  a multi-phase plan for big work), writes the design and slices into the
  ticket, and asks the author in plain language about anything unclear.
  Optional: "implement <KEY>" works on an uncurated ticket too.
- **Submodule folders follow origin.** `scripts/sync` puts each submodule
  folder on its configured branch (`submodule.<name>.branch` in `.gitmodules`,
  `main` when unset) at origin's latest commit, so a session reads current
  code and not the commit the workspace records. That commit is a snapshot and
  is never bumped. The orders have a session run `sync --pull`, which pulls the
  workspace root first (fast-forward only), at start and before it reads a
  submodule folder, and `implement-task` runs it before it adds a ticket worktree,
  taking the worktree's base from `sync --branch <repo>`. It skips a folder
  with local changes, commits on no branch, a diverged branch, a branch
  checked out elsewhere, a clone git was told not to make, or a repo it could
  not clone or fetch (exit 2), and clones one that is missing. A skip never
  stops the other folders, so a cloud session gets every repo it can reach.
  Setup adds `ignore = all` to each submodule so `git status` stays quiet.
- **A session can stop anywhere and be picked up.** Each ticket keeps a
  decision log, `tickets/<branch>/decisions.tsv`, one row per finished unit
  (`scripts/decide`). A session reads it first on resume and never redoes a
  unit it logs as done. Work is pushed after each verified unit, with a draft
  PR opened early. Gates enforce the habits that go wrong:
  - the **premise gate** refuses a verify run after it failed twice on the
    same tests, until a `premise` row says which shared assumption was tested;
  - the **PR gate** refuses `gh pr ready` and `gh pr merge` (and a ready
    `gh pr create`) on a PR whose body has no Verification section holding
    command output;
  - `scripts/review-verdict` keeps a review verdict across a rebase or a merge
    of main, by patch-id, so one change is reviewed once;
  - `scripts/contracts-match` sends a PR that touches a path in the repo's
    `test-tiers.json` `contracts` list to the blast-radius review;
  - `scripts/break-check` proves a new test can fail by breaking the behaviour
    it covers, and flags a hollow one.
- **Workspace guards**, the same as prez rails': submodule folders stay clean
  (work happens in `tickets/<branch>/<repo>/` worktrees), no sweeping
  `git add` at the root, no force push or push to `main`.
- **The cursor-team-kit skills pstack names**, ported: `/pstack-rails:deslop`,
  `/pstack-rails:control-ui`, `/pstack-rails:control-cli`. cursor-team-kit has
  no Claude Code build.
- **Setup and teardown**, per the [delivery system contract](../README.md).

It packages the pstack enforcement from `PrezServices/autonomous-delivery`
(Diego's), rewritten as plain Python hooks so a workspace needs no toolchain.
That repo's merge gate and mise tasks stay there.

## Use it

In the workspace:

```sh
claude plugin marketplace add PrezServices/marketplace --scope project
claude plugin install pstack-rails@prezservices --scope project
```

The install brings pstack along: pstack rails depends on `pstack`, which this
marketplace lists as a pointer to Cursor's repo (`cursor/plugins`,
`harness/pstack/claude-code`), fetched from there and not copied.

Start Claude there and run `/pstack-rails:setup`. It runs pstack's own setup
(models and budget per role) as one of its steps, so there's one setup, not
two. It also maps your tracker's statuses, writes `.pstack-rails/config.md`,
and opens a PR. From the next session on, take an idea to tickets with
`/pstack-rails:shape` or file work with `/pstack-rails:create-task`, and start
it with "implement <KEY>".

To remove it, or to switch delivery systems: `/pstack-rails:teardown`, then
`claude plugin uninstall pstack-rails@prezservices --scope project` and
`claude plugin prune --scope project`, which removes pstack too.

## What's in here

| Path | What it is |
| --- | --- |
| `orders.md` | What session start injects in a set-up workspace |
| `hooks/` | Session start; the `Agent` and `Workflow` guards, with `workflow_scan.py`, which reads `agent()` calls without running the script; and the workspace guards (`no-*.py`) |
| `hooks/premise-gate.py`, `hooks/test_premise_gate.py` | Counts verify-command failures per repo; refuses the run after two identical failures until a `premise` row is logged |
| `hooks/pr-verification.py`, `hooks/test_pr_verification.py` | Refuses `gh pr create` (not `--draft`), `gh pr ready` and `gh pr merge` when the PR body has no Verification section with fenced output |
| `hooks/checkpoint-gate.py`, `hooks/test_checkpoint_gate.py` | Sends back a reply that shows a shape checkpoint with no `Checked:` line that `scripts/checkpoint check` stamped |
| `hooks/_decisions.py`, `hooks/test_decisions.py` | The decision log: find, read and append rows |
| `templates/pull_request.md` | The PR briefing: Why, What changed, Verification, Not verified, Decisions and open questions |
| `skills/shape` | Take an idea to build-ready tickets: the levels and checkpoints, the modifiers, the ticket rules, the plan format, five playbooks, the facts and brief of the filing helper and the guide to running shape in the cloud |
| `skills/create-project` | Pointer to `shape` |
| `skills/create-task`, `skills/curate-task`, `skills/implement-task`, `skills/plan-verification`, `skills/ship-task` | File a ticket, with explorers before the draft; take it to ready with pstack designing the how; pick it up and hand it to pstack; pick the verification methods the change needs; land, deploy and QA it on each stage |
| `trackers/` | One adapter per tracker: Linear, Jira, GitHub Issues |
| `skills/setup`, `skills/teardown` | The contract's two skills |
| `skills/deslop`, `skills/control-ui`, `skills/control-cli` | Ported from cursor-team-kit; never edited by hand |
| `ported.json` | The source, pinned commit and file hashes of every ported skill |
| `scripts/sync` | Puts each submodule folder on its configured branch at origin's latest commit; `--pull` pulls the workspace root first; `--branch <repo>` prints that branch |
| `scripts/test_sync.py` | Drives `scripts/sync` against throwaway repos |
| `scripts/graph` | Reads a ticket plan as JSON; prints its waves, depth, width and critical path, and flags a plan that is a chain; `--mermaid` prints the waves diagram |
| `scripts/test_graph.py` | Drives `scripts/graph`: one case per flag and error, and properties on generated graphs |
| `scripts/shape-check` | Reads a shaped project's plan as JSON and lists what it is missing; `--playbooks <dir>` lists each line of a playbook that builds |
| `scripts/test_shape_check.py` | Drives `scripts/shape-check`: one case per finding, unreadable plan and bad argument |
| `scripts/checkpoint`, `scripts/test_checkpoint.py` | Refuses a checkpoint without its diagrams and its review (`check`), logs the answer (`log`) and prints the reviewed hash (`hash`) |
| `scripts/test_shape_playbooks.py` | Fails when a `shape` playbook names other diagrams than `scripts/checkpoint` wants, or its template or review brief stops passing `check` or the `Agent` guard |
| `scripts/session-cost`, `scripts/test_session_cost.py` | Prices a session from its transcript, helpers included; `--append` writes its row to `.pstack-rails/costs.tsv` |
| `scripts/shape-link`, `scripts/test_shape_link.py` | Prints the link that opens a cloud session on claude.ai with a shape ready to send, its repos and its environment picked |
| `scripts/shape-save`, `scripts/test_shape_save.py` | Commits a shape folder and the two logs, merges `main` when it changed one of them, runs the workspace's `scripts/check` and pushes; refuses `main`. `--cost` pushes this session's cost alone to `shape/cost-<session id>`, from any branch |
| `scripts/shape-filing`, `scripts/test_shape_filing.py` | Says what of an approved shape is left to file (`start`), saves each tracker key as its ticket is created (`key`) and that filing finished (`done`), then records the cost row and saves; refuses without a logged yes; `check` names what `facts.md` lacks and what is left; `plan` prints the plan with the tracker keys |
| `scripts/fixtures/filing/` | A five-ticket workspace for those tests, a tracker made of files, and `dry-run`, which files it with a real helper (it calls a paid model) |
| `formal/ShapeFiling.tla`, `formal/ShapeCost.tla`, `formal/check` | TLA+ models of a filing run that dies and runs again, and of `shape-save --cost` run again while its PR and `main` move |
| `scripts/decide` | Appends a row to the decision log |
| `scripts/review-verdict`, `scripts/test_review_verdict.py` | Records a review verdict with the change's patch-id; `check` says whether it still stands |
| `scripts/contracts-match`, `scripts/test_contracts_match.py` | Picks blast-radius or normal review from `test-tiers.json` `contracts` and the changed files |
| `scripts/break-check`, `scripts/test_break_check.py` | Breaks the behaviour a test covers, runs it, restores the file; `caught` or `hollow` |
| `scripts/port-cursor-plugin.py` | Copies the ported skills and checks them |
| `templates/config.md` | What `setup` fills in |

## Porting Cursor plugins

Cursor and Claude Code read the same `SKILL.md`, so a skill ports by copying
its folder with the source's LICENSE. `ported.json` lists what to take:

```sh
python3 scripts/port-cursor-plugin.py           # copy at the pinned commits, record hashes
python3 scripts/port-cursor-plugin.py --latest  # move each source to its newest commit first
python3 scripts/port-cursor-plugin.py --check   # offline: fail on a hand-edited or missing file
```

The script lists lines naming something only Cursor has (`.mdc` rules,
`generalPurpose` or `readonly` subagents, `~/.cursor` paths), for a person to
judge. Only skills port today. Cursor agents (frontmatter like `model: fast`,
`is_background`) and `.mdc` rules need a translation step, added when a skill
pstack uses needs one.

To add a skill, list it in `ported.json`, run the script, review the diff,
bump `version` in `.claude-plugin/plugin.json`, and open a PR.

## Tests

```sh
python3 hooks/test_hooks.py
python3 hooks/test_guards.py
python3 hooks/test_decisions.py
python3 hooks/test_premise_gate.py
python3 hooks/test_pr_verification.py
python3 hooks/test_checkpoint_gate.py
python3 scripts/test_sync.py
python3 scripts/test_graph.py
python3 scripts/test_shape_check.py
python3 scripts/test_checkpoint.py
python3 scripts/test_shape_playbooks.py
python3 scripts/test_session_cost.py
python3 scripts/test_shape_link.py
python3 scripts/test_shape_save.py
python3 scripts/test_shape_filing.py
python3 scripts/test_review_verdict.py
python3 scripts/test_contracts_match.py
python3 scripts/test_break_check.py
python3 scripts/port-cursor-plugin.py --check
```

`formal/check` checks both models with TLC and needs Java: run it when
`scripts/shape-filing` changes what it writes or in which order, or
`scripts/shape-save --cost` what it pushes or refuses.

Add a case with every guard rule change, and a row to `test_sync.py` with every
change to the sync. The other scripts and hooks have their own `test_*.py` next to
them: add a case with every change. `test_guards.py` also runs the shipped
worktree commands through every Bash guard and fails on one a worktree-isolated
session refuses.
