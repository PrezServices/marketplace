---
name: implement-task
description: >-
  Pick up a filed ticket and own it until it is verified in production: read
  it from the tracker, check it has goals and acceptance criteria, move it to
  in progress, plan its verification, run /pstack:poteto-mode with the
  ticket as the request, write
  pstack's design changes back into it, link the PRs, then land, deploy and
  QA the change through `pstack-rails:ship-task`. Use when someone says
  "implement <KEY>", "pick up this ticket" or "build this task", or pastes a
  ticket key and expects code.
---

# Picking up a ticket

The ticket says what and why; pstack decides how. This skill is the hand-off
on either side of pstack's work: it loads the ticket and keeps the tracker
true, and leaves the planning, building and verifying to `/pstack:poteto-mode`.

**What's fixed and what's open.** Goals, Non-goals and Acceptance criteria are
the commitment, and only the human changes them. Functional requirements and
Tech decisions are the starting design: pstack may change them, as an
engineer curating the ticket would, as long as it writes each change back
into the ticket.

**Tracker.** Read the **Tracker** section of `.pstack-rails/config.md`. When
its adapter is `none` (or missing), this workspace works without tickets:
say so in one line, offer to take the request straight to
`/pstack:poteto-mode`, and stop here. Otherwise read
the adapter it names in `${CLAUDE_PLUGIN_ROOT}/trackers/`. Every read,
comment and transition below goes through that adapter.

**Decision log and resume.** A session can end anywhere: a budget alarm, a
crash, a compaction. The log is how the next one picks up. It is
`tickets/<branch>/decisions.tsv` (columns: time, unit, decision, evidence,
next). Where there is no ticket folder, it is `<repo>/.pstack/decisions.tsv`,
with `.pstack/` added to `.git/info/exclude`.

- On start or resume, read it first. Continue from the last row's next step.
  Never redo a unit it logs as done. Re-check any claim you inherit from it
  or from the ticket before you rely on it: a row says what a session believed
  then, not what is true now.
- Write one row per finished unit, after its tests pass and it is committed
  and pushed: `"${CLAUDE_PLUGIN_ROOT}/scripts/decide" <unit> <decision> <evidence> <next>`.
  Evidence is a commit sha, the test command and its result. Next is the step
  a stranger would take.
- The hooks read it too: the premise gate looks for a `premise` row, and
  `scripts/review-verdict` and `scripts/break-check` write theirs.

## Input

$ARGUMENTS: a ticket key, optionally the repo to start in.

## 1. Load the ticket

Read it with the adapter: description, status, parent, container, assignee,
links, comments. Stop, with one sentence to the user, when:

| Condition | What you say |
| --- | --- |
| Status is `done` or `cancelled` | it's closed; name who closed it |
| Status is `blocked` | what the blocking comment names |
| Status is `in-progress` and another branch or PR for the key exists | it's already being worked; name the branch or PR, and offer to resume it |
| **Goals** or **Acceptance criteria** is missing or empty | which one; offer to fill it in with `pstack-rails:create-task`. The other sections may be thin; pstack fills them in |
| The config's `Ready cue` names a label (with `none` or no line, skip this row), and neither the ticket nor its parent carries it | it is not marked ready to build; name the cue, and offer to add it on the user's yes, or `pstack-rails:shape` when the ticket is a stub or still an idea |
| A task with open sub-tasks | the work is in the sub-tasks; name each one that waits on nothing still open |
| A ticket that blocks this one is not `done` | the blocker's key, and what this ticket waits for from it (its `**Blocked by**` line, when it has one) |

Done when the ticket passes every row, or the user chose to resume.

## 2. Mark it started

- Assignee: the human driving the session, resolved through the adapter,
  when it's someone else or no one.
