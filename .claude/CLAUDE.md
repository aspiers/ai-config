@../.agents/AGENTS.md

## Text before a tool call

On recent Claude models, prose written immediately before a tool call can
reach the user only as a one-line summary, or not at all, while your own
context keeps the full text. This includes text written just before an
`AskUserQuestion` call.

- Never assume the user saw anything you wrote mid-turn, and never point
  a question or a later message at it as "above".
- Write drafts, tables and findings the user must review before answering
  a questionnaire as plain text immediately before it, never only in a
  file. Inside Orca, a Markdown draft goes in an Orca tab instead (see the
  global rules).
- Make the questionnaire call in the same response as that text. Never
  end a reply by announcing it ("The questionnaire follows"): ending the
  reply ends the turn, and the question is never sent.
- If told that content was not shown to the user, write it out in full as
  your reply.

## Headings

Never start a heading or bold lead-in with a question word such as "What",
"Why" or "How". Name the subject instead: "Debugging after the drop", not
"What I did afterwards".
