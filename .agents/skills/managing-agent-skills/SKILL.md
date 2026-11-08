---
name: managing-agent-skills
description: >-
  Installs, updates and removes agent skills that live in another
  repository, at user scope or inside a project, with Vercel's `skills` CLI
  (`npx skills`), skiletto, or by copying. Use before running `skills add`,
  `skills update` or `npx skills`, before adding shared or third-party
  skills to a repository, and whenever a brief or README says to install
  skills or commit a `skills-lock.json`.
---

# Managing agent skills

## Before any install

1. Run `type -a skills skiletto tto`. A copy on `PATH` may carry local
   patches; use it instead of `npx skills@<version>`.
2. For skills from a source you don't maintain, load
   `auditing-third-party-plugins` first. Skills steer the agent and can
   ship scripts.

## Choosing how a repository gets its skills

Ask the user which of these to use before installing into a repository,
even when a brief, a README or an earlier install in the repository names
a command. An earlier install is precedent, not a decision. The choice
decides how updates reach the repository.

- **Committed copies.** `npx skills add` at project scope copies each skill
  into `.agents/skills/` and writes `skills-lock.json`. Clones work with no
  extra step, but the copies freeze at install time. The lock records each
  skill's source and a content hash, with no ref or commit SHA, so it
  cannot say which upstream version a copy came from.
- **Manifest and pinned lock.** skiletto records sources and refs in
  `skiletto.toml` and pins a commit SHA and content hash per skill in
  `skiletto.lock`; commit both. `skiletto update` moves skills to their
  ref's current commit, `skiletto sync` installs what the lock pins, and
  `skiletto import` converts a `skills-lock.json`. Whether to also commit
  the installed `.agents/skills/<name>` directories is a separate question
  for the user. skiletto described itself as early development at v0.4.0.
- **User scope only.** `npx skills add -g` or `skiletto add --global`
  installs for every project on the machine and leaves the repository
  untouched; the repository's `AGENTS.md` can name the install command.

Check each tool's current docs before relying on these details; both are
young and change quickly.

## Evidence

On 2026-10-19 a coordinator agent turned the user's "install at repo
level" into a brief to commit copies plus `skills-lock.json`, matching an
earlier vendored install. The agent it briefed did so in two repositories
without raising the alternatives. The user rejected the result: they
wanted an install that tracks the latest version of the shared skills.
