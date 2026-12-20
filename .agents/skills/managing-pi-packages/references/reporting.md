# Reporting and package notes

## Routine results

Use the shared security verdicts and decision record. Save a short Markdown
record for an audit, with one entry per candidate. Include the action and
Pi activation state separately from security. Keep the full npm version
and integrity or Git source, ref and full commit for both baseline and
candidate. Omit private URLs and other sensitive details.

For example, alongside the evidence: "Appears safe to upgrade. The optional
exporter needs a newer Pi but is inactive and does not affect loading.
Upgrade on approval. Verify `pi list` and restore the old pin on error."

Keep pending and applied results together. If nothing qualifies, say why
in the reply. No empty report is needed. Use the detailed format and HTML
export below for material findings, blockers or a requested full report.

## Detailed report

Begin with a count by security verdict and one row per candidate:

```markdown
| Package | Change | Security | Status | Action | Key reason |
|---|---|---|---|---|---|
| [name](#package-SLUG) | change | verdict | status | action | reason |
```

Put unresolved blockers first, then other pending work, then completed
changes. Leave routine results in the table without a separate section.

The `Status` cell must combine change state with current activation state.
Whenever all relevant resources are filtered or disabled, append `· Disabled`
(for example, `Not applied · Disabled` or `✓ Applied · Disabled`). Use
`Partially disabled` when only some declared resources are filtered.
`Inactive` means loaded but not selected. `Disabled` means Pi will not
load the resource. Check both Pi filters and extension-manager settings.

Link a row to its section when it has one. Derive
`<slug>` by lowercasing the package identity, replacing each run of
non-alphanumeric characters with `-`, and trimming surrounding hyphens. Put an
explicit inline anchor at the start of the corresponding heading so Markdown
renderer slug rules cannot break the link. Make the package name in the
heading link to the package's official page. Prefer a verified
`https://pi.dev/packages/<package-identity>` page. If Pi's directory has no
page, as can happen for a Git bundle or unlisted package, use the target
manifest's `homepage`, then the canonical Git repository, and use the npm
package page only as a final fallback:

```markdown
## <span id="package-SLUG"></span>[`PACKAGE`](OFFICIAL-PAGE) …
```

Use these HTML badge templates in the Markdown table and detailed headings,
selecting the context-appropriate verb first. They survive HTML export while
remaining readable as text in Markdown-aware viewers:

- `Appears safe to upgrade/install`: `<span
  style="color:#22c55e;font-weight:700">● Appears safe to
  upgrade/install</span>`
- `Upgrade/Install with caution`: `<span
  style="color:#f59e0b;font-weight:700">● Upgrade/Install with
  caution</span>`
- `Do not upgrade/install`: `<span style="color:#ef4444;font-weight:700">● Do
  not upgrade/install</span>`
- `Inconclusive`: `<span style="color:#a78bfa;font-weight:700">●
  Inconclusive</span>`

In each badge, replace the slash form with the single context-appropriate
verb; never print a literal `upgrade/install` label.

Expand a row when the decision needs explanation. Describe the trigger and
impact, with evidence for a finding or the missing evidence for a gap.
Keep compatibility and recovery steps separate from security. For example:

- Security: Upgrade with caution. Optional remote review now sends command
  arguments to a provider. The local-only setting prevents transmission.
- Action: Upgrade after confirming local-only mode survives migration.
  Keep remote review off unless the user approves the disclosure.
- Compatibility: Back up the current configuration before migration.
  Restore it and the old pin if local review stops working.

If evidence is missing, identify the next static check. Do not recommend
trying an inconclusive package to see what happens.

## Update the package-notes inventory

After auditing a named package or changing package state, update its entry
in the existing authorised inventory. Add a heading only if missing. Keep
reviewed and installed versions distinct. Record date, exact version and
source, security verdict if audited, action, activation state, material
risks, applied configuration and report paths. Do not copy credentials,
private registry URLs or other sensitive evidence into notes.

For a user-waived audit, create no audit verdict/report. Instead record
`NOT AUDITED: explicit user override`, what was installed or changed, the
limited post-install checks, material warnings observed during installation,
and rollback. Do not imply that identity/version checks reviewed the payload.

Resolve the notes path in this order:

