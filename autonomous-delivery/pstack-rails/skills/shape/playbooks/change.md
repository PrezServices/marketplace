# Change

**You own the commitment, not the design.** This playbook writes no code and
opens no branch. It ends with one ticket that carries the ready cue.

Use it for one known change to something that exists: copy, a fix, a small
feature, a setting.

**Target:** 1 to 3 USD, the review included.

| First line | Diagrams | Reviewers | plan.json |
| --- | --- | --- | --- |
| `Change:` | `before`, `after` | 1 | no |

1. **Check it is one ticket.** Move to `system`, and say so, when the work
   needs three or more tickets each with its own goals and criteria, when
   its slices meet at a contract or schema that needs an owner, or when you
   are about to number titles. Slices that share this ticket's criteria
   stay here as sub-tasks.
2. **Write the commitment**: Goals, Non-goals and Acceptance criteria, by
   `create-task`'s rules and `../ticket-rules.md` (logic in the service, one
   repo, criteria the builder can check, no GitHub Actions checks or crons).
   In a shaped project, name the north star criterion the change advances.
   When it advances none, say so at the checkpoint. In a shaped project also
   run `next-wave.md`, steps 1 and 2, with this ticket in the plan, and show at
   the checkpoint a flag it adds. Write that plan to a temporary file: this
   change has its own shape folder, whose `facts.md` holds this change alone,
   and no `plan.json`.
   The commitment goes in `facts.md` (`../filing.md`) as `File: full` entries,
   one for the ticket and one for each sub-task, with its Paths and Known
   facts. A check only a person can do goes in a `File: pass` entry. Its
   `Container:` is the project's key, or `none`.
3. **Draw `before` and `after`**: two small flowcharts of what the change
   touches, as it works now and as it will.
4. **Offer a design review** when a trigger in `system.md` applies. The offer
   goes in the one checkpoint. Only a review the person accepts adds a yes.
5. **The one checkpoint**: what level 0 found, then the commitment and the
   two diagrams, on one page. Take `../levels.md`, "Showing a checkpoint":
   the review, `scripts/session-cost --append` (`--playbook change --level
   Change --target 3`), `scripts/checkpoint check`, `scripts/shape-save`, then
   the reply. This is the only yes a change needs.
6. Log the answer with `scripts/checkpoint log`, then `scripts/shape-save`. On
   the yes, file it from the folder (`../filing.md`, "Filing the tickets").
   The helper writes it in full and hands it over (`../SKILL.md`, "Handing
   over"): the `ready` status and the ready cue in the same step (such as Todo
   and `ready-for-dev`).
   A ticket filed into a shaped project is
   then added to its plan by `next-wave.md`, step 7. That asks for no second
   yes unless it stops the wave being routine.
7. **Last**, on every way out, run `scripts/session-cost --append` again, with
   the same flags. After a hand-over or a logged `no`, then land the shape's
   files (`../SKILL.md`, "Landing the shape"), as after a filing run that
   stopped halfway. Every other way out lands the cost alone (same section).

**Reply:** the ticket's key, what it commits to, and what was spent against
the target.
