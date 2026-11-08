---
name: bx
description: >-
  Creates a Beads issue for a requested piece of work, completes exactly that
  work, and closes the issue. Use when the user invokes `/bx` or `$bx`, or
  asks for a bead to be created and the described work done in the same go.
  For creating a bead without doing the work, use the `bc` skill instead.
---

# Create a bead and complete exactly the requested work

The user's request text is the sole authority for implementation scope. Do
not broaden it when writing or updating the bead, and do not narrow it
either. When the request states a rule or names a fault ("every card
should...", "elsewhere we use..."), the scope is every place that rule or
fault applies. A screenshot or named example shows one instance; it does
not set the limit. Search the code for every instance before writing the
bead's task, and list them in it.

An audit, investigation, review, plan, recommendation, or proposal is complete
when its requested artifact or findings are delivered. Do NOT implement,
apply, or act on findings, recommendations, or proposed changes unless the
request explicitly asks for that too.

Do NOT explore the codebase, launch subagents, or do any other work before
creating the bead issue.

1. Load the `beads-best-practices` skill and follow it when writing any bead.
   In particular, a bead is done by a person or by an agent, never by both:
   split out anything needing a human decision, approval, credential, or
   observation into its own `human`-labelled bead joined by a dependency.
   This applies to every bead you create here, including incidental ones for
   follow-up work you noticed along the way.
2. Infer the issue type from context, using "Choose the Issue Type" in
   `beads-best-practices`: `bug`, `feature`, `chore`, `spike`, `decision`
   and so on. Fall back to `task`.
3. Check for an existing bead. This is the only step allowed before
   creating one. Run one quick search per key title word, for example:
   `bd search "<word>" --status open,in_progress,blocked,deferred`
   If a result plainly covers the same work, use it instead of creating a
   new bead: tell the user, then `bd update <id> --claim`. If someone else
   already owns it, stop and ask the user rather than working in parallel.
4. Otherwise create the bead and immediately mark it in progress:
   `bd create --title="<title>" --description="<description>" --type=<type>`
   `bd update <id> --status=in_progress`
   Use "Investigating..." if the scope is unclear. Do not add deliverables
   absent from the request.
5. Investigate as needed, then update the bead without broadening or
   narrowing its scope:
   `bd update <id> --title="<better title>" \
     --description="<final description>"`
6. Complete exactly the work requested:
   - If it requests implementation or application, make the requested changes.
   - If it requests only analysis, auditing, investigation, planning, review,
     recommendations, or proposals, produce those outputs without applying
     them.
   - If that distinction remains ambiguous, ask the user before modifying
     project files.
7. When the requested work, not any merely proposed follow-up, is complete,
   run `bd close <id>`.
8. If this interrupted previous work, resume it immediately without asking.
