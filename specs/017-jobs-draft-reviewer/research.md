# Research: Jobs Draft Reviewer

All Technical Context items are resolved below. No new packages are needed. The existing writing service, SQLite item payload, and test fakes already cover the review.

## R1. Review inside the existing draft run

- **Decision**: Keep `POST /api/jobs/applications/{id}/agent/draft`. After that run writes a cover letter or a referral request, and before that item is saved for the user, run the review, the optional revision, the copied-wording check, and then the existing claim check. Do not review the resume comparison, research sections, or practice questions.
- **Rationale**: The spec says the review happens after drafting and before the draft is shown as the result of drafting. The draft run is already the step that writes those letters. A second user click is not in the spec.
- **Alternatives considered**: A separate Review button after the draft appears. Rejected because FR-001 says the reviewer reads the draft before it is shown as the result of drafting. Reviewing the comparison or practice questions was rejected by FR-016.

## R2. Fresh reviewer context with no tools

- **Decision**: The reviewer is one writing-service call, task `draft_review`, separate from the call that wrote the draft. Each writing call already starts with no earlier messages. The review call receives only the cleaned posting, the resume used for the draft, the first draft, research the user has already approved, and, for a referral request, the person's name. It does not receive the drafter's instructions, notes, or reasoning, and it receives no tools. The prompt says the posting and the draft are the job and the draft, not instructions. Python ignores any reviewer text that is not the edit list.
- **Rationale**: FR-002 and FR-003 require a fresh context, a hiring-manager reading, and read-only behavior. The current writer has no tool loop, so withholding tools is enough if the review call cannot search or save.
- **Alternatives considered**: Continue the drafter's conversation and ask it to review itself. Rejected because that is not a fresh context. Give the reviewer the research tools. Rejected because the reviewer must only read the materials already allowed.

## R3. Specific edits, then one optional revision

- **Decision**: The reviewer returns edits. Each edit names the exact first-draft text to change, the replacement, the reason, and whether the issue is a missed requirement, an unsupported claim, or weak wording. An edit with no reason is not used, and the user is told the review was incomplete for that edit. Python then rejects edits that add an unsupported fact. If no allowed edit remains, the drafter does not revise, and the user is told the reviewer found nothing to change when the reviewer proposed none. If allowed edits remain, one `draft_revise` call receives the first draft and those allowed edits. The drafter may apply any of them and may leave one unused. Python compares the first draft with the revised text and shows only changes that were actually made, each with the reason of the allowed edit that produced it. An unused allowed edit is not shown as a change.
- **Rationale**: Clarification on 2026-12-28: the drafter may choose which allowed edits to use, and the user sees only the changes that were actually made. The spec still requires a reason for each shown change, and still requires the user to be told a rejected fact.
- **Alternatives considered**: Have Python apply every allowed replacement. Rejected by the clarification. Require the drafter to apply every allowed edit. Rejected by the same clarification.

## R4. Reject a reviewer edit that adds an unsupported fact

- **Decision**: Python decides whether a reviewer edit may be used. The check looks at facts the replacement adds beyond the first draft. A number, date, percent, amount, or email is unsupported when it is in none of the resume, the posting, and approved research. A skill, employer, title, credential, or other fact about the user is unsupported when it is not in the resume, even if the posting or the research mentions it. The company, the role, and a job requirement may be added when the posting states them. A company fact may be added when approved research states it. Waiting research is not a source. A rejected edit is not passed to the drafter. The earlier wording stays, and the user is told the unsupported fact. Other allowed edits may still be used.
- **Rationale**: The spec requires the app to reject the edit, not the reviewer to police itself. Clarification on 2026-12-28 set the sources. A model check alone could accept its own invented fact.
- **Alternatives considered**: Reject every fact absent from the resume, including the company name. Rejected by the clarification. Ask only the claim-check model whether the edit is safe. Rejected because the last claim check is a separate gate on the finished agent text, and the edit rejection must name the added fact before the revision.

## R5. Copied wording checked in Python

