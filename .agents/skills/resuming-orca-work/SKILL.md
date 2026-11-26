---
name: resuming-orca-work
description: Finds agent work that was in flight when Orca quit or crashed or the machine rebooted, and restarts it without losing track, using Beads, git worktrees and agent session history, then reconnects coordinators with their delegates. Use after an Orca restart or a reboot, when agent tabs came back as plain shells or resumed on their own, when old terminal handles stop working, or when asked how to pick up where agents left off. Builds on Orca's own orca-cli guide; orca-cli-local covers routine CLI use.
---

# Resuming work in Orca after a restart

Orca's own guide (`orca skills get orca-cli`) covers Orca's side: terminal
handles change after a restart, Sleep keeps sessions resumable while
`terminal close --all` deletes their resume records, and `orca search`
finds past sessions. Read it first. This skill adds what Orca can't know:
which Beads work was mid-flight, which session owned it, and how to rewire
a coordinator and its delegates.

## What survives what

- **Quit, app crash or auto-update.** Orca's daemon keeps the agent
  processes running and Orca reattaches to them on the next launch
  ([session restore][restore]). Nothing needs resuming, but every terminal
  handle changes.
- **Reboot, or the daemon dying.** The agents die; layout and scrollback
  come back. Orca's docs say to re-run each agent by hand, yet after a
  reboot on 2026-11-15 Orca 1.4.259 relaunched Claude tabs as
  `claude --resume <id>` on its own. Read each tab before acting.
- A relaunched agent can lose its launch arguments, such as its permission
  mode ([`stablyai/orca#39143`][orca-39143]).

## 1. Find what was in flight

Start from Beads, not from the tabs:

- `bd list --status=in_progress` with assignees: each is work a session
  owned. Its latest comments say how far it got.
- `git worktree list`, then each worktree's `git status --short` and
  `git log <trunk>..HEAD`: uncommitted edits and unmerged commits.
- `orca-ide terminal list` in plain text, keeping its `tab` lines, to see
  which tabs came back and as what.

## 2. Find the session that owned each bead

- A claim comment naming the session ID settles it. Write one whenever you
  claim a bead, so the next restart is easy.
- Otherwise run `orca search "<bead id>" --json` (check `--index-status`
  first). Each hit has `cwd`, `branch` and a `resumeCommand` that `cd`s
  there first. A hyphenated ID can also match its parts alone, so keep
  only hits on the bead's own branch.
- With an agentsview MCP server, `search_content` finds the bead ID too.
  It hides sessions active in the last 10 minutes, which right after a
  restart may be the ones you want; pass your own `current_session_id`
  instead.
- A coordinator's session mentions every bead it briefed. The owner is the
  session in the bead's worktree that claimed it.

## 3. Resume or start fresh

Check first that Orca hasn't already resumed it: two sessions on one bead
will collide.

Resume when the session holds context the bead lacks: a diagnosis half
done, decisions the user gave in its pane, an unanswered question. Run its
`resumeCommand` in a tab of that bead's own workspace, since Orca ties a
tab to its workspace (`orca-cli-local`, "Every new worktree gets its own
agent"). Orca's own relaunch may have dropped the permission mode (see
above), so check it before trusting the tab with gated work.

Start fresh when the bead's comments already hold the state, or the old
session was near its context limit. Brief a new agent in the existing
worktree, naming the bead and the old session ID so it can read the
transcript. Don't create a second worktree for the same branch.

Either way, comment on the bead with the new session and terminal handle.

## 4. Reconnect coordinators and delegates

- Every handle changed, and briefs name the coordinator by its old one.
  Find each agent again by tab title (`orca-cli-local`, "Name every agent
  you start") and tell both sides the new handles.
- A resumed agent remembers its old handles from its transcript, but
  `$ORCA_TERMINAL_HANDLE` in its new shell is current. Tell it to use that.
- Mail to old handles is gone. `orchestration check` on a pre-restart
  handle prints "No messages." and exits 0, which proves nothing. Look for
  pending questions in bead comments and each agent's last screen.
- Background `orchestration check --wait` loops died with their shells.
  Re-arm each on the new handle.
- For supervised Runs, `orchestration run-use` resumes coordinating one;
  see the `orchestration` skill.

[restore]: https://orca.dev/docs/model/session-restore
[orca-39143]: https://github.com/stablyai/orca/issues/39143
