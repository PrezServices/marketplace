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
- **Tickets before pstack.** `/pstack-rails:create-task` files a ticket with
  seven fixed sections (problem, context, goals, non-goals, acceptance
  criteria, functional requirements, tech decisions) in Linear, Jira or
  GitHub Issues. `/pstack-rails:create-project` plans work of three or more
  tickets as a graph cut for parallel work, draws the system and the waves
  on a Claude Whiteboard linked from the project, and files each ticket the
  same way. Before that, `/pstack-rails:vet-project`, run by a person and
  optional, asks whether the project is worth planning and ends in go, test
  first (one experiment ticket) or drop; a go hands `create-project` a brief
  whose premises and kill line stay in the project description.
  "implement <KEY>" (`pstack-rails:implement-task`) reads it,
  moves it to in progress, hands it to `/pstack:poteto-mode`, and links the
  PRs. No curation step: pstack does its own planning. **Optional:** a repo no
  one team owns (a shared platform repo where any team adds its piece) sets
  the tracker to `none` and sends work straight to `/pstack:poteto-mode`.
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
  is never bumped. The orders have a session pull the workspace root
  (fast-forward only) and run it at start and before it reads a submodule
  folder, and `implement-task` runs it before it adds a ticket worktree,
  taking the worktree's base from `sync --branch <repo>`. It skips a folder
  with local changes, commits on no branch, a diverged branch, a branch
  checked out elsewhere or a clone git was told not to make (exit 2), and
  clones one that is missing.
  Setup adds `ignore = all` to each submodule so `git status` stays quiet.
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
and opens a PR. From the next session on, file work with
`/pstack-rails:create-task` and start it with "implement <KEY>".

To remove it, or to switch delivery systems: `/pstack-rails:teardown`, then
`claude plugin uninstall pstack-rails@prezservices --scope project` and
`claude plugin prune --scope project`, which removes pstack too.

## What's in here

| Path | What it is |
| --- | --- |
| `orders.md` | What session start injects in a set-up workspace |
| `hooks/` | Session start; the `Agent` and `Workflow` guards, with `workflow_scan.py`, which reads `agent()` calls without running the script; and the workspace guards (`no-*.py`) |
| `skills/vet-project` | Decide whether a project is worth planning: questions by kind of work, premises, and a verdict of go, test first or drop. Optional, run by a person |
| `skills/create-project` | Plan three or more tickets as a graph cut for parallel work, and file each through `create-task` |
| `skills/create-task`, `skills/curate-task`, `skills/implement-task`, `skills/plan-verification`, `skills/ship-task` | File a ticket; take it to ready with pstack designing the how; pick it up and hand it to pstack; pick the verification methods the change needs; land, deploy and QA it on each stage |
| `trackers/` | One adapter per tracker: Linear, Jira, GitHub Issues |
| `skills/setup`, `skills/teardown` | The contract's two skills |
| `skills/deslop`, `skills/control-ui`, `skills/control-cli` | Ported from cursor-team-kit; never edited by hand |
| `ported.json` | The source, pinned commit and file hashes of every ported skill |
| `scripts/sync` | Puts each submodule folder on its configured branch at origin's latest commit; `--branch <repo>` prints that branch |
| `scripts/test_sync.py` | Drives `scripts/sync` against throwaway repos |
| `scripts/graph` | Reads a ticket plan as JSON; prints its waves, depth, width and critical path, and flags a plan that is a chain |
| `scripts/test_graph.py` | Drives `scripts/graph`: one case per flag and error, and properties on generated graphs |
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
python3 scripts/test_sync.py
python3 scripts/test_graph.py
python3 scripts/port-cursor-plugin.py --check
```

Add a case with every guard rule change, and a row to `test_sync.py` with every
change to the sync.
