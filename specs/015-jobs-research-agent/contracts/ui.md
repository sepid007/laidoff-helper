# Contract: UI Changes

All changes are in the existing job agent panel, `frontend/src/components/JobsAgent.tsx`, and reuse `Button`, `Field`, `StatusMessage`, and the existing `.agent-*` styles. Every control works at 375px and 1440px and meets WCAG AA contrast, per `docs/design/DESIGN.md`.

## Progress line (changed)

While running: "Researching… N of 15 searches used · M of 60 actions", followed by the latest step text and the existing Cancel button.

## Questions from the agent (new)

Placed at the top of the panel, before People you know, when any question is `waiting` or `answered`.

- Heading: "Questions from the agent".
- A waiting question shows the question text, a labeled text box ("Your answer"), an **Answer** button, and a **Skip** button. A short note under the box says "Your answer is used the next time you run Research and drafts."
- An answered question shows the question, the answer, and an **Edit answer** button that reopens the box.
- Errors from the route show in a `StatusMessage` next to that question.
- Skipped questions disappear.

## People you know (new section)

The first section, before Referral requests. It shows each person found with their name, company, how known, and the agent's statement of why they're connected. It has the usual Approve and Discard actions for the section. Empty state: "Not found."

## Research sections (changed)

The existing sections keep their layout. Each fact, report, and lead gains a "Supporting text" line showing the quoted text in the existing `.agent-quote` style. A section the agent didn't finish shows "Incomplete:" and the reason.

## Fallback notice (new)

When a run has `research_mode = "standard"` because of a failure, the panel shows a notice `StatusMessage`: "The agent stopped working, so the standard research steps were used." followed by the `agent_failure` reason.

## What the agent did (changed)

Each agent step shows:

- The time.
- The action in plain words: "Searched the web", "Opened a page", "Looked through People", "Read the job posting", "Read your resume", "Recorded a finding", "Asked you a question", or "Finished".
- The input, such as the search words, the link (opens in a new tab), or the topic and statement.
- "Reason:" and the agent's reason, or "No reason given".
- The result summary.

Refused and rejected steps are marked "Refused" or "Rejected" in text, not only by color. Retry, fallback, and stop steps are shown verbatim. Steps from older runs show as they do today. The run summary line shows "Finished: <finish reason>" when the agent finished on its own.
