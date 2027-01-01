---
name: ship-task
description: >-
  Carry a ticket whose PRs are open to done: get each PR green, verify it
  independently, merge it, take the change through every deploy stage the
  repo has, QA the acceptance criteria on each stage, and fix what QA finds
  under the same ticket. Use when `implement-task` reaches its PRs, when
  someone says "ship <KEY>", "deploy <KEY>" or "QA <KEY>", or when a session
  resumes a ticket that sits in review. A question such as "is <KEY> live?"
  gets a read-only answer.
---

# Shipping a ticket

An open PR is the middle of the work. The ticket is done when its acceptance
criteria are proven on the last stage the repo has, which is production where
one exists. You own every step between. Nobody is waiting to be asked.

**Tracker.** Read the **Tracker** section of `.pstack-rails/config.md`, then
the adapter it names in `${CLAUDE_PLUGIN_ROOT}/trackers/`. With no tracker,
the evidence goes in the PR instead of a ticket comment.

**Delivery.** Read the **Delivery** section of `.pstack-rails/config.md`. It
says who merges and, per repo, the stages in order, with how code reaches
each one, where it runs, how to drive it and what must never be driven. When
the section or a repo's rows are missing, read the repo's
`.github/workflows/`, deploy config and README, write the rows, say so in one
line, and go on. That change gets its own PR on the workspace repo. Leave
the test identities and the Never drive column blank, because only the person
knows them, and read a missing `Merge` or `Deploy` as `user`. A config
written before 0.4.0 has a **Deploys** section with a `Go` line. Read `Go` as
`Deploy`.

**pstack.** The playbooks named below are in
`<pstack>/skills/poteto-mode/playbooks/`, where `<pstack>` is the path the
session orders give. Read each one before its step. `Merge: session` and
`Deploy: session` in the config are the operator's standing go for this
skill's merges and deploys. They are the request to land that Babysit step 9
and Shipping wait for, and they cover the deploys entry of poteto-mode's
Always-pause list. The rest of that list still pauses.

