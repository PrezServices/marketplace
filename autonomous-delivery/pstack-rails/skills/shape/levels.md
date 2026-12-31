# Levels

Every playbook uses this file for what a checkpoint shows, how it is checked,
who answers it and where it waits.

## One yes, or a yes per level

| Work | Checkpoints |
| --- | --- |
| `question`, `experiment`, `change` | **One.** Level 0 and the commitment are shown together, and the yes goes all the way to the hand-over |
| `next-wave`, when it is routine | **One.** The verdicts and the wave's commitments are shown together |
| `system` | **One per level**, 0 to 3. Agreement on one level is not agreement on the next. One for all four only when the person asked for it (rule 1) |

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

Any `Level 0:` checkpoint follows the `Level 0:` row of `system.md`'s table,
`context` diagram included. Small work under one yes has no level 0
checkpoint.

## The levels

| Level | What is agreed | Main form | Used by |
| --- | --- | --- | --- |
| 0. The idea | The idea restated in two sentences, the playbook and the modifier | Text; a `Level 0:` checkpoint adds a `context` diagram | every playbook |
| 1. The big picture | The north star, the parts and what flows between them | `container` and `sequence` diagrams, drawn from the text | System |
| 2. The cut | The thin slice, the unknowns settled first, each later item in order | The `container` diagram with the slice and the order marked | System |
| 3. The wave | What each ticket that can start now commits to | Goals and acceptance criteria per ticket, on one page | System, Next wave, Change, Question |
| 4. Design review | Architecture and infrastructure of one ticket or part | A decision table | optional, any playbook |
| Floor | Functional requirements, tech decisions, code | Not asked. Seen through the PR and QA | the build side |

## Rules

1. **In a `system`, nothing is worked on below a level that has no yes.** No
   explorer, no draft and no ticket for a lower level starts while a
   checkpoint waits. The one exception: the person asked for one checkpoint
   for the whole system. Only then are levels 0 to 3 drafted and shown
   together as `Levels 0 to 3:`, with nothing created before the yes. In
   small work the commitment is drafted before the one yes, and no ticket is
   written in full before it.
2. **A yes covers what its checkpoint showed.** In a `system` that is one
   level: a yes on the big picture approves neither the cut nor a ticket.
3. **A checkpoint reads in a minute or two.** When it does not, it is cut
   down, not split in two.
4. **One diagram of each required kind, none beyond them.** The playbook's
   table names the kinds. A later level marks up the same `container`
   diagram instead of drawing another.
5. **Text is the source.** The big picture is text in the project
   description. The diagram, and a video when there is one, are drawn from
   it. A change to the plan changes the text first.
6. **Video is made only when the person asks**, at any level and for any
   modifier, `client` included. One that is asked for follows pstack's
   `ketchup-video` rules for slides, subtitles and rendering.
7. **A rule a script can check is a check.** `scripts/checkpoint check` runs
   before every checkpoint. In a project, `scripts/shape-check` runs before
   every checkpoint from level 2 down, and its output is part of the
   checkpoint.

## What a checkpoint holds

A checkpoint is always the session's reply. When there is a shaped project,
its tracker update is a copy of that reply.

````markdown
<the label from the playbook's table> <what needs a yes, in one sentence>

<the artifact for this level>

### Diagram: <name>

```mermaid
<flowchart LR, or sequenceDiagram for `sequence`>
```

Links: <the project, a video or a design review, when there is one>

Principles applied: <ID and the choice each one changed, or "none applied">
Ready checklist: <each row that does not hold and why, "every row holds", or "no file">
Open questions: <numbered, each with a recommended answer, or "none">
Spent so far: at least $<amount> of a $<target> target
````

One `### Diagram:` block per diagram the table names, and none when it names
none. The `graph` keyword is refused: write `flowchart`. The last four lines
start their line, unbolded.

The project description always carries the current links, so nobody has to
scroll the updates to find them.

## Showing a checkpoint

Every playbook takes these steps where it names this section. Its table gives
the first line, the diagrams, the reviewers and whether there is a
`plan.json`. `SKILL.md` has the full command for each script. `<folder>` is
`<root>/.pstack-rails/shapes/<slug>/`, in the workspace root, and `<slug>` a
short name for the idea: one folder per idea, the same one at every level.

**Be on a branch that holds only the shape's files before you write one**:
`scripts/shape-save` refuses `main`. On `main`, or on a branch that holds
other work, make `shape/<slug>` from `origin/main`, just fetched.

1. **Remove the `review.json` of an earlier round**, or `check` could stamp
   text nobody reviewed. **Write the files** in `<folder>`: `plan.json` where
   the table says so (`plan.md`), `facts.md` (`filing.md`, "The facts"), then
   `checkpoint.md` from the template above. Its cost line reads `Spent so far:
   at least $<amount> of a $<target> target, before the review`, with the total
   `scripts/session-cost` prints.
   When the session did other work before this playbook (a `next-wave` that
   `ship-task` starts, say), take it from `scripts/session-cost --since <when
   the playbook started, ISO 8601>`. When it exits 2, write `Spent so far: not
   measured, <its reason>`, never a guess.
