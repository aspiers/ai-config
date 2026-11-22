---
name: agent-browser-local
description: Applies local reliability, viewport, tab-safety, stale-ref, widget, and browser-boundary lessons to every agent-browser automation. Use alongside the upstream agent-browser skill whenever navigating, clicking, filling, testing, extracting, taking screenshots, or debugging any website with agent-browser.
---

# Local agent-browser guidance

Load the upstream `agent-browser` skill for its supported workflow, then apply
these cross-site rules. Application-specific skills may be stricter.

For GitHub, use `gh`, not browser automation, unless the user asks for the
browser.

## Evidence provenance

- Viewport device-pixel behavior was empirically verified at DPR 1.5; the
  standalone helper documents and checks the calculation.
- Stale refs, `snapshot -i -C`, ExtJS containers, `dl` menus, bounded waits, and
  native-command preference were promoted from repeated Xero/Hubdoc automation
  findings rather than inferred from API shape.
- The no-op hit-test, page-only screenshot boundary, and regular-versus-agent
  browser distinction were directly reproduced on 2026-07-16.
- No `bd memories` entries currently exist; this skill promotes the durable
  evidence preserved in issue `ai-6rt` and the source skills.

## Reliable interaction loop

1. Inspect the active tab and take `snapshot -i -C` when hunting controls.
2. Scroll the target into view.
3. Take a fresh snapshot.
4. Click or fill the fresh ref immediately, with no intervening DOM action.
5. Re-snapshot after navigation, rerender, scrolling, or opening a widget.
6. Verify the resulting state; a dispatched click does not prove acceptance.

Ref ids such as `@e42` are ephemeral and may be reassigned after any update.

A snapshot shows a textbox's label, never its value, so a form the browser
has prefilled (such as a saved login) looks empty. Take a screenshot before
filling or replacing what is in a form.

## Native commands first — JS writes need human approval

Use native subcommands (`get`, `find`, `scrollintoview`, `click`, `fill`,
`type`, `select`, `screenshot`) for every interaction. `eval` is for **reading
and diagnosis**, never a shortcut for driving the page.

**A write via `eval` (setting `.value`, dispatching events, calling `.click()`)
requires explicit human approval, for one of exactly two reasons:**

- **(a) Native is genuinely broken** — a bug or missing capability that **a
  human has confirmed**. Your own failed attempt is not confirmation.
- **(b) Native is too slow** and JS is materially faster — again, **approved by
  a human** first.

Absent (a) or (b), a native command that is not working means **you are calling
it wrong**. Read `agent-browser <cmd> --help` before concluding otherwise.

**Evidence (2026-08-13):** `agent-browser type "119.99"` appeared to do
nothing, twice. The signature is `type <selector> <text>` — the amount had been
passed as the *selector*, matching no element, while the CLI still printed
`✓ Done`. Instead of reading `--help`, the agent theorised that the framework
filtered synthetic events, then set every field by `eval` and left a
model-backed field uncommitted, blocking Publish. The correct native sequence
(`click` → `fill ""` → `type` → `click` away to blur) worked first time.

Two traps this exposes:

- **`✓ Done` means dispatched, not effective.** A wrong selector, a wrong
  argument order, and a genuine bug all print the same success line.
- **Application-specific skills may claim "always use JS" for a widget.** Treat
  that as a claim to re-test natively, not a licence. If native works, fix the
  skill.

When JS is approved, verify the result natively afterwards.

## Diagnose no-op clicks

Before theorising about application state, inspect the target rectangle and
hit-test its centre:

```js
const e = document.querySelector("SELECTOR");
const r = e.getBoundingClientRect();
({ r, viewport: [innerWidth, innerHeight], hit: document.elementFromPoint(
  r.left + r.width / 2, r.top + r.height / 2,
)?.outerHTML });
```

If the centre is off-screen or covered, run `scrollintoview`, snapshot again,
then click the new ref immediately.

