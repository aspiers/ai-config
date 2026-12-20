# Audit procedure for Pi packages

Apply `auditing-third-party-plugins` and its references. These checks
identify what Pi will install and load.

## Scope

- If package names or sources were supplied, audit only those.
- A supplied package that is not installed is a fresh-install candidate. Audit
  its complete executable payload and dependencies rather than inventing an
  installed-to-target delta, and use install-specific wording in the report.
- Otherwise, audit every installed Pi package with an available upgrade. Do
  not discover or recommend unrelated fresh installs by default.
- Include user and trusted project packages. Deduplicate the same package
  identity, noting which scope wins.
- Distinguish an update pin in Pi settings from an immutable identity. A
  branch or tag can move. For pinned packages use the requested target;
  do not silently move a pin or invent an upgrade.
- Local-path packages have no remote upgrade target. Report that when named.

## Pi commands frozen during an audit

On top of the shared execution freeze, do not run `pi update`, `pi install`
or `npx`, load candidate resources into Pi, or check out candidate Git code
into the installed worktree.

Keep each candidate's fetched artifacts separate in a temporary evidence
area. Retain exact identities in the audit record.

## 1. Discover candidates

Run `pi list` to obtain configured sources and managed install paths. Use the
installed `package.json` and Git checkout as local ground truth; a package or
extension manager's update badge is only a hint.

For each unpinned npm source:

1. Read `<managed-path>/package.json` to get the package name and installed
   version.
2. Query the configured registry without installing:

   ```bash
   npm view <package-name> version dist.integrity --json
   ```

3. Compare the version and integrity with the recorded install. Investigate
   a changed hash even if the version did not change.

For each unpinned Git source:

1. Record the installed commit, configured `origin`, current branch, and
   tracked upstream. Do not assume the upstream belongs to `origin`.
2. Mirror Pi's target selection. Use the tracked branch only when it is an
   `origin/<branch>` ref; otherwise query `origin`'s remote `HEAD` and flag
   the mismatch. This matters for checkouts whose local branch tracks a fork:

   ```bash
   installed=$(git -C <repo> rev-parse HEAD)
   upstream=$(git -C <repo> rev-parse --abbrev-ref \
     '@{upstream}' 2>/dev/null || true)
   if [[ $upstream == origin/* ]]; then
     ref="refs/heads/${upstream#origin/}"
   else
     ref=HEAD
   fi
   git -C <repo> fetch --quiet --no-tags origin "$ref"
   target=$(git -C <repo> rev-parse FETCH_HEAD)
   ```

3. Check ancestry against the approved baseline. A target Pi labels an
   update can still be a downgrade.
4. For a changed commit record the public source or a non-sensitive label,
   selected ref, target commit and ancestry. Omit private URLs.

If discovery fails for one package, continue and report its evidence gap.

## 2. Inspect the payload Pi would load

Use the installed copy as a baseline only if it matches an audited and
approved identity. Check for local patches and dependency drift. Include
all differences or screen the full target if the baseline is unknown.

### npm packages

For each version fetch the published `dist.tarball` and verify it against
`dist.integrity`. Check the publisher and compare shipped entry points and
bundles with the corresponding source. List and safely unpack the archive
without running scripts. Include material changes to resolved dependencies
and their install scripts in Pi's shared npm tree.

For a verified baseline, `npm diff` can help group the published changes:

```bash
npm diff \
  --diff=<package-name>@<installed-version> \
  --diff=<package-name>@<target-version> \
  --diff-name-only

npm diff \
  --diff=<package-name>@<installed-version> \
  --diff=<package-name>@<target-version> \
  -- package.json <changed-runtime-paths...>
```

Check coverage against the verified tarballs, including files omitted or
summarised as binary by the diff. Pi runs the shipped build, not a source
listing on the release page.

### Git packages

For a fresh install, resolve the requested/default ref to an exact commit and
fetch a source archive or objects into the evidence directory without running
repository code. Inspect the complete package root, Pi resources, root and
workspace manifests, dependencies, lifecycle scripts, submodules, and
downloaded or generated artifacts.

Compare the approved and target commits resolved above, without checking
out the candidate or resolving a moving branch again:

```bash
git -C <repo> diff --no-ext-diff --no-textconv \
  --name-status "$approved" "$target"
git -C <repo> diff --no-ext-diff --no-textconv \
  "$approved" "$target" -- package.json <changed-runtime-paths...>
```

Start with `--name-status`, `--numstat`, package manifests, lockfiles, and
lifecycle scripts, then per-directory or per-file runtime diffs.

For monorepos, first determine which root and workspace manifests Pi
discovers, which resources are active, and which lifecycle script runs at the
managed checkout root. Do not audit every workspace equally when only a
subset can be loaded, but do include root install behavior and shared
dependencies.

## 3. Pi-specific checks

Check `package.json`, the `pi` manifest and conventional resource paths.
Include tools and event handlers, and screen skills, prompts and themes for
instructions that redirect execution or data. For example, a reviewer UI
change differs from sending command text to a new model provider. Check
what Pi reruns: an unchanged Git `prepare` hook can fetch new artifacts.

Separately flag peer or Pi API changes, migrations and defaults that could
break loading, affect active workflows or lose state. Name the affected
configuration and any prerequisite or rollback. Do not test or investigate
unrelated features just to assign a security verdict.