- Transition to `in-progress`, unless it's there already.
- The branch name for the key, from the adapter. Every repo covered uses it.
- A worktree per repo covered, at `tickets/<branch>/<repo>/` from the
  workspace root. Submodule folders stay clean, and a guard refuses edits and
  git writes inside them. First sync the repos covered, which fetches each
  one and puts its folder on its configured branch:

  ```sh
  "${CLAUDE_PLUGIN_ROOT}/scripts/sync" <repo>...
  ```

  Go on when it exits 0 or 2, unless it names a repo as `not cloned` or
  `could not clone`: that folder is not a repo of its own, and git run in it
  would act on the workspace, so stop and tell the user. Stop on
  `could not fetch` too: `origin/<base>` may be old. Otherwise exit 2 means a
  folder was skipped (local changes, commits on no branch, a diverged branch, a
  branch checked out elsewhere) and is named on stderr; the fetch still ran, so
  `origin/<base>` is current. Stop on any other exit and tell the user what it
  printed. Then, for each repo, run the pair that fits its branch. Here and in
  the gate install below, each line runs on its own, after the one before it has
  returned, never side by side: sent together, the second can start before the
  `cd` has finished.

  ```sh
  # the branch exists locally
  cd <repo> && git worktree add <root>/tickets/<branch>/<repo> <branch>
  cd <root>
  # only on origin
  cd <repo> && git worktree add --track -b <branch> <root>/tickets/<branch>/<repo> origin/<branch>
  cd <root>
  # new
  cd <repo> && git worktree add --no-track -b <branch> <root>/tickets/<branch>/<repo> origin/<base>
  cd <root>
  ```

  `<root>` is the workspace root's full path, as `pwd` prints it there (in a
  worktree-isolated session, the session's own worktree). Write every
  placeholder out as its value, never as a shell variable, `~` or `..`: an
  isolated session refuses a path it cannot read from the command. Step back
  with `cd <root>` each time, because a `cd` stays for the next command, and
  from inside the submodule folder the guards refuse writes, the next
  `cd <repo>` fails and `scripts/sync --branch` takes the submodule for the
  workspace.

  `<base>` is the repo's configured branch, which the sync prints:
  `"${CLAUDE_PLUGIN_ROOT}/scripts/sync" --branch <repo>`. A repo pstack finds it
  needs later gets its worktree the same way.
- The pre-push gate. A repo with a `.githooks/install` blocks every push of
  a commit that has not passed its verify command. Run that script once in
  the repo, from the worktree (safe to re-run, and every worktree of the
  clone shares it), so the gate is active before the first push:

  ```sh
  cd <root>/tickets/<branch>/<repo> && sh .githooks/install
  cd <root>
  ```

## 3. Plan the verification

Run `pstack-rails:plan-verification <KEY>`. It reads the ticket and the code,
picks the methods the change needs (driving the real surface, a TLA+ model,
a code verifier, property tests, mutation testing, contract tests, visual
diff), and writes the plan into the ticket with a reason for each method it
skips. A ticket that already has a plan keeps it, checked against the code
as it is now.

Done when the ticket's Tech decisions hold a Verification plan.

## 4. Hand it to pstack

Run `/pstack:poteto-mode` with this as the request. When the Skill tool
refuses it, open its `SKILL.md` under the pstack path the session orders give
and follow it.