1. `$PI_PACKAGE_NOTES` when set.
2. `$PI_EXTENSION_AUDIT_NOTES` as a backward-compatible fallback.
3. The author-specific fallback below.

Update a candidate path **if and only if it is an existing regular file**.
Never create a notes file or its parent directories as a package-management
side effect. If no candidate exists, skip the notes update and state that.

> **⚠️ AUTHOR-SPECIFIC:** In the author's environment, the fallback inventory
> is `~/org/notes/PiAgent.org`. If that file exists, update it automatically in
> both relevant places:
>
> 1. Under `* package audits`, update or add the package heading with the
>    historical decision/evidence described above. Preserve older decisions
>    when they remain useful history.
> 2. In the relevant operational category (for example, workflows,
>    orchestration, or tools), add or update the exact pinned `pi install`
>    command and a concise purpose/status comment. On removal, make this
>    operational inventory reflect that the package is no longer installed
>    without deleting its historical audit entry.
>
> Never create this file if it is absent. Other users must configure their own
> existing notes path or skip this step; the author's path and Org structure
> are not general Pi conventions.

## Save the record

Use a fresh UTC timestamp and check for collisions before writing:

```bash
report_dir="${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}/audit-reports"
stamp=$(date -u +%Y-%m-%d-%H%M%SZ)
mkdir -p "$report_dir"
markdown_report="$report_dir/pi-package-audit-$stamp.md"
html_report="$report_dir/pi-package-audit-$stamp.html"
```

Write the record to `$markdown_report`. For a routine audit, return its
path and stop here.

### Detailed reports only

1. Call `preview_export` with `source: "file"`, `format: "html"`,
   `path: "$markdown_report"`, `outputPath: "$html_report"`, and
   `open: false`. The HTML must come from the saved Markdown so both artifacts
   contain the same report.
2. Require a concise, plain-text Markdown H1 suitable for a browser tab title.
   Replace `preview_export`'s generic `<title>` with that H1, and remove the
   generated `<base href="..." />` element. The base directory URL makes
   fragment-only links resolve against the directory rather than the report
   when opened through `file://`:

   ```bash
   python3 - "$markdown_report" "$html_report" <<'PY'
   from html import escape
   from pathlib import Path
   import re
   import sys

   markdown_path = Path(sys.argv[1])
   html_path = Path(sys.argv[2])
   markdown = markdown_path.read_text()
   text = html_path.read_text()

   heading = re.search(r'^#\s+(.+?)\s*$', markdown, flags=re.M)
   if heading is None:
       raise SystemExit('Markdown report has no H1 for the page title')
   page_title = heading.group(1)

   text, title_count = re.subn(
       r'<title>.*?</title>',
       f'<title>{escape(page_title)}</title>',
       text,
       count=1,
       flags=re.S,
   )
   if title_count != 1:
       raise SystemExit(f'expected one title element, replaced {title_count}')

   text, base_count = re.subn(
       r'^<base href="[^"]*" />\n?',
       '',
       text,
       count=1,
       flags=re.M,
   )
   if base_count != 1:
       raise SystemExit(f'expected one base element, removed {base_count}')
   html_path.write_text(text)
   PY
   ```

3. Verify that both files are non-empty, the HTML `<title>` exactly matches
   the Markdown H1, the generic `Markdown Preview` title is absent, the HTML
   has no `<base>` element, and it contains the summary table, verdict colour
   values, and one matching `href`/`id` pair per detailed section.
4. Open the verified HTML report with `open(1)` only once:

   ```bash
   open "$html_report"
   ```

   Track whether this exact report was already opened during the current
   workflow. When updating and regenerating a previously opened report, do
   not call `open` again: that creates duplicate tabs for the same file. Leave
   the existing tab in place so it can be refreshed. A new timestamped report,
   or a report not yet opened, should still be opened after verification.
5. End the response with both absolute artifact paths and state whether the
   HTML was opened now or the existing report tab was left in place.

Pi's renderer supplies theme colours when displaying Markdown, but those
colours are not stored in the `.md` file. The inline verdict colours and HTML
artifact are therefore required for a durable coloured report. If
`preview_export` or `open(1)` is unavailable, retain the Markdown report and
state precisely which persistence step is blocked; do not silently substitute
another opener.
