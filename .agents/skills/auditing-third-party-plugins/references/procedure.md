# Audit procedure

## Execution freeze

Until the static audit passes and the user approves, do not:

- install, link, enable, approve, load or update the plugin through the
  platform, or run its commands, binaries, hooks or panels;
- run package installs, builds, tests, linters or scripts from the
  candidate, or Nix flakes and devcontainers it ships;
- import or evaluate candidate code. Read manifests as data;
- let `direnv`, IDE tasks, Git hooks, language servers or previewers act on
  repository-controlled configuration;
- initialise submodules or fetch Git LFS content before inspecting and
  pinning their declarations.

Fetch metadata, tarballs or Git objects without running candidate code.
Use a new empty directory outside managed install paths, disable hooks and
recursive submodules, and use `git diff --no-ext-diff --no-textconv`.
Do not follow symlinks outside the checkout. Run only trusted static tools
with trusted configuration. Keep credentials, private URLs, settings,
environment values and personal data out of evidence and reports.

## Pin the target and establish the baseline

Verify the source, publisher and requested ref against the expected project.
Record the full commit, or exact registry version and verified integrity,
or immutable content hash. Check for changes since the approved release.
For Git updates, distinguish forward changes, downgrades and forks:

```bash
git rev-list --left-right --count "$approved...$target"
git merge-base --is-ancestor "$approved" "$target"   # forward?
git merge-base --is-ancestor "$target" "$approved"   # downgrade?
```

Investigate unexpected publishers, ownership transfers, lookalike names,
rewritten history, divergent sources or changed integrity for the same
version. Check provenance and release records to explain the discrepancy.
A signature or a familiar maintainer cannot clear unexplained drift.

## Screen the complete payload or delta

Use the archive listing or `git ls-tree -r -t --full-tree "$target"` to
account for hidden files, modes, symlinks, submodules and binaries. Include
local edits and ignored files a build or runtime can reach. Check root and
workspace configuration for shared code and automation that can affect the
package. Include release workflows that produce it and, before enabling CI
in a fork, jobs that can run untrusted code or access secrets.

Read the actual shipped code or every changed executable hunk, including
removals and changes to instructions that steer agents. Check what runs at
install, build, startup, on events, on demand, during updates and on
removal. Include unchanged hooks that run again with new inputs. Compare
bundles, generated files and downloaded artifacts with their stated source.
A source diff alone cannot clear a distribution that loads different code.

Compare manifests, lockfiles and actual resolutions. Screen the payloads of
material dependencies, including transitive, vendored and native code. On
updates cover additions and changes even when the top-level manifest is
unchanged. Check lifecycle hooks such as `postinstall` and `prepare`, build
scripts, macros, generators and binary fetches. A top-level pin does not
freeze a dependency range. Resolve and verify what will actually run.

Use a light pass for ordinary changes. Group related files and skip inert
docs and fixtures once their role is clear. No per-file ledger, feature
walkthrough or line-by-line changelog comparison is needed. Split large
diffs into bounded sections and check coverage against the inventory. A
diffstat, sample, scanner or changelog alone cannot establish coverage.

## Investigate concrete warning signs

A first-pass search can help locate sensitive changes. Adapt it to the
language and platform. It does not replace reading the delta.

```bash
re='curl|wget|fetch\(|socket|http|webhook|telemetry|analytics'
re+='|eval\(|Function\(|exec\(|spawn|child_process|subprocess|sudo|ssh'
re+='|systemctl|launchctl|crontab|TOKEN|SECRET|PASSWORD|base64|import\('
git grep -nEI "($re)" "$target" -- .
```

Trace suspicious changes through callers, dependencies and error paths,
including unchanged code where needed. Establish the trigger, who controls
inputs, what executes, what data reaches whom and which controls still hold.
For example:

- Follow unexpected shell calls, dynamic imports, writable executable paths,
  remote configuration and downloads. Can untrusted input pick a command,
  evade a hard deny or replace reviewed code?
- Explain new persistence, privilege changes, startup hooks, hidden or
  delayed behaviour, obfuscation and unexplained dependency or bundle drift.
- Trace credential, clipboard, environment, session and host-token reads to
  storage, logs, subprocesses and network destinations. Check defaults,
  consent and redaction. Include instructions that solicit secrets or
  bypass safeguards. Never test with real private data.

Check release notes or advisories when they help explain a finding. A
missing changelog alone is not a finding. Report unexplained differences
that matter to provenance, execution or privacy.

## Decide whether the evidence is sufficient

For opaque code such as a binary, WASM module or minified bundle, establish
that it cannot enter the build or runtime, or verify a match to reviewed
source, for example with a trusted reproducible build record. A checksum
alone identifies bytes, not behaviour. Do not run the candidate to fill a
static review gap.

A decisive security finding can justify stopping early. Otherwise any
material gap in provenance, coverage, authority or behaviour, including an
unresolved dependency or opaque executable, means `Inconclusive`. Name what
would resolve it. Neither result permits execution.

## After clearance and user approval

Recheck the identity before applying. Stop on drift. If execution is needed,
use a disposable unprivileged environment where practical, with locked
dependencies, lifecycle scripts disabled where possible, no secrets and
only necessary network access. Start with the narrowest action. Compare
observed processes, files and connections with expectations and verify the
installed payload before activation. A smoke test cannot exclude dormant
behaviour.
