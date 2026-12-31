# pstack-rails config

An invented workspace for the tests and the dry run of filing.

## Repos

| Folder | Repo | What it is |
| --- | --- | --- |
| `roster-sync` | `acme/roster-sync` | Copies a school's class roster from its records system |

## Tracker

- **Adapter:** `files` (`trackers/files.md`)
- **Team key:** `FIX`
- **Assignee:** `Sam Example (sam@example.com)`
- **Human QA label:** `ready-for-sam`
- **Ready cue:** `ready-for-dev`

| Logical status | Status in the tracker |
| --- | --- |
| `backlog` | Backlog |
| `ready` | Todo |
| `in-progress` | In Progress |
| `in-review` | In Review |
| `done` | Done |
| `blocked` | Blocked |
| `cancelled` | Cancelled |

## Delivery

- **Merge:** `session`
- **Deploy:** `user`

| Repo | Stage | How code reaches it | Where it runs | How to QA it | Never drive |
| --- | --- | --- | --- | --- | --- |
| `roster-sync` | `production` | `make deploy`, by a person | https://roster-sync.example.com | `make verify`, then read `/status` | A real school's records system |
