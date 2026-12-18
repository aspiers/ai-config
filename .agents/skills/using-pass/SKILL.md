---
name: using-pass
description: >-
  Asks permission in a desktop dialog before retrieving a secret from pass,
  the Unix password manager. Use as soon as a task needs a password, API
  token, key or other credential from pass or password-store, even if the
  user never names pass. Load before searching the store, running pass show,
  calling a script that reads pass, retrying or asking to unlock GPG.
---

# Using pass

Use `ai-pass` from this repository's `bin/` for every read, even when GPG
has cached the passphrase. It needs Python 3 with PyGObject and GTK 4,
access to the user's desktop session and a trusted command that takes the
secret on stdin without echoing or logging it. If the agent has a stale
X display, use the user's approved local display launcher, if available.

```text
ai-pass LABEL PURPOSE ENTRY -- COMMAND [ARG ...]
```

- Use a recognizable public label and specific purpose, for example,
  "Registry token" and "Check package versions". Never display the secret,
  entry path, account or private project. If you can't identify one entry
  safely, ask in chat. Don't list or search the store to find it.
- You may open this permission dialog without asking in chat first. This
  exception covers only the dialog. Allow authorizes the described read
  and any GPG prompt it needs, not other desktop actions or production
  changes. Respect stricter instructions and any prior denial.
- The user can remember Allow or Deny for an editable number of minutes
  (default 5, off initially). Only an identical request in the same agent
  session qualifies. Without a unique session ID or a private runtime
  directory the helper asks each time. Never set an ID to reuse a decision.
- After approval and a successful read, the helper passes just the first
  line with a newline to the command. Keep the value out of arguments,
  chat, files, clipboard and traces. Never bypass the helper with a direct
  read or a script that calls `pass` itself. If the interface doesn't fit
  or the dialog is unavailable, stop and ask how to proceed. On Deny or
  cancellation, stop. Don't retry or rephrase the request to get around it.

There is no separate store unlock. GPG can prompt on demand through
pinentry, its passphrase dialog, or use a cached passphrase. Allow time to
answer. Don't request a warm-up read or set `--pinentry-mode error`, which
requests the very error it reports. A timeout doesn't prove a prompt is
unavailable. Report failures without sensitive output and ask before retrying.