**Decision log.** Read `tickets/<branch>/decisions.tsv` first when you start
or resume (`implement-task`'s Decision log and resume part says how). Log one
row per step you finish with `"${CLAUDE_PLUGIN_ROOT}/scripts/decide"`: the
PR green, the verdict, the merge, each stage deployed, each stage's QA. Never
redo a step the log shows done, and re-check any claim you inherit before you
rely on it. To pause safely (a budget alarm, a blocker, the same gate failing
twice), push what exists as a `wip:` commit and log a resume note row first.

A status question ("is <KEY> live?", "where is <KEY>?") changes nothing. Read
the PRs, the deploy runs and what each stage serves, and answer.

## Input

$ARGUMENTS: a ticket key. The PRs, the deploy runs and the stage are looked
up.

## When you stop

These need the person. Anything else is yours.

| Condition | What you do |
| --- | --- |
| A deploy or a QA step would message a customer, move money or delete data | prepare it, show the exact action, wait |
| A standing order in the config names a gate | follow the order |
| Delivery says `Merge: user` or `Deploy: user` | get to that step, say exactly what is ready, and end the turn. The person's merge or go, or "ship <KEY>", resumes from there |
| A criterion cannot be driven safely on the last stage | step 5, the not-exercised row |
| Two fix rounds failed on the same criterion | step 6 |
| The verify command failed twice the same way | stop rerunning it. Log the failure, attack the premise (`<pstack>/skills/principle-attack-the-premise/SKILL.md`), and log a `premise` row |
| The premise gate refused a verify run (`premise-gate: blocked.`) | do as its message says: test the shared premise, log it with `scripts/decide premise ...`, then rerun. A gate you cannot satisfy is a stop: tell the person |
| The evidence says a goal or an acceptance criterion is wrong | `implement-task`'s Keep the tracker true section, the commitment row |
| Access you lack and cannot get | comment what and who, transition to `blocked` |

A wait covers that step only. Work that does not depend on the answer goes
on.

## 1. Get it green

Run pstack's Babysit playbook in `drive` mode on the ticket's PRs, lowest
first. You are the owner its step 4 names, so a conflict is yours. Merge the
base into the branch and push a new commit. A guard refuses force pushes, so
never rebase a pushed branch.

Green is local. A repo that has dropped CI verification (its workflows only
deploy, migrate or release) shows no verification checks on a PR, so there is
nothing to wait for and no "CI blocked" comment to post. Instead, in the
ticket's worktree, check out the PR head and run
`sh .githooks/pre-push --verify` (or the repo's verify command). A failure is
yours: fix it in a new commit and verify again. The same failure twice is a
stop, not a third try (see When you stop). Pushes and merges of a head
that has not passed are refused by the repo's hook and the session's verify
gate: never bypass either. A repo that still runs verification in CI keeps
those checks: wait for them too, as Babysit says.

Done when the forge says each PR can merge and the PR head has passed the
repo's verify command.

## 2. Verify, then merge

A PR that changes a verify gate, git hooks, CI or build/cache config is
reviewed once each of `implement-task`'s three self-checks is a refusal shown
in Verification or an `inconclusive` entry with its reason under Not verified,
which the reviewer judges. A break that got through still blocks. Else back to
the builder. A fix to those files repeats the checks.

Run pstack's Shipping playbook. The verdict on each PR comes from an agent
that did not write the code. It runs the change the way a user would, with
the repo's verify skill, and posts `PASS`, `PASS+NOTES` or `FAIL` on the PR.
A passing verify command is not a verdict. In Claude Code the verifier is a fresh
`pstack:poteto-agent` with `isolation: "worktree"` on the PR head. It stands
in for the Cursor cloud agent the playbook names, and is not a step to skip.
It is the PR's one independent review. Run no other independent verifier on
the PR before or beside it; a round after a fix runs this same verifier again
on the new head. Pass `model: "opus"` and `effort: "xhigh"` on that `Agent`
call.

Pick the review with `"${CLAUDE_PLUGIN_ROOT}/scripts/contracts-match"`, run in
the PR's checkout. It reads the repo's `test-tiers.json` `contracts` list and
the files the PR changes. On `review: blast-radius` the verifier follows
`<pstack>/skills/blast-radius/SKILL.md` (it is not model-invocable, so give the
verifier its path) instead of the normal review: a replacement, not an extra
one. On `review: normal`, including when the repo has no `contracts` list, it
is the normal review. When something breaks outside a PR's files that the list
missed, the fix adds that path to `contracts`. End its brief with the map from `implement-task`'s request block: the
files the PR changes, a file to compare with, the tests that cover it, and
what you already learned. Tell it to read them in one parallel batch and not
to explore beyond them unless something is missing.

Before the merge, record the baseline for step 4 on the stage the merge will
deploy to: the symptom or the absence the ticket changes, as numbers or a
capture.

After a verdict, record it:
`"${CLAUDE_PLUGIN_ROOT}/scripts/review-verdict" record <PASS|PASS+NOTES|FAIL>`
in the PR's checkout. Before the merge, check it:
`"${CLAUDE_PLUGIN_ROOT}/scripts/review-verdict" check`. Exit 0 means the
verdict stands: the branch's own change is the same after a rebase or a merge
of main, so do not review again. Exit 1 means the change differs (or the
verdict was `FAIL`): review again on the new head, at most one re-review. Exit
2 means no verdict is logged: record it or review.

The PR gate (`hooks/pr-verification.py`) refuses `gh pr ready` and
`gh pr merge` on a PR whose body has no Verification section holding command
output. Fill it from the builder's output, from the repo's verify run and from
the verdict; a check that could not run goes under Not verified as
`inconclusive`. Do not open a PR ready without it: `gh pr create --draft`
first.

Merge on a pass, the way the repo's history shows it merges. A `FAIL` goes to
step 6. Read the PR back and confirm it reads merged.

## 3. Deploy, lowest stage first

For each stage in the repo's Delivery rows, in order:

- **Pin what ships.** The ref, its head sha, and
  `git log --oneline <deployed sha>..<ref>`. Commits that belong to another
  ticket ship with yours. Name them.
- **One deploy per stage at a time.** List the runs first and wait for any in
  progress or queued.
- **Trigger** the way the row says. A merge that deploys is the trigger, so
  find the run it started. A dispatch is
  `gh workflow run <file> -R <owner>/<repo> --ref <ref>`.
- **Watch** with `gh run watch <run-id> -R <owner>/<repo> --exit-status`.
  Never cancel a deploy that is running. On a failure, read
  `gh run view <run-id> --log-failed`, name the cause, and go to step 6.
- **Confirm the revision.** A green run is not proof. Read what the stage
  serves (a deployment's commit, a version endpoint, a build id in the page)
  and check that it carries the merge commit. Note the time. Every log query
  in step 4 starts there.

Schema changes apply before the code that needs them. Each deploy leaves the
code already running in a working state.

A stage is promoted only after step 4 passes on the stage below it.

## 4. QA the stage

Prove every acceptance criterion against the deployed system. A local run
proves your working tree and nothing about the deploy.

1. **Baseline.** Use the one from step 2. For a later stage, take it before
   that stage's deploy.
2. **Drive** the scenario each criterion describes, through the real surface,
   with the repo's verify skill pointed at the stage's URL. Never drive what
   the Delivery row lists under Never drive. On production, write only as a
   test identity the row names. With none named, QA there is read-only.
3. **Check four things per criterion.** The stored fact, printed raw. What
   the user sees, agreeing with it. The old symptom gone since the deploy
   time. The neighbouring behaviour in the same flow unchanged.
4. **Wait on a condition, never a sleep.** Poll the store or the log with a
   timeout, and a queued deploy the same way. A timeout is a finding to
   diagnose.

A criterion that cannot be driven safely on this stage is named with the
reason. It is not a pass.

## 5. Record it

One comment on the ticket per stage:

```
**<Stage> QA <date>: PASS|FAIL** (PR #NNN merged, deploy <run id> green, <revision> at <time>)

<one line on how the scenario was driven>

| Criterion | Evidence |
| --- | --- |
| … | … |

Not exercised: <criterion and why, or "none">
```

Numbers and ids, no raw dumps, no secrets.

| Result | Tracker |
| --- | --- |
| PASS, a later stage remains | stays `in-review`. Go to step 3 for the next stage |
| PASS on the last stage, with a criterion not exercised | stays `in-review`. Name what the person must check and how, then stop |
| PASS on the last stage, every criterion exercised | `done`. When the tracker's automation moved it earlier, leave it and say so in the comment |
| FAIL | back to `in-progress`. Go to step 6 |

## 6. Fix what you find

A defect found at any step is yours, under the same ticket.

1. When production is broken for users, restore it first. Use the repo's
   rollback, or a revert PR through steps 1 to 3, and say what you rolled
   back.
2. Run pstack's Bug fix playbook with the QA evidence as the report. The
   reproduction lands before the fix. A `pstack:poteto-agent` writes it, on
   the model and effort `.claude/rules/pstack-models.md` gives bug fixes,
   passed on the `Agent` call, with `implement-task`'s map ending its brief:
   the files to edit, one file to mirror, the tests to run, and what the QA
   evidence already showed.
3. Ship the fix through steps 1 to 5 again, from the lowest stage.
4. After two failed rounds on the same criterion, stop repeating. Restore
   production to the last good revision, comment the evidence from both
   rounds, transition to `blocked`, and tell the person.

A defect that the ticket did not cause and that sits outside its repos gets
its own ticket through `pstack-rails:create-task`, linked from the comment.
The ticket you hold still finishes.

## 7. Close out

- Remove each worktree, only when status is clean there, and then the empty
  `tickets/<branch>/`. Each line runs on its own, after the one before it has
  returned, never side by side, with `<root>` and the other placeholders written
  out as `implement-task`'s section 2 says:

  ```sh
  cd <root>/tickets/<branch>/<repo> && git status --short
  cd <root>
  cd <repo> && git worktree remove <root>/tickets/<branch>/<repo>
  cd <root>
  ```
- At a meta-repo root, the submodule pointer moves in its own PR.
- When the ticket's container has a **Waves** section in its description, it
  is a planned project: follow
  `${CLAUDE_PLUGIN_ROOT}/skills/shape/playbooks/next-wave.md`. The reply names
  each ticket that can start now, each blocker that no longer holds, and the
  checkpoint that waits on the person, when one does.
- Reply with the goal, what shipped, the evidence per stage, and anything a
  person still owes. Every claim in it cites its evidence or is labelled
  `measured`, `inferred` or `guess`; a check that could not run is
  `inconclusive`, never a pass.

Done when the last stage's QA comment says PASS and the ticket is `done`.
