---
name: managing-pi-packages
description: >-
  Manages Pi packages across their lifecycle: discovers, audits, installs,
  upgrades, removes, enables, disables, filters, and configures extensions,
  skills, prompts, and themes from npm, Git, or local sources. Use before any
  Pi package install or upgrade, when reviewing available updates, changing
  package activation or configuration, or maintaining the package inventory.
compatibility: >-
  Requires Pi plus npm and/or Git for package sources. Persistent coloured
  audit reports require preview_export and open(1).
---

# Managing Pi Packages

Screen Pi packages for malware and supply-chain attacks before installation
or upgrade. Keep the security verdict separate from Pi compatibility and
whether to apply the change.

Pi calls these **packages** because one source can provide extensions, skills,
prompt templates, and themes. All can influence agent behavior; extensions
run with full user privileges.

## Required references

- For every audit, install or upgrade, load
  [the shared audit skill](../auditing-third-party-plugins/SKILL.md) and
  its procedure and verdicts, then [Pi checks](./references/auditing.md).
  Only the narrow fork exception and explicit waiver below skip an audit.
- Read [reporting and package notes](./references/reporting.md) before
  finalising an audit or package state change, including a waived change.

## Authority and intent

- If the user asks only for an audit, do not install, upgrade, remove, enable,
  disable, or reconfigure anything.
- For a requested change, check the security verdict, action and applicable
  prerequisites separately. Obtain any required consent for material new
  access before proceeding.
- If the user explicitly says that an audit is unnecessary, should be skipped,
  or that the named package should be installed/updated without one, treat that
  as a one-operation audit waiver. Do not infer a waiver from urgency or a
  generic request to install. Scope it to the named package, source, and
  operation; it creates no precedent for later changes.
- Under an explicit waiver, do not perform a full payload/dependency audit or
  issue an audit verdict/report. Still inventory the current state, identify
  and pin the target, use Pi's package manager, verify loading and unrelated
  state, document rollback, and record `NOT AUDITED: explicit user override`
  in package notes. State what ran without review.
- `Do not install`, `Do not upgrade` and `Inconclusive` block application.
  Keep the current pin. Resume review when the finding is addressed or
  missing evidence becomes available. Never relabel a finding as a waiver.
- Preserve unrelated settings and package state. Never broaden package filters
  or activate additional resources merely because they share a package.

## Maintainer-authored fork exception

> **⚠️ AUTHOR-SPECIFIC:** Do not perform a full package audit or generate an
> audit verdict/report when the configured source is one of the author's own
> verified forks. No separate opt-out statement is required: the fork source
> itself invokes this exception. Absent an explicit user waiver, full audits
> remain required for canonical upstream repositories and other third-party
> sources.

For an author-owned fork change, still:

- verify the configured fork URL, branch/ref, and resolved commit;
- screen the delta for imported third-party work, generated code, binaries,
  dependencies and lifecycle hooks. Audit third-party changes before use,
  including upstream merges, even under the same fork URL;
- validate installation, resource scope, tests, and rollback after the source
  change; and
- recheck the resolved commit before applying and record it afterwards.
  Stop if the branch moved. Never let a bulk update skip these checks.

This exception applies only to verified author-owned fork sources; it does not
make arbitrary code safe merely because it is hosted in a fork.

> **⚠️ AUTHOR-SPECIFIC — BRANCH PIN POLICY:** When the author configures one
> of their own extension forks as a Pi package, pin the source to a named branch,
> not to a commit SHA. If one source branch contains every required fork change,
> pin that branch directly. If required changes live on multiple branches, load
> and follow the `git-branch-mixer` skill: configure a mix whose base is the
> canonical upstream branch, mix the required source branches down to
> `working`, test the mixed result, push `working` to the author's fork, and pin
> the Pi package to `working`. The author explicitly permits publishing that
> mixdown branch for this package-integration purpose; do not use `working` as
> an upstream pull-request branch—submit each independent source branch
> separately. A branch pin intentionally lets `pi update --extensions`
> reconcile later fixes without editing settings after every commit. Still
> record the mix inputs and exact installed commit during each audit or update
> so provenance and rollback remain reproducible. This mutable-branch policy is
> specific to the author's reviewed forks; do not generalize it to third-party
> package sources.

## Development forks

Pi-managed Git checkouts are runtime installation state, not development
working trees. Do not create feature branches, change remotes, or develop code
inside `~/.pi/agent/git/`; keep a separately managed development checkout.
Changing the package source used by Pi is a distinct, audited source change and
must not happen merely because development work was requested.

> **⚠️ AUTHOR-SPECIFIC:** On the author's machines, place a third-party
> development checkout at `~/.GIT/3rd-party/<repository-name>` and register it
> in `~/.config/mr/groups.d/26-AI` using the `mr-config-entries` skill. Other
> users must substitute their own source-tree and repository-manager
> conventions.

