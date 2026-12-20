# Verdicts and reports

## Security verdict

Give one verdict per candidate, using the install or upgrade wording.
Judge the reviewed code, including optional paths. Disabled or filtered
resources reduce exposure, not the risk in the code.

- **Appears safe to install / upgrade:** the complete security screen found
  no material concern. This is not proof of safety.
- **Install / Upgrade with caution:** a specific, understood security or
  privacy risk can be bounded. Name the safeguard and any consent needed.
  For example, an optional sync feature sends filenames to a known service.
  Keep it off unless the user accepts that disclosure.
- **Do not install / upgrade:** concrete evidence of compromise or
  unacceptable security risk, such as a hook secretly exporting tokens.
  Explain the trigger and likely harm, even if review stopped early.
- **Inconclusive:** material evidence is missing or unexplained, without
  a decisive finding. Say what would resolve it. An opaque new installer
  belongs here even if its checksum matches and scanners are clean.

## Action and compatibility

`Do not` and `Inconclusive` block application. Otherwise recommend applying
now, applying after a named prerequisite, or deferring until a concrete
blocker clears. Require any safeguards before proceeding. An action never
substitutes for user approval.

Keep breakage, migration and behavioural notes separate. A reviewed update
can appear safe yet need deferral because it would corrupt active state.
Flag data loss and breakage even on a clean security verdict. Give the
prerequisite, post-change check and rollback trigger where relevant. An
unused feature needing a newer host warrants neither caution nor deferral
if it cannot affect loading or current use.

## Record the decision

For routine changes a short entry suffices: date, package and source,
reviewed baseline and target, scope and reason, security verdict, action
and approval status. Retain full immutable identities in durable evidence.
For example, alongside those identities: "Reviewed shipped delta and
resolutions. Only the auto-approved command dialog changed. Appears safe
to upgrade. Apply on approval."

Expand only for material findings, limits or precautions. Cite the relevant
files, effective access beyond declared grants, data flows, exposure and
any remaining silent update path. State the consequence and what would
clear a blocker. For an applied change record the pin, verification result
and how to roll back. Only a verified, audited and approved identity may
serve as the next baseline.