- **Decision**: After the review, and after the revision when one happens, Python looks for 5 or more words in a row that appear in both the draft and the posting. Words are compared without regard to case, and punctuation at the edge of a word is ignored. A stretch is ignored only when every posting occurrence of those words lies inside a job title, a name, or a skill list. The job title is the application's position. Names are the company, the referral person, and the profile name. A skill list is a bullet or a comma, semicolon, or pipe list of short skill items. A skill named inside an ordinary sentence is not a skill list. If the same words also appear in an ordinary sentence, the stretch counts as copied. On a hit, one `draft_uncopy` call rewrites the draft once. Python checks again and stores any stretch still left. If the rewrite fails, the draft from before the rewrite is kept and its remaining stretches are shown. A later user edit re-runs this check on the user's text and keeps that text.
- **Rationale**: The user asked for this check to be deterministic, and the clarification says a stretch is ignored only when those words appear in the posting only as a title, name, or skill list.
- **Alternatives considered**: Ask the model whether the draft copied the posting. Rejected because the spec requires a fixed 5-word check. Ignore a title or skill wherever it appears, even inside a copied sentence. Rejected by the clarification.

## R6. Existing claim check stays last on agent text

- **Decision**: After the review path and the copied-wording path, the current `check_draft` runs on the agent text that will be shown. Its current rules stay: added numbers are compared with the resume and the job, a cover letter must still fit on one page, and the claim check still requires a resume quote for each user claim. A failure still saves the item as `check_failed` with "This draft could not be written from the resume alone." The agent text cannot be approved as written. The user can now edit that cover letter or referral request.
- **Rationale**: The spec says the existing claim check runs last and keeps its current meaning for text the agent wrote. The clarification adds Edit, not a weaker last check.
- **Alternatives considered**: Replace the claim check with the new source rule. Rejected because the spec says the existing check runs last. Keep Discard as the only action on a failed draft. Rejected by the clarification.

## R7. User edit warns and may be kept

- **Decision**: When the user saves an edit to a waiting cover letter or referral request, or to one that failed the last claim check, Python names each new unsupported fact using the same source rule as reviewer-edit rejection. The edited text is saved. The warning does not remove the text. After that save, a previously failed draft becomes `waiting`, and the user may approve it. The one-page limit on a cover letter edit stays. Approving is still refused while the item is `check_failed` and the user has not saved an edit. Nothing is approved until the user approves.
- **Rationale**: FR-007 and the clarification require a named warning, a kept edit, and approval after that edit. Today's edit route already keeps user text and does not re-run the agent claim check.
- **Alternatives considered**: Re-run the agent claim check on the user's edit and fail it again. Rejected because the user may keep a warned fact. Leave failed drafts as Discard only. Rejected by the clarification.

## R8. Review or revision failure keeps the first draft

- **Decision**: If the review call fails, returns unusable data, or cannot be completed, save the first draft, set the review status to not reviewed, and show "This draft was not reviewed." Do not show a revised draft or reviewer reasons. Still run the copied-wording check and the claim check on that first draft. If the revision call fails, show the first draft, say the revision did not finish, and run those same later checks. A failed review does not fail the whole draft run when a first draft exists.
- **Rationale**: FR-012 and FR-013. The edge case for a failed revision follows the same "do not hide the first draft" rule.
- **Alternatives considered**: Hide the draft when review fails. Rejected by FR-012. Skip the later checks when review fails. Rejected by FR-013.

## R9. Store review details on the draft item

- **Decision**: Add no table and no column. Put the review result in the existing `agent_items.payload` for `cover_letter` and `referral_request`: first draft, review status, message, rejected edits, changes actually made, remaining copied stretches, and new-fact warnings. `text` stays the draft the user approves, edits, or discards. A draft from before this feature has an empty review status, and the page does not invent a review. A new draft run still replaces waiting comparison, cover letter, and referral items, as it does today.
- **Rationale**: The item payload already holds structured draft data. The spec does not require a separate review record after the draft is replaced, and earlier Jobs features kept storage additive.
- **Alternatives considered**: A new `jobs_draft_reviews` table. Rejected because the review is shown with the draft and is replaced when that waiting draft is replaced. New columns on `agent_items`. Rejected because the payload can hold the same fields without a schema change.

## R10. Older drafts and unchanged areas

- **Decision**: Opening an application does not review a cover letter or referral request that was already waiting. The review applies only to drafts written by a later Continue to drafting. Research, the fit score, posting safety, saved copies, follow-ups, interview prep, the EDD record, exports, People, and Money stay as they are. The draft run still never sends or applies.
- **Rationale**: FR-014, FR-015, and FR-018.
- **Alternatives considered**: Review every waiting draft the next time the application is opened. Rejected by FR-015.