```
Implement <KEY>: <title>. The ticket below is the request.

- Goals, Non-goals and Acceptance criteria are fixed. When the evidence says
  one of them is wrong, stop before building it: say why, with the evidence
  and the alternative, and wait for the human's call.
- Functional requirements and Tech decisions are a starting design. Change
  them when the code shows a better way; each change goes back into the
  ticket (see below) and into the PR's description.
- Repos covered: <each repo, with what changes there, or "find out" when the
  ticket doesn't say>. Each is its own repo, checked out on <branch name> at
  tickets/<branch>/<repo>/: work, commit and open the PR there. The folder
  <repo>/ at the root stays clean.
- Each PR description opens with what the PR is for and links <KEY>
  (<link form from the adapter>), then says what changed and how it was
  verified.
- Be fully autonomous. Done means every acceptance criterion is proven on
  the last stage this repo deploys to, not that a PR is open. After the PRs
  open, go on through pstack-rails:ship-task: green, an independent verdict,
  merge, deploy and QA on each stage, and a fix for whatever QA finds. Pause
  only where that skill says a person is needed.
- One independent review per PR, at ship time. No independent verifier or
  reviewer runs before a PR is open and its head has passed the repo's verify
  command. ship-task's verifier is that review; a builder's own checks are not
  one, and a builder spawns no verifier.
- When one PR of this ticket waits for another (the ticket's Slicing says
  "waits for"), build it after that PR merges, on the merged code. Never build
  against a stand-in, a copy or a mock of the code it waits for. PRs that wait
  on nothing are built side by side.
- Verify by the ticket's Verification plan (in Tech decisions). Run each
  method it names, in the order it gives: a design method, when the plan
  names one, before the first line of code, the rest before the PR. A
  counterexample or a surviving mutant is a finding: fix the code, never
  weaken the rule. When the work shows a trait the plan missed, add the
  method and update the plan. The PR's Verification section has one bullet
  per planned method: what ran, what it found, what it leaves out.
- The main session writes no code, spikes included. It hands each build, fix
  and spike to a `pstack:poteto-agent` on the model and effort that
  `.claude/rules/pstack-models.md` gives its role (features, fixes and
  refactors: `sonnet` `xhigh`), and passes `model` and `effort` itself on every
  `Agent` call: the agent file's own model line is not the rule. Use one
  builder per PR, or one for the whole ticket when it has one PR. A builder or
  fixer writes its own code: it spawns no builder, fixer or other helper for
  its slice. This overrides pstack's feature playbook where it says the owner
  fans out internally.
- End every brief to a builder, fixer or reviewer with a map, so the helper
  doesn't explore again what you already know:
  - **Edit:** the files to change (for a reviewer, the files the diff changes).
  - **Mirror:** one existing file whose shape the change follows.
  - **Run:** the test files that cover the change.
  - **Known:** what you already learned: findings, decisions, dead ends.

  Tell the helper to read every listed file in one parallel batch first, and
  not to explore the repo beyond them unless something listed is missing.
  Subagents don't receive the session orders: copy this bullet, and the
  sentence that a builder or fixer writes its own code and spawns no helper,
  into every builder, fixer and reviewer brief. Never copy the main session's
  no-code rule into a brief.
- While editing, run only the tests that cover the files being changed, named
  by file or by test (`vitest run path/to/file.test.ts`, `-t "<name>"`), plus
  the typecheck of the changed package. No whole suite and no full gate in
  the edit loop: not as a baseline, not to confirm a fix, not because the
  suite is fast. A test runner called with no file is the whole suite. After
  a failed gate, take the failing test's name from its output, fix it with
  that test alone, and commit before the next full run. Subagents don't
  receive the session orders: copy this bullet and the next one into every
  builder and fixer brief.
- Verification runs locally, before the push, never in GitHub Actions. Run
  the repo's verify command (`make verify`, or what its `CLAUDE.md` names)
  once, on the finished commit to be pushed, and again only after a failure
  that needed a fix; `sh .githooks/pre-push --verify` runs it and records the
  commit as verified. The repo's `.githooks/pre-push` refuses a
  push of a commit that has not passed it, and the session's verify gate
  refuses the same for `gh pr create` and `gh pr merge`. Never `--no-verify`,
  never skip a hook. Add no verification workflow, no PR check job and no
  `schedule` trigger: a repo's Actions run deploys, migrations and releases.
- When the PR changes a verify gate, git hooks, CI or build/cache config, the
  builder attacks its finished commit before review, in a scratch clone with
  the hooks installed. The gate must refuse: (a) after a passing verify, a
  committed break in one package that another's tasks read, re-verified with
  a warm cache; (b) a new file the code needs, left uncommitted; (c) a real
  `git push` of a broken commit from a temporary clone to a local bare remote
  (`git init --bare`, never the real one), which must still lack it. Write (c)
  as a committed test of the gate, so the reviewer can repeat it. Only a
  refusal by the repo's own gate counts, shown by its output. A check with
  nothing to act on here (no gate, or one package for (a)) or stopped by a
  session hook is `inconclusive`, with the reason, under Not verified. It is
  never a refusal, and the builder never works around the hook. A break that
  gets through is a finding: fix the gate, never the check, and rerun all
  three. Paste the refusals into the PR's Verification section. Subagents
  don't receive the session orders: copy this bullet into every builder and
  fixer brief.
- Push after each verified unit: commit, `git push`, then log the unit with
  `"${CLAUDE_PLUGIN_ROOT}/scripts/decide"`. Open a draft PR early with
  `gh pr create --draft`, so the work is visible and survives the session.
  Never `--force`, never `--no-verify`.
- Pause safely when a budget alarm fires, a blocker appears, or the verify
  command fails twice the same way: commit what exists as a `wip:` commit,
  push, and log a resume note row (what is done, what is half done, the next
  step). Do not stop with work only on the disk.
- No retry loops on the gate. The same verify failure twice means stop
  rerunning: log it and attack the premise (see
  `<pstack>/skills/principle-attack-the-premise/SKILL.md`). The session's
  premise gate refuses the third run until a `premise` row is logged with
  `"${CLAUDE_PLUGIN_ROOT}/scripts/decide" premise "<the shared assumption>" "<the check you ran and its result>" "<next step>"`.
- Prove that a new behaviour test can fail. Write real-behaviour tests only,
  at most 3 per PR, and run each through
  `"${CLAUDE_PLUGIN_ROOT}/scripts/break-check" --unit <label> --file <source> --find <text> --replace <text> -- <the one test file's command>`.
  It breaks the behaviour, runs only that test file, and restores the source.
  `hollow` means the test passes without the behaviour: rewrite or drop it. At
  most 3 tries per unit. Paste each `caught` output into the PR's Verification
  section.
