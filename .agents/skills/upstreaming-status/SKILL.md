---
name: upstreaming-status
description: >-
  Reports how local Git branches are progressing toward canonical upstream
  inclusion as a compact terminal table plus a browser-rendered HTML report,
  with branch purpose, stack dependencies, Git Machete topology, ahead/behind
  counts, change-request status, and next action. Use when asked for upstreaming
  status, local branch submission progress,
  which branches have change requests, or what remains before they can land.
---

# Upstreaming status

Produce a read-only snapshot of local source branches and their progress toward
the canonical upstream repository. Do not publish, rebase, prune, or otherwise
change branches while generating the report.

## Gather the evidence

0. Check for a pre-existing report in `tmp/upstreaming-status.json`.  If it
   exists, immediately open the earlier `tmp/upstreaming-status.html` as the
   end of "Build and open the additional HTML report" describes, so that the
   user can refresh their memory on the previous status while the following
   steps prepare an updated report ready to reload.
1. Identify the canonical upstream remote and its default integration branch.
   Inspect remote URLs and remote `HEAD`; do not assume a remote named `origin`
   is canonical. If ownership or the canonical tracker is unclear, use the
   [`checking-upstream`](../checking-upstream/SKILL.md) skill.
2. Enumerate local branches and classify their role. Distinguish source branches
   intended for upstream from runtime, integration, release, and disposable
   mixdown branches. `wt list`, `git branch -vv`, branch configuration, and
   repository guidance each reveal different parts of the branch state.
3. Capture `git machete status` and use its configured parent-child topology to
   identify stacked branches. For each source branch, record every qualifying
   source branch that must land first, ordered from the stack root to the direct
   parent. Do not treat the integration branch as a dependency or infer logical
   dependencies from commit ancestry when Machete explicitly says otherwise.
4. Fetch only when current remote state is required and the active instructions
   permit network access. Otherwise state that counts or tracker status may be
   stale.
5. For every source branch, calculate divergence from the canonical upstream
   branch:

   ```bash
   git rev-list --left-right --count <upstream-ref>...<branch>
   ```

   The first number is upstream-only and the second is branch-only. Render them
   in `wt list` style as `↑<branch-only> ↓<upstream-only>`.
6. Query the canonical tracker for pull requests, merge requests, or equivalent
   submissions from each branch. Include open, draft, closed, and merged states;
   match the head repository owner as well as the branch name so similarly named
   branches from other forks are not confused.
7. Derive two descriptions from the change-request title and body, commit
   subjects, or diff:
   - a short purpose phrase for the terminal table, adding meaning rather than
     merely restating the branch name;
   - a sentence-length description for the HTML report that explains what the
     change does and why it matters.

Raw ahead/behind counts describe ancestry. A squash- or rebase-merged branch can
still appear ahead and behind; the canonical tracker's merged state wins when
classifying upstream progress. Use patch-equivalence checks such as
`git rev-list --cherry-pick` only when they help explain that discrepancy.

## Classify and order progress

Start every progress value with a meaningful status emoji. Use the closest
accurate wording rather than forcing every repository into a fixed lifecycle:

- `⚪` local only
- `🟡` fork published, no upstream submission
- `📝` draft submission
- `🔴` submitted but blocked, conflicting, or failing required checks
- `🟢` submitted and mergeable or otherwise ready for upstream review
- `⛔` closed or rejected without merging
- `✅` merged upstream

Order rows from least progress to furthest progress, with merged branches last.
Within the same stage, put blocked branches before ready branches. Never make an
emoji imply readiness that the tracker, CI, or review state does not support.

## Report in the terminal

Always return the compact table in chat, even when the HTML report opens:

| Branch and purpose | `<upstream-ref>` ↕ | Upstream progress | Next step |
|---|---:|---|---|
| `fix/inline-freeform-answer` · keep choices visible while typing | ↑5 ↓0 | 🟡 Fork published, no PR | Open PR |
| `fix/number-custom-response` · activate custom input using number keys | ↑1 ↓5 | 🔴 PR #41 open, conflicting | Rebase |
| `fix/overlay-list-height` · show more choices when prompt space is unused | ↑1 ↓5 | 🟢 PR #42 open, mergeable | Await review |
| `fix/overlay-toggle-kitty-events` · prevent release events toggling twice | ↑1 ↓5 | ✅ PR #40 merged | Prune branch |

Keep this terminal version terse, with exact branch names, change-request
numbers, counts, and a concrete next step. Format every branch name as monospace
code in both report versions, including dependency lists. Link change-request
numbers when URLs are available.

## Build and open the additional HTML report

Write report data to `tmp/upstreaming-status.json` at the root of the
repository being reported on, creating `tmp/` if needed. Use this shape;
`request` and `waiting_on` are optional and `stage` must be one of the status
names above:

```json
{
  "repository": "owner/project",
  "canonical_url": "https://example.com/owner/project",
  "upstream_ref": "origin/main",
  "as_of": "2026-09-09 18:00 UTC",
  "summary": "Two branches need action; one is ready for review.",
  "stale": false,
  "machete_graph": "main\n|\no-fix/example\n  |\n  o-fix/other",
  "branches": [
    {
      "name": "fix/example",
      "purpose": "keep choices visible while typing",
      "description": "Keeps canned choices visible during custom-answer entry.",
      "dependencies": [],
      "ahead": 5,
      "behind": 0,
      "stage": "published",
      "progress": "Fork published, no PR",
      "next_step": "Open PR",
      "waiting_on": "me"
    },
    {
      "name": "fix/other",
      "purpose": "expand lists into unused space",
      "description": "Uses spare overlay height to reduce scrolling.",
      "dependencies": ["fix/example"],
      "ahead": 1,
      "behind": 5,
      "stage": "ready",
      "progress": "open, mergeable",
      "request": {
        "label": "PR #42",
        "url": "https://example.com/owner/project/pull/42"
      },
      "next_step": "Await review",
      "waiting_on": "upstream"
    }
  ],
  "runtime_notes": [
    "`working` is the published runtime mixdown, not an upstream submission branch."
  ]
}
```

Keep branch names, change-request numbers, counts, and tracker URLs exact. Keep
`purpose` and `next_step` concrete and short for the terminal table. Make each
`description` a useful sentence for the roomier HTML report, not a padded copy
of the purpose phrase. Set `dependencies` to the ordered source-branch chain for
stacked branches and to `[]` for stack roots. Store the ANSI-stripped Machete
status output in `machete_graph`; if Machete is unavailable, put the exact reason
there rather than inventing a graph. Set `stale` to `true` when remote state was
not refreshed.

Set `waiting_on` to `me` when the next step is the user's, such as rebasing,
addressing review, or opening a change request, and to `upstream` when the
branch waits on maintainers, reviewers, or upstream CI. Give it on every
branch or none: the report's "Whose move" filter appears only when some branch
has it, and a branch without it matches neither choice.

Render the JSON with the bundled `scripts/render-report.py` into
`tmp/upstreaming-status.html`, next to the JSON, so that every run overwrites
the same file and the browser can be refreshed rather than opening a new tab:

```bash
python3 <skill-dir>/scripts/render-report.py \
    --input tmp/upstreaming-status.json --output tmp/upstreaming-status.html
```

The renderer escapes dynamic content, orders rows by progress, shows stack
dependencies per branch, links change requests, and renders the Git Machete
graph in a separate preformatted section. Controls above the table sort by
progress in either direction, stack order, branch size, name or staleness,
and filter by stage, text, whose move, and whether any dependency has yet to
merge. The page starts with the most progress first and with merged and
closed rows hidden, and a count shows how many rows the filters hide.
The page keeps the chosen view in the URL hash and in `localStorage`, so a
reload after regeneration keeps it. Never use a temporary directory
outside the repository for these files. Check that `tmp/` is ignored by Git
(`git check-ignore tmp/upstreaming-status.html`); if it is not, warn the user
that the generated files will show as untracked rather than committing them
or moving them elsewhere.

Then open the generated HTML file for the user in the same turn:

- Inside Orca (`ORCA_TERMINAL_HANDLE` is set), open it in Orca's built-in
  browser beside your terminal, as
  [`orca-cli-local`](../orca-cli-local/SKILL.md) "Showing a page, HTML file
  or screenshot to the user" describes, even when that skill was loaded
  before a compaction. Not the user's regular browser: they read your reply
  in Orca.
- Otherwise load and follow
  [`open-in-user-browser`](../open-in-user-browser/SKILL.md), the `/open`
  workflow, with the file as its target.

In chat, return the compact terminal table and say where the richer report
opened, including its path. If opening it fails, report that failure and
still return the terminal table.

Exclude mixdown and runtime-only branches from the progress rows by default.
Put them in `runtime_notes` when their role matters, wrapping every branch name
in backticks so the safe inline-code renderer keeps it monospace. Other Markdown
is not interpreted there. If no source branches qualify, use an empty `branches`
array and explain that in `summary`.

## Related workflows

Use [`checking-upstream`](../checking-upstream/SKILL.md) when exact branch lookup
is insufficient, such as when looking for equivalent work, prior submissions,
or canonical tracker context.

Use [`submitting-upstream`](../submitting-upstream/SKILL.md) if the request moves
from reporting into preparing, updating, or publishing a submission, or when
contribution rules determine whether a branch is genuinely ready. A status
report alone never authorizes outward-facing changes.
