# Contract: Review Flow and Checks

This is the behavior the code must enforce. The reviewer proposes edits. Python decides which edits may be used, which words were copied, and which new fact a user edit added. The existing claim check decides whether agent text may be shown as ready.

## Per cover letter or referral request

1. The drafter writes the first draft.
2. The reviewer reads that draft in a separate call. It receives the posting, the resume, the first draft, approved research, and a referral name when there is one. It receives no drafter instructions and no tools.
3. Drop an edit that has no reason, and say that edit's review was incomplete.
4. Reject an edit that adds an unsupported fact. Name the fact. Do not pass that edit to the drafter.
5. If at least one allowed edit remains, the drafter revises once and may use only some of those edits.
6. If the reviewer proposed no edits, do not revise. Say the reviewer found nothing to change.
7. Check the resulting draft for 5 or more copied words. Ignore a stretch only when those words appear in the posting only as a job title, a name, or a skill list. If a stretch remains, rewrite once and check again.
8. Run the existing claim check last on the agent text.
9. Save the draft for the user. Do not approve it and do not send it.

## Failure

- Reviewer failure: keep the first draft, say it was not reviewed, then still run steps 7 and 8.
- Revision failure: keep the first draft, say the revision did not finish, then still run steps 7 and 8.
- Rewrite failure: keep the draft from before the rewrite and show the copied stretches still in it, then run step 8.

## User edit

1. Allow edit of a waiting cover letter or referral request, and of one that failed the last claim check.
2. Keep the user's text.
3. Name any new unsupported fact. Do not delete it.
4. Re-check copied stretches and show any that remain.
5. After the edit is saved, the draft waits. The user may approve it.
6. Do not approve agent text that is still failed and unedited.

## Not in this flow

- Resume comparison, research, and practice questions are not reviewed.
- A draft that was already waiting before this feature is not reviewed until the user drafts again.
- Research, fit, safety, saved copies, follow-ups, interview prep, EDD, exports, People, and Money do not change.
