---
name: file-placement
description: Chooses where a new file, script or directory goes and what to call it, keeping code out of config directories such as ~/.config. Use before creating any file whose location or name the task leaves open, especially in a dotfiles or GNU Stow repository mirrored into $HOME, and when designing a drop-in `.d` directory, plugin directory or helper script for a tool.
---

# File placement

Put each new file where its kind already lives in the repository, named
like its neighbours. Look at the repository's layout and its `AGENTS.md`
before inventing a location.

## Code stays out of config directories

Config directories hold data that a program reads, not programs. This
covers `~/.config/` and, in a repository stowed into `$HOME`, its
`.config/` tree.

| Kind                          | Location                           |
| ----------------------------- | ---------------------------------- |
| Command run by name           | `bin/` (`~/bin` or `~/.local/bin`) |
| Support code for one tool     | `~/.local/lib/<tool>/`             |
| Configuration and static data | `~/.config/<tool>/`                |
| Generated or cached output    | `~/.cache/<tool>/`                 |
| Persistent state, logs        | `~/.local/state/<tool>/`           |

Use the repository's equivalent of each, for example its own `lib/`.
The exception is a script a tool insists on finding in its own config
directory, such as autorandr's hooks in `~/.config/autorandr/`.

When you design a drop-in directory for a tool of your own, such as
`~/.config/<tool>.d/`, let it take data files only. If some entries must
be computed, keep the code that computes them under `~/.local/lib/<tool>/`
or `bin/`, and have the tool run it from there.

Say where new files went in your report, so the user can object before
the layout spreads.
