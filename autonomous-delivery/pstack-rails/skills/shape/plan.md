# The plan of a shaped project

`playbooks/system.md` writes the plan and `playbooks/next-wave.md` keeps it
true. This file is the shape both use. `SKILL.md` has the full command for
each script.

## The JSON plan

Kept in `.pstack-rails/shapes/<slug>/plan.json` and rebuilt from the tracker
each time:

```json
{"criteria": [{"id": "C1", "measure": "...", "guardrail": "..."}],
 "tickets": [
  {"key": "A", "title": "Store", "kind": "contracts", "criterion": "C1",
   "stub": false, "ready": true, "blockedBy": []},
  {"key": "B", "title": "Sync", "kind": "feature", "criterion": "C1",
   "stub": true, "ready": false,
   "blockedBy": [{"key": "A", "artifact": "the Store port and its fake"}]}
]}
```

- `key` is a short label, or the tracker key in a plan rebuilt from the
  tracker. Filing leaves a plan's labels as they are: `filed.json` holds the
  key of each, and `scripts/shape-filing plan <folder>` prints the plan with
  them. A description written after other filing comes from a plan rebuilt
  from the tracker into a temporary file (`playbooks/next-wave.md`, step 7).
- `stub` is true while the ticket is commitment only. `ready` is true when
  the tracker shows the ready cue on it.
- Leave `criteria` and each `criterion` out for a project with no north star
  table.
- Done tickets leave the plan, and so does a blocker that is done. An open
  blocker in another project stays, with that ticket in the plan.
- The human QA pass ticket stays out: it is cleared at the end of a wave and
  blocks nothing.
- A blocker goes in only with its **artifact**, the thing from that ticket
  this one cannot start without. "Comes first" and "same area" are not
  artifacts. When you cannot name one, there is no blocker.

| `kind` | What it is |
| --- | --- |
| `setup` | Work only a person can do: a console, a credential, a decision |
| `scaffold` | A repo, its verify command and pre-push gate, its deploy path |
| `contracts` | A seam: a schema, a port with its fake, a registry, a shell, fixtures |
| `core` | Shared logic proven on its own |
| `spike` | A question answered by a prototype |
| `feature` | One behaviour a user can see |
| `integration` | Fakes swapped for real parts, the end-to-end check, stage QA |
| `docs` | Recipes and guides. Blocks nothing |

## The two scripts

Both read the plan on stdin, and exit 0 with nothing to report, 1 with
flags, and 2 on a plan they cannot read, which is fixed first.
`scripts/graph --mermaid` prints the same plan as the Mermaid source of the
`waves` diagram, with no flags.

| `scripts/graph` flag | What to do |
| --- | --- |
| `no artifact` | Name the artifact, or remove the blocker |
| `late setup` | Remove the blocker, so the person can start on day one |
| `docs blocks` | Remove the blocker. What the build needs from it is a contract |
| `chain`, `narrow`, `fan-out` | Report it. The cut does not change for it |

Every `scripts/shape-check` finding is fixed before the checkpoint.

## The project description

The adapter says where it goes (a Linear Project's description, a Jira
Epic's, a GitHub parent issue's). An update sends all of it. When the adapter
cannot write to the container, put it in a ticket titled "<project>: plan" in
the container, and say so.

````markdown
<the problem and the outcome, in three to five sentences>

## North star

| # | Criterion | Measure | Baseline | Target | Guardrail | Proven by |
| --- | --- | --- | --- | --- | --- | --- |

By <YYYY-MM-DD>, if <test> is not true, stop or change direction.

## Big picture

<the text the diagram is drawn from>

### Diagram: container

```mermaid
flowchart LR
  <a block per part, an arrow per flow>
```

## Waves

<the later items in order, then the output of scripts/graph, pasted as printed>

## Blockers

| Ticket | Waits for | Artifact |
| --- | --- | --- |

## The person's steps

<each setup ticket, each decision, and the human QA pass>
````

The line under the north star table is the kill line. It is optional, and
present only when there is one.

The `## Waves` heading is never renamed: `create-task`, `curate-task` and
`ship-task` know a planned project by it. A **Premises** or **Kill line**
section from an older plan is kept as it is, and only the person changes it.
