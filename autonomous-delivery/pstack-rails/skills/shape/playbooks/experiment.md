# Experiment

**You own the evidence, not the product.** This playbook writes no code and
opens no branch. It ends with one ticket that builds the test and carries the
ready cue, and one dated check in the human QA pass that reads the kill line.

Use it when the open question is whether someone wants this. Its answer
comes from what people do, takes days, and usually puts something in front
of them.

**Target:** about 1 USD, the review included. This playbook starts no
explorers of its own unless the test changes existing code.

| First line | Diagrams | Reviewers | plan.json |
| --- | --- | --- | --- |
| `Experiment:` | none allowed | 1 | no |

1. **Name who should want it and what they would do if they did**: an
   action someone can observe, never an opinion. "Three of ten visitors
   leave an email" is one. "People like it" is not.
2. **Design the cheapest test of that action**, smaller than the first wave
   of building the real thing: a page, a message to ten people, a fake
   door, a manual version of the service.
3. **Write the kill line**: "By <YYYY-MM-DD>, if <the action, with a
   number> has not happened, stop or change direction." Set it before the
   test runs. When the person will not name one, propose one for them to
   accept or edit.
4. **Big picture, short.** Three lines of text: who, what they see, what is
   measured.
5. **Write the facts** of two tickets (`../filing.md`). The build ticket is
   `File: full`, by `../ticket-rules.md` (one repo, criteria the builder can
   check, no GitHub Actions checks or crons).
   - Its acceptance criteria are what the builder can prove before it closes:
     the test is built and people can reach it, and **the measurement works**,
     shown by a test action that is counted once and can be told apart from
     real ones.
   - The kill line is not one of them: the ticket would stay open until the
     date. Its Non-goals name the human QA pass ticket that holds it.
   - Its Known facts hold what the test puts in front of people, which becomes
     its Functional requirements. Anything that reaches a customer, a real
     payment or a public page follows the standing orders for that.

   The other is the project's human QA pass ticket, `File: pass`, with `Key:`
   when it exists and the config's `Human QA label` (such as
   `ready-for-andres`). Its acceptance criteria are the check of the kill line:
   the date, where to read the number, the line it is read against, and what
   each result means. A pass is brought back to `shape` with the evidence, as a
   `system` or a `change`, and a fail stops the idea, with what would reopen it.
6. **The one checkpoint**: what level 0 found, the action, the test, the kill
   line and those three lines. Take `../levels.md`, "Showing a checkpoint":
   the review, `scripts/session-cost --append` (`--playbook experiment --level
   Experiment --target 1`), `scripts/checkpoint check`, `scripts/shape-save`,
   then the reply. This is the only yes it needs.
7. Log the answer with `scripts/checkpoint log`, then `scripts/shape-save`. On
   the yes, file both from the folder (`../filing.md`, "Filing the tickets").
8. The helper hands the build ticket over (`../SKILL.md`, "Handing over"): the
   `ready` status and the ready cue in the same step (such as Todo and
   `ready-for-dev`). The human QA pass ticket never gets that cue.
9. **Last**, on every way out, run `scripts/session-cost --append` again, with
   the same flags. After a hand-over or a logged `no`, then land the shape's
   files (`../SKILL.md`, "Landing the shape"), as after a filing run that
   stopped halfway. Every other way out lands the cost alone (same section).

**Reply:** the action, the test, the kill line, the ticket's key, the human
QA pass ticket's key, and the date the result will be read.
