# Contract: Run Flow and Checks

This is the behavior the code must enforce. The writing service scores fit parts. It does not choose the total, the location result, or whether drafting starts.

## Research-and-fit run

1. If the saved posting has instruction-like lines and the user has not continued, do not start.
2. Research the company with the current agent, or with the standard research steps if the agent cannot be used. Do not draft.
3. Score the used fit parts. Reject a part whose evidence is not in the resume.
4. Run the location, remote, and work-authorization checks in Python.
5. Stop. Leave research and fit parts waiting for approval.

## Draft run

1. Start only after Continue to drafting, and only after the research-and-fit run has ended.
2. Use the cleaned posting, the resume, the Profile, and approved research only.
3. Write the comparison, cover letter, and referral requests with the existing checks.
4. Leave those drafts waiting for approval.

## Follow-up check

Run when the application summary is read and when status changes.

1. If status is not Applied, create nothing.
2. If a follow-up is waiting, create nothing.
3. If two suggestions already exist, create nothing.
4. If none exist, create the first only after 10 days with no status change since the latest status change.
5. If one exists and it is approved or dismissed, create the second only after 10 days from that decision, with status still Applied and unchanged.
6. Never create a suggestion only because Applied was set.
