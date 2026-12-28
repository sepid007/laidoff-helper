# Contract: UI Changes

Changes are on the existing application research panel. Reuse `Button`, `Field`, `Panel`, and `StatusMessage`. The panel works at 375px and 1440px and meets WCAG AA contrast. No new page is added.

## Reused company research

When a company topic or People you know was copied from an earlier job, that section shows:

- The existing topic content, sources, and dates
- The copied approval label: Approved, or Waiting for approval
- A line: `Reused from {company}, {position}. Researched {date}.`

The date is the date the earlier research finished.

A reused topic that was not found still shows Not found, plus the reused line.

Interview reports, Recruiter, and the fit score do not show a reused line, because those are researched for this job.

## Approval

An approved reused topic shows Approve and Discard only as the current approved item does. The user is not asked to approve it again before Continue to drafting. Drafts may use it.

A waiting reused topic shows the current Approve and Discard actions. Approving or discarding it changes only this job.

## Run log

What the agent did lists a reused topic as reused, with the source job and finish date. It does not show a search for that topic.

## Unchanged screens

Applications list, Resumes, EDD record, People, Money, Prepare, and Continue to drafting keep their current screens. Research and drafts stays the button that starts the research-and-fit run.

## Layout

At 1440px, company research stays in the current card grid. At 375px, the reused line wraps with the card and stays readable. The line does not rely on color alone.
