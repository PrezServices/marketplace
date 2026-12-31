# Filing from the folder

The session that plans does not write the tickets. It puts their facts in the
shape folder before the checkpoint, and after the yes a fresh helper files them
from that folder alone. `scripts/shape-filing` keeps each ticket to one create,
also when a run dies and another goes on.

## The facts

`<folder>/facts.md` is all the helper knows about the work. Write it before
every checkpoint, level 0 included: what is known so far, with `## Tickets`
empty until there are tickets. A section with nothing to say yet says so in one
line, and so does a part of a ticket.

````markdown
# Facts: <slug>

Container: <new "<name>" | the key or URL of the open one | none>
Cost row: --project <name> --playbook <name> --level "<level>" --target <usd>

## North star
<the problem and the outcome, and the table>

## Big picture
<the text, and the source of the `container` diagram when the project has one>

## The person's steps
<only for a project>

## Tickets

### <ticket>: <title>

File: <full | stub | setup | pass | none>
Key: <the tracker key, only when the ticket is already in the tracker>
Repo: <owner/repo>
Criterion: <C1, or none and why>

#### Goals
#### Non-goals
#### Acceptance criteria
#### Paths
#### Known facts
````

- `Cost row:` holds the flags this playbook gives `scripts/session-cost
  --append`. The helper's saves record this session's row with them.
- `<ticket>` is the ticket's `key` in `plan.json`. There is one entry for each
  ticket of the plan, and one for each ticket the plan leaves out: the human QA
  pass, a sub-task (with a `Parent: <ticket>` line) and the ticket of a
  playbook that has no plan.
- A ticket of kind `setup` is a person's: `File: setup`, never `full` or
  `stub`.
- A check only a person can do goes in the `pass` entry, the human QA pass,
  with `Key:` when that ticket exists. The entry takes the title `create-task`
  gives the pass ticket ("The pass ticket"), or the title of the one that
  exists, so that it is found.
- A ticket of `plan.json` takes its blockers from the plan. Any other entry
  names each as a line `**Blocked by** <KEY>: <artifact>` under Known facts.
- **Paths** are read on current `main` by this session before it writes them.
  What it looked for and did not find is written as not found. The helper
  reads no code.
- What the ticket needs and nobody can tell from its title goes in Known
  facts: contracts, values, limits, tables, decisions and gates.
- A name filed under an earlier yes is never given to another ticket. A ticket
  that is already in the tracker carries `Key:`, or is `File: none`, also when
  its name is its tracker key.
- After a filing run that stopped, before a new checkpoint, look in the tracker
  for tickets it left that `filed.json` lacks, and give each its `Key:`.
- `plan.json` keeps its labels after filing: `filed.json` holds their keys, and
  `scripts/shape-filing plan <folder>` prints the plan with them.
- After the yes the facts are not edited. A change to a commitment is a new
  checkpoint.

| `File:` | What the helper does | Status and label |
| --- | --- | --- |
| `full` | Writes the ticket in full and hands it over | `ready` and the `Ready cue` |
| `stub` | Writes the commitment, with "Design when its turn comes" as its Functional requirements | `backlog`, no cue |
| `setup` | Writes a person's work in full | `ready` when nothing blocks it, else `backlog`; no cue |
| `pass` | Finds the human QA pass by its title first, then adds the checks to it or creates it | `backlog` and the `Human QA label` |
| `none` | Leaves it as it is. One line of why is enough, with no parts | unchanged |

## Filing the tickets

After a logged `yes` and the `scripts/shape-save` that follows it:

1. Run `scripts/shape-filing check <folder> --yes`. On a finding, stop: start
   no helper and say which finding. With no logged yes for the folder's stamp,
   nothing is filed.
2. Make one `Agent` call with `subagent_type: "pstack:poteto-agent"`, and
   `model` and `effort` passed from the `shape filing` line of the workspace's
   model rules, or `sonnet high` when that line is missing. Its prompt is the
   brief below, and nothing from the conversation.
3. Wait for it. While it runs, this session writes nothing to the tracker and
   starts no second helper.
4. Run `scripts/shape-filing check <folder> --yes` again: `filed:`, `missing:`
   and `finished:` say how far it got. A ticket missing or `finished: no` means
   the run stopped: start one more fresh helper with the same brief. When that
   one stops too, say what is missing and why, and start no third.
5. Finished or not, take the playbook's last step: `scripts/session-cost
   --append` with the flags of `Cost row:`, then `scripts/shape-save`, then
   land the shape's files (`SKILL.md`, "Landing the shape"). The keys, the
   answer and the cost reach `main`, also after a run that stopped halfway.

   A later session first fetches and looks for the branch on origin that last
   changed `<folder>`, normally `shape/<slug>`. When it holds keys or rows that
   `main` lacks, work on that branch at origin's commit, finish filing and land
   it. Only when it holds nothing `main` lacks, make `shape/<slug>` again from
   `origin/main`, just fetched.

In the brief, `<root>` is the workspace root, `<slug>` the shape's, `<pstack>`
the pstack folder session start names, `<plugin>` the plugin folder `SKILL.md`
names and `<adapter>` the path of the adapter file the config names.

```text
File the approved tickets of a shape folder, in create-task's filing mode.

Your operating skill: <pstack>/skills/poteto-mode/SKILL.md
How to file, its "Filing mode" section: <plugin>/skills/create-task/SKILL.md
Shape folder: <root>/.pstack-rails/shapes/<slug>
Workspace config: <root>/.pstack-rails/config.md
Tracker adapter: <adapter>
Ticket rules: <plugin>/skills/shape/ticket-rules.md
Plugin folder, which is CLAUDE_PLUGIN_ROOT: <plugin>

Run the scripts from the workspace root, <root>. Start no helpers or agents.
Change no file of a repo.

Your target is $1.50 for this run.
```

The reply says what each helper cost, with `scripts/session-cost --agent <id>`.