**Evidence:** on 2026-07-16, two successful-looking Publish clicks were no-ops
because the button centre was below a 937-pixel viewport;
`elementFromPoint` returned `null`.

## Waiting

Avoid `wait --load networkidle` on applications with long polling, SSE,
telemetry, or persistent requests; they may never become idle. Wait for a
concrete selector/text/state when possible, otherwise use a bounded fixed wait.

## Viewport fitting

The default 1280×720 viewport is too short for many dense applications. Use the
separate [`agent-browser-viewport`](../agent-browser-viewport/SKILL.md) skill:

```bash
.agents/skills/agent-browser-viewport/scripts/fit-viewport.py
```

It accounts for Chromium chrome, device-pixel ratio, desktop-panel margin, and
the physical monitor. It takes effect without a reload. Rerun after moving the
window to another monitor.

**Design:** viewport fitting remains standalone because it has a focused
trigger and executable helper; this skill references it instead of duplicating
it.

## Shared-window tab safety

- Run `tab list` before assuming which page is active.
- Switch with `tab t<n>` (the `t` prefix is required; bare integers are
  rejected) rather than blindly opening another copy.
- Re-check `tab list` after focus jumps, new tabs, or external links.
- Tie evidence to the tab and browser instance from which it came.

### Two agents (or an agent and the user) in one browser

The active tab and the `@eN` ref table are **global to the agent-browser
session**, not per caller. Verified 2026-10-06 with two Claude sessions
sharing one Chrome:

- Another agent's `tab` switch between your `tab tX` and your `click @eN`
  sends your click to their page; a stray click landed on a Hubdoc icon this
  way.
- Another agent's `snapshot`, and even your own `tab tX`, invalidate refs:
  `Unknown ref: eN` straight after a fresh snapshot.
- Tabs can vanish (the user closes them) and new ones appear; a tab number
  says nothing about who opened it. Ask before using a tab you did not open.

Mitigations, best first:

1. **Separate pinned sessions** attached to the running Chrome
   (agent-browser 0.34 or later):

   ```bash
   port=$(head -1 <profile-dir>/DevToolsActivePort)
   ab=(agent-browser --session <name> --pin-tab --cdp "$port")
   "${ab[@]}" open <url>
   ```

   Chrome writes its debugging port to `DevToolsActivePort` in the profile
   directory, so this needs no command against the session that launched
   it. Always pass `--cdp`: `--session` alone launches a second Chrome on
   the same profile, which hands off to the running one and opens empty
   windows.

   **Always pass `--pin-tab` too.** It binds the session to a fresh tab of
   its own on first use, which `open` then navigates. Without it, any
   session's `tab new` moves every attached session's active tab to the new
   tab (verified on 0.33.2 and 0.38.2, 2026-10-07). Refs and explicit `tab`
   switches stay per session either way.

   Limits as of 0.38.2 (the first two are open upstream):

   - A pin is not a lock: another session can still `tab <targetId>` onto
     your tab and drive it, unnoticed
     ([`#1790`](https://github.com/vercel-labs/agent-browser/issues/1790)).
     Never switch to a tab another session owns.
   - Start with `open`, not `tab new`: the fresh tab is created on attach,
     so `tab new` leaves it behind as a stray `about:blank`
     ([`#1986`](https://github.com/vercel-labs/agent-browser/issues/1986)).
   - A pin protects only its own session. Creating the pinned tab (the
     first `open`, or `tab new` after `tab_gone`) still moves every
     *unpinned* session, the default one included, onto it (verified
     2026-10-07). Note the other sessions' active tabs (`agent-browser
     session list`, then `--session <s> tab list --json`) before binding,
     and switch each back with `--session <s> tab <tabId>` afterwards.
   - A pinned tab usually sits behind other tabs, and some pages ignore
     clicks while `document.visibilityState` is `hidden`: a bank's login
     button registered the click and did nothing. Bring your own tab to the
     front with `"${ab[@]}" tab <your tabId>`; other sessions stay put.

   When done, run `"${ab[@]}" tab close` and then `"${ab[@]}" close`. The
   latter only disconnects; Chrome keeps running. The pin outlives both:
   the next command fails with `tab_gone` until `tab new <url>` rebinds.
2. Otherwise, put `tab tX` and the action **in one command chain**, and
   target elements by **CSS selector** (`#id`, `a:has(span.x)`,
   `dl:has(a[href*='…']) dt`) rather than `@eN` refs.
3. Message the other agent before a burst of browser actions and when done.

## Browser and profile boundaries

Agent-browser sees the page DOM and page viewport only. It cannot see or
operate native browser chrome: tab strip, address bar, permission prompts,
download shelf, or crash-recovery dialog. A 2026-07-16 verification screenshot
contained only the webpage, not the Chromium frame. Native UI requires an
explicitly approved OS/window-level tool.

**A freshly restarted agent-browser Chrome may be restorable: ask before
navigating.** Chrome offers its native "Restore pages" prompt only after an
abnormal exit (crash or kill, including `kill -9`; never after a clean
shutdown), so the prompt is proof the browser was killed and that session
state was saved. If `tab list` shows a lone `about:blank` where tabs used to
be, do **not** `open` a URL: that can discard the restorable session. Ask the
user whether a Restore prompt is showing and let them click it. A lone
`about:blank` is not proof the tabs are gone, and neither `snapshot` nor
`screenshot` can detect the prompt.

The boundary is crossed in the other direction too: on X11, tab switches and
`tab new` make Chromium ask the window manager for focus (so did `click` on
an older version), and an unconfigured one grants it, so the user's next
keystrokes land in the page.
The general fix is a window-manager rule refusing the agent window's
activation requests; until one is in place, warn the user before such
commands or capture and restore focus. Read
[`references/window-focus.md`](references/window-focus.md) for the cause,
the Fluxbox rule, and how to verify a fix.

Agent-browser Chromium and the user's regular browser are separate processes
with separate profiles, ports, extensions, and sessions. Never use evidence
from one as proof about the other. The user's regular browser may itself
expose a remote-debugging port (e.g. 9222); that is never agent-browser's to
attach to, so don't theorise that agent-browser "failed to find" it.
Likewise, a fresh agent-browser Chrome that appears right after an `open` is
the aftermath of an earlier death, not its cause: diagnose crashes by
catching one as it happens and reading agent-browser's source, not by
reconstructing process history afterwards.

A relative profile such as `--user-data-dir=./.agent-browser-data` resolves
against the browser server's working directory. Changing that directory creates
a different profile and loses continuity despite identical relative path text.

## Generic widget patterns

### `dl` / `dt` / `dd` dropdowns

Some applications put the visible trigger in `<dt>` and a hidden menu in
`<dd>`. Do not hardcode generated ids. Snapshot and click the trigger ref first.
If native refs fail, locate the `<dl>` by visible label, force only its `<dd>`
visible, inspect it, and click the intended link:

```js
const menu = [...document.querySelectorAll("dl")].find((e) =>
  e.innerText.trim().startsWith("Options"),
);
const items = menu?.querySelector("dd");
Object.assign(items.style, {
  display: "block", visibility: "visible", opacity: "1",
});
items.innerHTML;
```

Re-query in the click operation rather than retaining a stale object.

### ExtJS autocomplete lists

ExtJS combo items may be bare static text with no snapshot ref.
`find text ... click` can hit a text node while the handler lives on the
`.x-combo-list-item` container.

1. Snapshot and click the field/cell ref.
2. Snapshot again and `type` the query; do not assume `fill` triggers the widget.
3. Wait briefly for the list.
4. Click the exact container, then snapshot to verify:

```js
[...document.querySelectorAll(".x-combo-list-item")]
  .find((e) => e.innerText.trim() === "EXACT LABEL")
  ?.click();
```