- The PR description starts from `${CLAUDE_PLUGIN_ROOT}/templates/pull_request.md`.
  Every claim cites its evidence, or is labelled `measured`, `inferred` or
  `guess`. A check that could not run is written `inconclusive`, with the
  reason, under Not verified; it is never a pass. The PR gate
  (`hooks/pr-verification.py`) refuses a ready or merged PR whose Verification
  section holds no output.

<the ticket's full description>
```

Replace `<pstack>` with the pstack path the session orders give. pstack
chooses its playbook and skills from there. Stay out of its way: answer what
it asks, and keep the tracker in step with what it does.

## 5. Keep the tracker true

- **A PR opens:** comment the PR links on the ticket and transition to
  `in-review`, unless the tracker's Git automation already did.
- **pstack changes the design** (Functional requirements or Tech decisions):
  rewrite those sections in place, by `pstack-rails:create-task`'s rules
  (current design only; the tracker's history keeps the old text), and
  comment one line per change with its reason. No need to ask first.
- **pstack pushes back on the commitment** (a goal, a non-goal or an
  acceptance criterion): comment the objection, its evidence and the
  alternative on the ticket, tell the user, and wait. On their yes, rewrite
  those sections the same way; on their no, pstack builds to the ticket as
  written. The ticket stays `in-progress` while it waits.
- **pstack stops on something outside the ticket** (access, another team's
  change): comment what it is and who can answer, and transition to
  `blocked`.
- **Merged:** a merge is not done. When the tracker's Git automation moves
  the ticket to `done` on merge, leave it there and say in the QA comment
  what is still unproven. `ship-task` sets the status the evidence supports.

Done when every PR is linked on the ticket and its status matches the PRs.

## 6. Ship it

Run `pstack-rails:ship-task <KEY>` once pstack has opened the ticket's last
PR. Do not end the turn on a PR link. That skill gets the PRs green, verifies and merges
them, deploys and QAs each stage, fixes what QA finds, and removes the
worktrees.

Done when `ship-task` is done: the last stage's QA comment says PASS and the
ticket is `done`.
