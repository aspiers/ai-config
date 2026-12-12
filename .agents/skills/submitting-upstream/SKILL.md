---
name: submitting-upstream
description: >-
  Prepare and publish upstream issues, feature requests, discussions, pull or
  merge requests, and patch submissions in the channel the canonical project
  expects. Use when reporting a problem upstream, drafting a comment on an
  upstream issue, pull request or discussion, requesting a feature,
  contributing a change, or asking to submit upstream.
---

# Submitting Upstream

Prepare the kind of upstream submission the user requested. Do not assume
that "submit upstream" means a code change: an issue, feature request, or
discussion needs no branch or commits.

## Cover the user's own copy too

Most contributions scratch a personal itch, and upstream may reject this
one or take months to release it. Before drafting a code contribution,
check that the fix is also going into the copy the user runs, as
`git-branch-management` describes under "Getting a fix into the copy the
user runs". If it isn't, say so and recommend doing both, even when the
user asked only for the submission, unless they have said that they don't
need it themselves.

## Choose the submission type

Infer the intended artefact from the request and current context:

- A problem report, feature request, or proposed behaviour normally becomes an
  issue.
- An idea the project explicitly routes to a forum becomes a discussion or
  proposal.
- An implemented local change normally becomes a pull request, merge request,
  or patch series.
- Documentation, security, and support requests may have dedicated channels.

If more than one type is plausible and the choice affects the work, ask one
focused question before preparing anything.

## Find the canonical destination

Identify the canonical project and its actual submission channel rather than
a fork, package mirror, or downstream tracker. Check repository metadata,
project documentation, release activity, and tracker activity when ownership
is not obvious.

Use the `checking-upstream` skill before drafting. Read plausible matches,
including closed reports and the open change queue. Existing work, a prior
resolution, or an explicit rejection may make a new submission unnecessary or
change it into a comment on an existing thread.

## Read the relevant rules

Look for the guidance that applies to the selected submission type. Do not
make code-contribution ceremony a prerequisite for filing an issue.

For any submission, check as applicable:

- issue, discussion, pull-request, or merge-request templates;
- `CONTRIBUTING*`, support and security policies, and project website
  guidance;
- required tracker fields, categories, labels, reproduction details, or prior
  discussion;
- codes of conduct and rules against disclosing sensitive data;
- the project's stance on AI-generated contributions, which
  `checking-upstream` reports. See "AI-generated content" below.

For code contributions, also inspect:

- target-branch and fork policy;
- DCO, CLA, sign-off, and copyright requirements;
- commit-message and history conventions;
- formatting, lint, test, build, changelog, and generated-file requirements;
- CI workflows and a few recent merged changes when written guidance is
  silent.

Treat documented rules as authoritative. If observed practice conflicts with
them, report the conflict instead of silently choosing one.

### AI-generated content

Settle this before drafting anything, since it can decide whether there is
a submission at all.

- **The project asks for AI use to be disclosed or labelled.** Use the
  form it requires. If it names none, add the AI signature described in
  "AI signature" below.
- **The project objects to AI labels or AI-labelled content.** The user
  approves the exact text before anything is posted, and it carries no AI
  signature or other AI label.
- **The project rejects AI contributions outright.** Removing the label
  would hide from the maintainer the very thing they asked not to
  receive, so do not draft around the ban. Tell the user what the policy
  says, quoting it with its URL, and ask how to proceed: the user writes
  the submission or code themselves from your notes, asks the maintainer
  first, or does not submit.
- **The scope is unclear**, such as a ban stated in one feature's thread.
  Quote it and let the user judge whether it applies.
- **No policy is stated.** Leave off the AI signature, and don't mention
  AI authorship in the draft, unless the user maintains or co-maintains
  the project: then sign. On GitHub, `gh api repos/<owner>/<repo> --jq
  .permissions` shows `maintain` or `admin` for a maintainer.
- **No policy is stated, and the project is about AI.** Its main purpose
  is building, running or extending AI models or agents: an agent harness
  or an extension, plugin or skill for one, an AI coding tool, an LLM SDK,
  an MCP server. Presume it welcomes AI-generated contributions: draft,
  post and answer follow-up replies without extra caution. A project that
  merely has an AI feature among others doesn't count. A written policy or
  a maintainer's statement you come across still wins over the
  presumption.

Take each project's stance from its own documents and maintainers. Never
carry another project's AI rules over to it.

## Prepare the submission

### Issues, feature requests, and discussions