Keep the Pi-managed checkout unchanged until a separately requested and audited
installation or source-switch test is ready.

## Lifecycle workflow

### 1. Inventory effective state

1. Run `pi list` and inspect the applicable global and trusted project
   `settings.json` files.
2. Establish package identity, source, scope, pin/ref, managed path, installed
   version or commit, resource filters, and extension-manager disabled state.
3. Read the installed `package.json` and Pi manifest as local ground truth.
4. Distinguish `Active`, `Inactive`, `Disabled`, and `Partially disabled`.

Project scope wins over global scope unless project configuration explicitly
acts as a delta. Avoid reporting the same package twice.

### 2. Classify the operation

- **Discover/list:** read-only inventory; no payload audit unless the user asks
  for recommendations or safety assessment.
- **Install, upgrade, downgrade or source change:** apply the shared screen
  to the candidate or the delta from a verified audit baseline.
- **Remove:** inspect package-owned and user-owned state first; identify what
  settings, data, hooks, or generated files survive removal.
- **Enable/disable/filter/configure:** check the affected setting and
  change only the requested resource or key. Before activation verify audit
  coverage of the exact resource and any newly exposed access.

### 3. Apply an approved change

Use Pi's package manager rather than direct npm or Git mutation:

```bash
pi install npm:<package>@<version>
pi install git:<host>/<owner>/<repo>@<full-commit>
pi remove npm:<package>
```

- Pin third-party installs and upgrades to the exact npm version or full
  Git commit. Recheck integrity and dependency resolutions before applying;
  stop on drift. Do not use a floating update or bulk `pi update` to move
  a pin. A waiver skips review, not pinning.
- For global changes, Pi writes `~/.pi/agent/settings.json`; use `-l` only when
  project-local configuration was requested.
- For filters or configuration not exposed non-interactively by Pi, read the
  effective settings and use a precise edit. Keep valid JSON and preserve
  unrelated package entries.
- Separate setup, migration or binary commands need review and user
  approval. An install waiver covers only the approved operation and its
  implicit hooks.

### 4. Verify after mutation

1. Before loading, compare the installed version or commit, payload and
   resolved dependencies with the audited target. Stop on mismatch. For a
   waived change, confirm only identity, not payload verification.
2. Run `pi list`, capturing both stdout and stderr, and confirm source, scope,
   managed path, and pin/ref. Treat a new extension-load warning on stderr as a
   regression even when `pi list` exits successfully.
3. Confirm expected resources are active or disabled and no unrelated resource
   changed state.
4. Validate modified JSON and package configuration.
5. If authorised, smoke-test only the intended resource. A waived install
   does not authorise separate tests of unaudited code.
6. Check install output for lifecycle scripts, unexpected dependencies,
   advisories attributable to the candidate, migration warnings, and packages
   or links unexpectedly removed by npm.
7. State whether restart or `/reload` is required.

Pi's shared npm reconciliation can prune an extraneous package or symlink that
another extension relies on for peer resolution. Before mutation, record any
known compatibility link and its exact target. After mutation, verify that it
still exists. If Pi pruned a link that existed beforehand, restore only that
same link to its recorded target, rerun `pi list`, and report the side effect;
do not guess a target or install a duplicate package as a substitute.

> **⚠️ AUTHOR-SPECIFIC:** In the author's setup,
> `@mzwing/pi-permission-auto-review` resolves the separately configured local
> `@gotgenes/pi-permission-system` fork through a compatibility symlink at
> `${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}/node_modules/@gotgenes/pi-permission-system`.
> It deliberately lives one level above Pi's `npm/` prefix: Node's parent
> directory lookup still finds it, but npm reconciliation cannot prune it (a
> link inside `npm/node_modules` was pruned repeatedly). Do not recreate the
> link inside `npm/node_modules`. After every Pi npm package mutation, confirm
> the link still exists with its target unchanged and require a clean
> `pi list` stderr. Derive the target from the existing link/configured local
> package; never hard-code another user's checkout path or activate a second
> permission-system copy.

### 5. Remove or roll back safely

Before removal, distinguish disposable managed files from user data and
configuration. Preserve or export user-owned state when needed, then use
`pi remove <source>`. Verify settings, managed paths, loaded resources, and
package notes afterward. Do not delete residual user data silently.

For rollback, restore the previously recorded exact source/version and its
compatible configuration, then repeat post-mutation verification.

### 6. Record the result

Record the security decision, action and verified final state as described
in the reporting reference. Do not treat a waived change or maintainer
attestation as an audit.

## Completion

A management operation is complete only when the requested final state is
verified, applicable audit/report, explicit-waiver, or maintainer-attestation
obligations are satisfied, any existing package notes reflect that state, and
rollback/removal guidance is explicit. Report changed files
and settings clearly; do not claim the current Pi process loaded a newly
installed package when restart or `/reload` is still pending.
