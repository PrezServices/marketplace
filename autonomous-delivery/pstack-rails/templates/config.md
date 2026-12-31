# pstack-rails config

The project's own facts for pstack. Written by `/pstack-rails:setup`; edit it
by hand or re-run setup. Removed by `/pstack-rails:teardown`. pstack decides
how to do the work; this file says what the workspace is.

## Repos

Each folder below is its own repo. Branch, commit and open PRs inside the repo
the change belongs to.

| Folder | Repo | What it is |
| --- | --- | --- |
| `<folder>` | `<owner/repo>` | <one line> |

## Tracker

- **Adapter:** `<linear | jira | github-issues | none>` (`${CLAUDE_PLUGIN_ROOT}/trackers/<adapter>.md`)
- <the adapter's keys: Linear team key; Jira cloud id, project key, board id; GitHub issues repo and project number>
- **Human QA label:** `<label name, or none>`
- **Ready cue:** `<label name, or none>`
- **One yes:** `question, experiment, change, next-wave`
- **Approver, one yes:** `owner`
- **Approver, level 0:** `owner`
- **Approver, level 1:** `owner`
- **Approver, level 2:** `owner`
- **Approver, level 3:** `owner`
- **Approver, level 4:** `owner`
- **Planning alarm:** `<amount in USD, or none>`
- **Shape runs:** `cloud`
- **Shape environment:** `<name of the cloud environment, or none>`
- **Shape repos:** `<owner/repo, owner/repo>`

| Line | Values | When it is missing |
| --- | --- | --- |
| `Ready cue` | The label that marks a ticket ready to build, or `none` | As `none` |
| `One yes` | The `pstack-rails:shape` playbooks that take one yes for everything | `question`, `experiment`, `change`, `next-wave` |
| `Approver` | Who answers that checkpoint: `owner` or `session` | `owner` |
| `Planning alarm` | The amount in USD at which planning one idea raises an alarm, or `none` | As `none` |
| `Shape runs` | Where `pstack-rails:shape` runs: `cloud`, where a session on a computer answers with a launch link, or `local` | As `local` |
| `Shape environment` | The name or ID of the cloud environment the launch link selects, or `none` | As `none`: the link selects no environment |
| `Shape repos` | The repos every launch link names, as `owner/repo`, separated by commas | The link names the workspace's own repo and those the idea touches |

With `none`, the workspace works without tickets: requests go straight to
`/pstack:poteto-mode`, and the keys, the lines from `Ready cue` to
`Shape repos` and both tables are removed.

| Logical status | Status in the tracker |
| --- | --- |
| `backlog` | |
| `ready` | |
| `in-progress` | |
| `in-review` | |
| `done` | |
| `blocked` | |
| `cancelled` | |

A status left blank is skipped by the skills, which say so.

## Forge

- **Forge:** `<GitHub (gh) | other>`

## Delivery

A ticket is done when its acceptance criteria are proven on the last stage
below. `pstack-rails:ship-task` reads this section.

- **Merge:** `<session | user>`. `session`: the session merges a PR once it
  is green and an agent that did not write it has verified it. `user`: the
  session gets the PR merge-ready and waits for the merge.
- **Deploy:** `<session | user>`. `session`: the session triggers deploys that
  need a trigger. `user`: the session prepares them and waits for an explicit
  go.
- **Always the person's call:** a deploy or a QA step that messages a
  customer, moves money or deletes data.

One row per repo and stage, lowest stage first. A repo that deploys nowhere
has one row that says so, and its last stage is the merged PR.

| Repo | Stage | How code reaches it | Where it runs | How to QA it | Never drive |
| --- | --- | --- | --- | --- | --- |
| `<repo>` | `<development \| production \| none>` | <on merge to `<branch>`, workflow file; or the dispatch command> | <URL> | <the verify skill, the test identities, what proves the revision> | <flows and identities QA must not touch> |

## Standing orders

The operator's orders and gates for this workspace, read before acting. Keep
them short; pstack's playbooks decide the rest.

- <order, or "none">

## Model rules

The lines `pstack-rails:shape` reads from `.claude/rules/pstack-models.md`,
besides pstack's own roles.

| Line | What runs on it | When it is missing |
| --- | --- | --- |
| `shape reviewer` | The one reviewer of a checkpoint | `sonnet high` |
| `shape filing` | The helper that files the approved tickets | `sonnet high` |

## Knowledge base

- **Path:** `<folder, e.g. brain/>`, or `none`.
