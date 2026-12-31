# Question

**You own the decision, not the code.** This playbook writes no code and
opens no branch. It ends with one spike ticket that carries the ready cue.
The spike's code is thrown away and never merges.

Use it when nothing can be designed until a technical fact is known.

**Target:** about 1 USD, the review included. This playbook starts no
explorers of its own.

| First line | Diagrams | Reviewers | plan.json |
| --- | --- | --- | --- |
| `Question:` | none allowed | 1 | no |

1. **Write the decision the answer settles**, and what each answer leads
   to: "If yes, we build X as a `system`. If no, we stop, or do Y." A
   question whose answers lead to the same next step is not worth a spike:
   say so and stop.
2. **Climb only as far as needed.** Take the lowest rung that can settle it:
   look it up, measure what exists, then a spike. When a lookup or a
   measurement settles it now, give the verdict in the reply and file
   nothing.
3. **Fix the bar before the run**: what is measured, how, and the result
   that means go, no-go, or go with a change. A bar set after the numbers
   are seen is not a bar.
4. **Write the facts** of the one ticket, a spike, as `File: full`
   (`../filing.md`), by `../ticket-rules.md` (one repo, criteria the builder
   can check, no GitHub Actions checks or crons).
   - Goals are what will be known, never what will be built.
   - Acceptance criteria are the measurements and the written verdict.
   - Its Known facts say that the code lives only on the ticket's branch and
     nothing merges.
   - It waits for nothing but a `setup` ticket whose credential it cannot
     run without.
   - A check only a person can do goes in a `File: pass` entry.
5. **The one checkpoint**: what level 0 found, the decision, the method, the
   bar, and what the spike will not answer. Take `../levels.md`, "Showing a
   checkpoint": the review, `scripts/session-cost --append` (`--playbook
   question --level Question --target 1`), `scripts/checkpoint check`,
   `scripts/shape-save`, then the reply. This is the only yes it needs.
6. Log the answer with `scripts/checkpoint log`, then `scripts/shape-save`. On
   the yes, file it from the folder (`../filing.md`, "Filing the tickets").
   The helper hands it over (`../SKILL.md`, "Handing over"): the `ready` status
   and the ready cue in the same step (such as Todo and `ready-for-dev`).
7. **When the spike lands**, its report ends in one verdict against the bar.
   On go, hand the idea to `change` or `system` with the report as input. A
   shortcut the spike took that must not carry over is listed in the report,
   and the playbook that follows copies that list into the ticket it
   concerns.
8. **Last**, on every way out, run `scripts/session-cost --append` with the
   same flags. After a hand-over or a logged `no`, then land the shape's files
   (`../SKILL.md`, "Landing the shape"), as after a filing run that stopped
   halfway. Every other way out lands the cost alone (same section).

**Reply:** the decision, the bar, the ticket's key, and what follows each
verdict.
