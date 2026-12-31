# Running shape in the cloud

A shape in a cloud session goes on when your computer sleeps. Its plan is
pushed before each checkpoint waits, so it does not depend on the machine.

## Launch it

Ask for the shape as usual, on any computer. When the config says `Shape
runs: cloud`, the session answers with a link and stops. You can also print
the link from the workspace root:

```sh
"${CLAUDE_PLUGIN_ROOT}/scripts/shape-link" '<idea>' <owner/repo>...
```

Open the link, on a phone too. Check the repos and the environment it filled
in, then send it.

For a run on this computer, say so in the request. Do not start it with
`claude --cloud`: that takes one repo.

## Repos to pick

- The workspace's own repo, always. It holds the config, the principles, the
  shape folders and the two logs.
- Every repo the idea touches. A repo that is not picked is not there to
  read.
- Never fewer than two. A session with one repo reads that repo's
  `.claude/settings.json`, where `disableClaudeAiConnectors: true` takes the
  tracker's connector away.

The config's `Shape repos` line holds the repos that every link names.

## What isn't there from the Mac

| On the Mac | In the cloud |
| --- | --- |
| The tracker sign-in | The claude.ai connector, connected in your account |
| Installed plugins | Those synced from your claude.ai account, `pstack` and `pstack-rails` among them |
| Submodule folders | The repos picked at launch, cloned side by side |
| Files never pushed | Not there. Push them, or put what matters in the idea |
| Settings, rules and sign-ins of your home folder | Not there. What shape needs is in the workspace's repo |

Files on the cloud machine are lost when it is reclaimed. `scripts/shape-save`
pushes the shape's.

## The environment

A session with several repos starts in the folder that holds the clones, and
the plugin's hooks look for `.pstack-rails` there. Without it no plugin hook
acts: no orders at session start, no guards, no check that a checkpoint was
stamped. The environment's setup script makes the link:

```sh
ln -sfn /home/user/<workspace repo>/.pstack-rails /home/user/.pstack-rails
```

`/home/user` is where a claude.ai cloud environment puts the clones. The link
may point at nothing until they are made. Put the environment's name in the
config's `Shape environment` line.

## Continue a session

**Cloud:** send a message in the same session, days later too. When its
machine was reclaimed, the conversation is still there, and shape reads its
folder back from its branch. Do not start a second session for the same idea.

**Local:** `claude attach <id>` opens a background session that is still
running (`claude agents` lists them). To use `claude --resume <id>` instead,
run `claude stop <id>` first: resuming a session that is still running starts
a copy.
