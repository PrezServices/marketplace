# Levels

Every playbook uses this file for what a checkpoint shows, who answers it
and where it waits.

## One yes, or a yes per level

| Work | Checkpoints |
| --- | --- |
| `question`, `experiment`, `change` | **One.** Level 0 and the commitment are shown together, and the yes goes all the way to the hand-over |
| `next-wave`, when it is routine | **One.** The verdicts and the wave's commitments are shown together |
| `system` | **One per level**, 0 to 3. Agreement on one level is not agreement on the next |

A next wave is **routine** when the north star, the parts, the thin slice
and the order of the later items all still hold. Rewording, splitting,
merging or cancelling a stub inside that cut is routine. When one of the
four has to change, it is not: the work goes back to that level of
`system.md` and takes a yes per level from there.

Small work that turns out to be a `system` takes the `system` checkpoints
from level 1 on. The config's `One yes` line lists the playbooks that take
one. A playbook it leaves out takes a yes at level 0 and another at its own
checkpoint. With no such line, the table above holds. `system` is never on
it.

## The levels

| Level | What is agreed | Main form | Used by |
| --- | --- | --- | --- |
| 0. The idea | The idea restated in two sentences, the playbook and the modifier | Text in chat | every playbook |
| 1. The big picture | The north star, the parts and what flows between them | Diagram, drawn from the text | System, Experiment (short) |
| 2. The cut | The thin slice, the unknowns settled first, each later item in order | The level 1 diagram with the slice and the order marked | System |
| 3. The wave | What each ticket that can start now commits to | Goals and acceptance criteria per ticket, on one page | System, Next wave, Change, Question |
| 4. Design review | Architecture and infrastructure of one ticket or part | Diagram and a decision table | optional, any playbook |
| Floor | Functional requirements, tech decisions, code | Not asked. Seen through the PR and QA | the build side |

## Rules

1. **In a `system`, nothing is worked on below a level that has no yes.** No
   explorer, no draft and no ticket for a lower level starts while a
   checkpoint waits. In small work the commitment is drafted before the one
   yes, and no ticket is written in full before it.
2. **A yes covers what its checkpoint showed.** In a `system` that is one
   level: a yes on the big picture approves neither the cut nor a ticket.
3. **A checkpoint reads in a minute or two.** When it does not, it is cut
   down, not split in two.
4. **One diagram is carried down the levels.** Each level adds a layer to the
   same picture. A second diagram for the same idea is a defect.
5. **Text is the source.** The big picture is text in the project
   description. The diagram, and a video when there is one, are drawn from
   it. A change to the plan changes the text first.
6. **Video is made only when the person asks**, at any level and for any
   modifier, `client` included. One that is asked for follows pstack's
   `ketchup-video` rules for slides, subtitles and rendering.
7. **A rule a script can check is a check.** In a project,
   `scripts/shape-check` runs before every checkpoint from level 2 down, and
   its output is part of the checkpoint.

## What a checkpoint holds

A checkpoint is one project update in the tracker. When there is no shaped
project to post it to, as at level 0 and in most small work, it is the
session's reply.

```
<Level <n>, or the playbook's name>: <what needs a yes, in one sentence>

<the artifact for this level, or its link>
Links: <diagram> · <video, when made> · <design review, when open>

Principles applied: <ID and the choice each one changed, or "none applied">
Open questions: <numbered, each with a recommended answer>
Spent so far: $<amount> of a $<target> target
```

The project description always carries the current links, so nobody has to
scroll the updates to find them.

## Who answers

The config's **Tracker** section has one `Approver` line per level, and one
for the single checkpoint of small work. A missing line means the owner. A
level is handed to the session only after the replay below agrees with the
owner often enough, and it goes back to the owner when it stops agreeing.

## The checkpoint log

Each answered checkpoint adds one row to the workspace's checkpoint log:
date, project, level, what was proposed, what the person answered, and their
reason in their own words.

- A reason that appears a second time is proposed as a principle, in rule
  form: "When X conflicts with Y, choose X, because Z." The person accepts,
  rewords or refuses it. Only the person changes the principles file.
- Every principle keeps the log rows it came from, so it can be traced and
  withdrawn.
- A principle that could not reject any plausible proposal is not one.
- **Replay.** Before a level is delegated, the session is given past
  checkpoints of that level without the answers, and its calls are compared
  with the person's.

## The alarm

Planning one idea has an alarm at the amount in the config's `Planning
alarm` line. With no line there is no alarm, only the playbook's target. It
is an alarm, never a stop. When spending passes it, the session says what
was spent, at which level and what is left, and the person decides whether
it goes on. Each playbook also names a target, reported at every checkpoint.