No branch or commit is needed.

Follow the project's template and preserve its headings. When there is no
template, draft a concise title and a body containing the useful subset of:

- the problem or requested capability;
- current and expected behaviour;
- reproduction steps and environment for a bug;
- motivation and concrete use cases for a feature;
- relevant logs, screenshots, or minimal examples;
- related issues and the upstream search already performed;
- known workarounds or implementation facts, clearly separated from the
  requested outcome.

State evidence precisely and remove secrets, personal data, private URLs, and
unrelated local details. Do not invent labels, severity, maintainer decisions,
or implementation requirements that the project has not established.

### AI signature

Sign a post only where "AI-generated content" above calls for it, and
then with `_Written by AI, intent from @<their handle>._` (`gh api user
-q .login` prints a GitHub handle). Never name the model or its vendor,
and never write "Drafted", even where older posts do. Don't ask the user
for their handle unless a signature needs it.

### Do not hard-wrap prose

Leave each paragraph of issue, discussion, pull-request, and comment text as
one long line. These bodies are rendered, not read as source: the wrapping
adds nothing, and it turns any later edit into a reflowed diff that obscures
the real change.

This holds even when the text was drafted in a local file wrapped to a column
limit — an `.editorconfig` `max_line_length` governs the file, not the
submission. Unwrap the prose when transferring it.

Keep the line structure that carries meaning: code blocks, tables, headings,
list items, and deliberate line breaks such as one URL or entry per line.
Wrap prose only where the destination genuinely calls for it, such as a
project whose contribution guide requires it, a plain-text patch submitted by
email, or a commit message.

### Code changes

Only use this path when code is actually being contributed.

1. Fetch the canonical upstream and branch from its required, freshly fetched
   target branch.
2. Port only the relevant change; exclude personal configuration, debug
   output, secrets, and unrelated formatting churn.
3. Shape commits to the project's documented or observed conventions. Never
   add another person's sign-off or claim a CLA on their behalf.
4. Add required tests, documentation, changelog entries, and generated files.
5. Run the project's verification commands as `test-running` describes,
   keeping them away from the user's live services, and distinguish
   introduced failures from pre-existing or environmental ones.
6. Draft the pull request, merge request, or patch text using the project's
   template and requested linkage syntax.

If a required rule is unmet, state it plainly and fix it before presenting
the submission as ready. Legal attestations such as DCO sign-off and CLA
acceptance cannot be waived or fabricated.

## Approval boundary

Creating an issue or discussion, commenting publicly, opening a change
request, or sending patches is outward-facing. Prepare the exact title and
body, or patch, first, then stop for explicit approval before the first
publication action.

Pushing a source branch to the user's own fork is not a submission and needs
no approval, unless the branch holds sensitive, confidential, or personal
content, which should not be in a public fork anyway. Approval is for what
reaches the upstream project.

Present:

- the canonical destination and chosen submission type;
- relevant guidance and whether each requirement is satisfied;
- existing upstream work and how this submission relates to it;
- the project's AI-contribution policy, quoted with its URL, or that none
  was found and where you looked, or that the project is about AI so the
  presumption above applies, and whether the draft complies. Mention the
  AI signature only when the draft carries one or a policy forbids it. Do this
  for every draft, comments included, so the user can judge compliance
  before approving;
- the exact draft, in an Orca tab when running inside Orca (see the global
  rules);
- for code, the base, commits, diff scope, and verification results;
- the command or action that will publish it.

Once the user approves that prepared artefact, perform only the approved
publication action and return its URL or delivery result. Do not turn approval
to file an issue into permission to open a change request, or approval of one
change request into permission for another.

## Who publishes it

Publishing through an API or CLI is not always the right channel. When the
tracker applies metadata the API bypasses, such as a GitHub issue form's
`type:` and `labels:`, the approval question must offer "you paste it into
the web form", recommended unless the API can set that metadata too. On
GitHub it can only for a user with triage access, so check
`gh api repos/<owner>/<repo> --jq .permissions.triage` first. Without it,
`gh issue create --label` succeeds but GitHub drops the labels silently, and
the filer can never add them afterwards. Offer the web form too when the
submission should plainly be the user's own.

For that flow, and for the field-splitting and clipboard sequence it needs,
read [`reference/manual-web-form-submission.md`](reference/manual-web-form-submission.md).

After a code submission, use the `pr-comment-resolving` skill for review
feedback and `watching-ci-runs` when CI results determine the next step.