2. **Run `scripts/checkpoint check <folder>`** once and fix everything it
   prints except what it says about `review.json` or a reviewer, and run
   `scripts/shape-filing check <folder>` and fix what it prints. Then **run
   `scripts/checkpoint hash <folder>`** and keep the value: the review is
   tied to it.
3. **Run the review** (below) and wait for every report.
4. **Answer every finding** in `<folder>/review.json`, `[]` when there is
   none:

   ```json
   {"checkpoint": "<first line>", "reviewed": "<hash of step 2>",
    "reviewers": ["<agent id>"],
    "findings": [{"title": "...", "answer": "fixed", "reason": "..."}]}
   ```

   `fixed`: the text or the plan changed because of it, raising it under
   `Open questions:` included. `rejected`: no change, with why. `open`: left
   for a later level, with why.
5. **Run `scripts/session-cost --append`**, so the ledger row includes the
   review. `--project` is the slug until there is a project. The row always
   records the whole session: the script refuses `--since` with `--append`.
   Then, only when a finding was answered `fixed`, refresh `Spent so far:`,
   measured as in step 1. Otherwise leave the reviewed text byte for byte:
   `check` refuses text that changed with no `fixed` finding. A change no
   finding asked for needs a new review.
6. **Run `scripts/checkpoint check <folder>`** and fix what it prints. A
   change to the text or the plan here goes back to the check of step 2 and a
   new review, unless a finding was answered `fixed`. Never answer `fixed`
   for a change no finding caused.
7. **Run `scripts/shape-save <folder>`**, because the machine can be gone
   before the answer comes. It pushes the folder and the two logs on the
   current branch. Fix what it prints. When it cannot push for a reason you
   cannot fix, such as no access, say so in one line after the checkpoint.
8. **Reply with the text of `checkpoint.md`, then the `Checked:` line** that
   step 6 printed. Never write that line into `checkpoint.md`: it would change
   the hash. A Stop hook sends back a checkpoint without it.
9. **On the answer**, first check that the folder holds the checkpoint you
   showed: the first 12 characters of `scripts/checkpoint hash <folder>` are
   the value of the `Checked:` line of your reply. When they differ, or the
   folder is gone, read it back first (below). **Before you touch the
   folder**, run `scripts/checkpoint log <folder> --project <name> --link
   <url> --answer <yes|no|changes> --reason "<their words>"`. No field may be
   blank: before there is a project, use the slug and `none`. Then run
   `scripts/shape-save <folder>` again. On `changes`, revise and take these
   steps again, review included.

**When `<folder>` is gone or holds another checkpoint**, the machine was
replaced while the checkpoint waited. Fetch the branch that
`scripts/shape-save` last named from origin and put the workspace on it at
origin's commit. When that branch was merged and is gone, `main` has the
folder. Check the hash again, and never write the files again from the
conversation: the stamp would not match them.

## The review

Every checkpoint is reviewed before it is shown. `Level 2:` and `Levels 0 to
3:` take two reviewers, one on each of the first two entries of the
`interrogate reviewers` line of the workspace's model rules. Every other
checkpoint takes one, on the `shape reviewer` line, or `sonnet high` when
that line is missing.

Each reviewer is an `Agent` call with `subagent_type: "general-purpose"` and
`model` and `effort` passed, made by this session: `check` looks for its
transcript here. The human QA pass ticket is not reviewed.

Its prompt is this brief. `<root>` is the workspace root, `<pstack>` the
pstack folder session start names, `<plugin>` the plugin folder `SKILL.md`
names. The last line goes to a single reviewer only.

```text
Review a checkpoint before the person sees it.

Shape folder: <root>/.pstack-rails/shapes/<slug>
What counts as a finding: <pstack>/skills/interrogate/SKILL.md
Ticket rules: <plugin>/skills/shape/ticket-rules.md
Principles: <root>/.pstack-rails/principles.md
Ready checklist: <root>/.pstack-rails/ready-checklist.md

Read the shape folder, the rules above and the files the plan names, and
nothing else. With no plan.json, checkpoint.md is the plan. Skip a file that
is missing. Change no file, and start no helpers or agents.

From interrogate take only its standard for a finding: proven by a run or by
a quoted line. Do not take its fan-out or its worktrees.

Look for a rule, principle or checklist row that a commitment breaks, a claim
nothing supports, a diagram that does not match the text, and an entry of
facts.md that does not match checkpoint.md. In a cut, also look for a missing
seam, a hidden dependency, a slice that skips a real part, and an item that
advances no criterion.

Report each finding with a title, the evidence and what is expected, or "no
findings".

Your target is $0.50 for this review.
```

## Who answers

The config's **Tracker** section has one `Approver` line per level, and one
for the single checkpoint of small work. A missing line means the owner. A
level is handed to the session only after the replay below agrees with the
owner often enough, and it goes back to the owner when it stops agreeing.

## The checkpoint log

`scripts/checkpoint log` keeps `.pstack-rails/checkpoints.tsv`, one row per
answered checkpoint: `date project link level proposed answer reason
checked`. The reason is the person's own words. It refuses a file with
another header: rename that one and log again.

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
`scripts/session-cost` measures what was spent. For the alarm too, earlier
work of the session is left out with `--since` ("Showing a checkpoint",
step 1).
