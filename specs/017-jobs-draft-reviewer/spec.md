# Feature Specification: Jobs Draft Reviewer

**Feature Branch**: `017-jobs-draft-reviewer`

**Created**: 2026-12-28

**Status**: Draft

**Input**: User description: "Jobs: reviewer agent for drafts. After drafting, a separate reviewer with a fresh context acts as the hiring manager. It can only read, and it returns specific edits. It checks missed requirements, unsupported claims and weak wording. The drafter revises once. Show before and after, with reasons. Reject reviewer edits that add facts not in my resume. If my own edit adds a new fact, show a warning naming it, but let me keep it. Python checks for 5+ words in a row copied from the posting, ignoring job titles, names and skill lists. Rewrite once, then show any left. Existing Python claim checks run last. Nothing is saved or sent without my approval. If the reviewer fails, show the first draft and say it wasn't reviewed."

## Clarifications

### Session 2026-12-28

- Q: If the last claim check finds that the agent's draft still has a claim the resume does not support, can you edit that draft, or can you only discard it? → A: A draft that fails the last claim check can still be edited. If your saved edit adds a fact that is not in the resume, the app warns you, names the fact, and lets you keep and approve that edit.
- Q: When the reviewer checks for an unsupported claim, which sources may support a fact in the draft? → A: The resume supports facts about you. The posting may support the company, the role, and what the job asks for. Research you already approved may support company facts the draft uses.
- Q: After the reviewer proposes edits, must the drafter's one revision apply every edit that was not rejected? → A: The drafter may choose which allowed edits to use. The user sees only the changes that were actually made.
- Q: When should 5 or more copied words be ignored as a job title, a name, or a skill list? → A: Ignore the stretch only when those words appear in the posting only as a job title, a name, or a skill list. If the same words also appear in an ordinary sentence, the stretch counts as copied.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Review a draft as a hiring manager (Priority: P1)

After the drafting step writes a cover letter or a referral request, a separate reviewer reads that draft. The reviewer starts with a fresh context: it does not receive the drafter's earlier instructions, notes, or reasoning. It acts as the hiring manager for that job. It can only read. It cannot search, browse, send, apply, or change the draft itself. It returns specific edits and the reason for each edit.

The reviewer checks three things: requirements in the posting that the draft missed, unsupported claims, and weak wording. A fact about the user is supported only when it is in the resume. The company, the role, and what the job asks for may be supported by the posting. A company fact the draft uses may be supported by research the user has already approved.

The drafter then revises the draft once. The drafter may use any of the reviewer's edits that were not rejected, and may leave an allowed edit unused. The user sees the draft before the revision and the draft after the revision, with the reason for each change that was actually made. An allowed edit the drafter did not use is not shown as a change.

**Why this priority**: A hiring-manager reading is the point of this feature. Without the review and the one revision, the later checks have nothing new to protect.

**Independent Test**: Draft a cover letter and a referral request for a test application. Confirm a separate review happens after each first draft, that the review names missed requirements, unsupported claims, or weak wording with specific edits, that the drafter revises once, and that the user can see the text before and after with reasons for the changes that were made. Confirm an allowed edit the drafter did not use is not shown as a change.

**Acceptance Scenarios**:

1. **Given** the drafting step has written a cover letter, **When** that draft is ready for review, **Then** a separate reviewer reads it with a fresh context, acts as the hiring manager, and returns specific edits with reasons.
2. **Given** a referral request has been written, **When** that draft is ready for review, **Then** the same review and one revision happen for that request.
3. **Given** the posting asks for a requirement the first draft missed, **When** the reviewer finishes, **Then** the review names that missed requirement and proposes a specific edit.
4. **Given** the first draft makes a claim those sources do not support, **When** the reviewer finishes, **Then** the review names that claim and proposes a specific edit.
5. **Given** the first draft names the company, the role, or a job requirement that the posting states, **When** the reviewer checks claims, **Then** that fact is not treated as unsupported only because it is absent from the resume.
6. **Given** the first draft uses a company fact from research the user has already approved, **When** the reviewer checks claims, **Then** that company fact is not treated as unsupported only because it is absent from the resume.
7. **Given** the first draft states a skill, employer, title, credential, or other fact about the user that is not in the resume, **When** the reviewer checks claims, **Then** the review names that claim even if the posting or the research mentions it.
8. **Given** the first draft uses weak wording, **When** the reviewer finishes, **Then** the review names the weak wording and proposes a specific edit.
9. **Given** the reviewer has returned edits, **When** the drafter revises, **Then** it revises that draft once, and the user sees the text before the revision, the text after the revision, and the reason for each change that was actually made.
10. **Given** the reviewer returned two allowed edits, **When** the drafter uses only one of them, **Then** the revised draft may include only that change, and the unused allowed edit is not shown as a change.
11. **Given** the reviewer returned an allowed edit, **When** the drafter revises, **Then** the drafter may use that edit. The revision is still only one revision.
12. **Given** the reviewer is reading, **When** the review runs, **Then** the reviewer does not search, open pages, send anything, apply, or write the revised draft itself.
13. **Given** the reviewer has no edits to propose, **When** the review finishes, **Then** the user is told the reviewer found nothing to change, and the draft is not revised.

---

### User Story 2 - Keep reviewer edits inside the allowed sources (Priority: P1)

A reviewer edit may be used only when every fact it adds is supported. A fact about the user, including a skill, employer, title, credential, date, number, or other experience, must already be in the resume used for that draft. The company, the role, and what the job asks for may come from the posting. A company fact may come from research the user has already approved. If a reviewer edit would add a fact those sources do not support, that edit is rejected. The draft keeps the wording from before that edit, and the user is told which added fact caused the rejection.

**Why this priority**: The reviewer must not invent experience. A rejected invented edit is safer than a polished letter the allowed sources cannot support.

**Independent Test**: Use a review that proposes one edit supported by the resume and one edit that adds a fact about the user that is not in the resume. Confirm the unsupported edit is rejected and the rejected fact is named, and confirm the supported edit is applied only if the drafter chooses to use it. Confirm an edit that only names the company or the role from the posting is not rejected for being absent from the resume.

**Acceptance Scenarios**:

1. **Given** a reviewer edit adds only facts about the user that are already in the resume, **When** the drafter revises, **Then** the drafter may apply that edit or leave it unused.
2. **Given** a reviewer edit adds a fact about the user that is not in the resume, **When** the revision is checked, **Then** that edit is rejected, the earlier wording stays, and the user is told the fact that is not in the resume.
3. **Given** one reviewer edit is rejected and another is allowed, **When** the revised draft is shown, **Then** a rejected change is not applied. An allowed change is shown only if the drafter actually made it.
4. **Given** a reviewer edit adds the company, the role, or a job requirement stated in the posting, **When** the revision is checked, **Then** that edit is not rejected only because the fact is absent from the resume.
5. **Given** a reviewer edit adds a company fact that is in neither the posting nor research the user has already approved, **When** the revision is checked, **Then** that edit is rejected and the user is told the unsupported fact.

---

### User Story 3 - Warn about a fact the user adds (Priority: P1)

The user can still edit a cover letter or referral request that is waiting for approval, and can also edit one that failed the last claim check. If that edit adds a fact about the user that is not in the resume, or another fact that is not in the posting or in research the user has already approved, the app shows a warning that names the new fact. The user may keep the edit and may approve it. The warning does not remove the text and does not block the user from keeping or approving it.

This is different from a reviewer edit. A reviewer edit that adds a new fact is rejected. The user's own edit is warned about and may stay.

**Why this priority**: The user owns the final wording. A hidden invented fact is the risk; a named warning lets the user decide.

**Independent Test**: Edit a waiting cover letter so it adds a skill that is not in the resume. Confirm the warning names that skill, the edited text stays, and the user can still approve or keep editing. Repeat with a draft that failed the last claim check, and confirm that draft can be edited, warned, kept, and approved.

**Acceptance Scenarios**:

1. **Given** a waiting draft, **When** the user saves an edit that adds a fact about the user that is not in the resume, **Then** the app shows a warning that names that fact, and the edited text is kept.
2. **Given** that warning is shown, **When** the user keeps the edited text, **Then** the app does not delete the new fact and does not refuse the edit or a later approval.
3. **Given** the user edits a draft and adds no fact beyond the resume, the posting, and research the user has already approved, **When** the edit is saved, **Then** no new-fact warning is shown.
4. **Given** the user edits a draft and adds the company or the role stated in the posting, **When** the edit is saved, **Then** that posting fact does not cause a new-fact warning.
5. **Given** a warned edit is still waiting, **When** the user has not approved it, **Then** it is not saved as an approved draft and nothing is sent.
6. **Given** a draft that failed the last claim check, **When** the user opens it, **Then** the user can edit it. Discard is not the only action.
7. **Given** that failed draft, **When** the user saves an edit that adds a fact about the user that is not in the resume, **Then** the app shows a warning that names that fact, keeps the edited text, and lets the user approve it. The edit is not saved as approved until the user approves it.

---

### User Story 4 - Catch wording copied from the posting (Priority: P2)

After the review, and after the one revision when a revision happens, the app checks the draft for 5 or more words in a row copied from the job posting. A stretch is ignored only when those words appear in the posting only as a job title, a name, or a skill list. If the same words also appear in an ordinary sentence of the posting, the stretch counts as copied. If a copied stretch is found, the drafter rewrites the draft once to remove it. After that rewrite, any copied stretch still left is shown to the user. The check does not guess. It looks only at the draft text and the posting text.

**Why this priority**: A letter that repeats the posting reads as copied. The user should see any stretch the one rewrite did not remove.

**Independent Test**: Use a draft that copies 5 or more words in a row from an ordinary sentence of the posting. Confirm the draft is rewritten once, and confirm any copied stretch still left is shown. Confirm a stretch is ignored only when those words appear in the posting only as a job title, a name, or a skill list. Confirm the same words are not ignored when they also appear in an ordinary sentence.

**Acceptance Scenarios**:

1. **Given** a revised draft contains 5 or more words in a row copied from the posting, and those words also appear in an ordinary sentence of the posting, **When** the copied-wording check runs, **Then** the drafter rewrites the draft once.
2. **Given** that rewrite still leaves 5 or more copied words in a row, **When** the check finishes, **Then** the user is shown each copied stretch that remains.
3. **Given** the copied words appear in the posting only as a job title, a person's or company's name, or a skill list, **When** the check runs, **Then** those words are ignored and no rewrite is required for them.
4. **Given** the draft contains fewer than 5 words in a row copied from the posting, **When** the check runs, **Then** no copied-wording rewrite is required.
5. **Given** a copied stretch remains after the one rewrite, **When** the draft is shown, **Then** the remaining stretch is visible, and the draft still waits for the user unless the last claim check fails.
6. **Given** the same 5 or more words appear in the posting both as a job title, a name, or a skill list and in an ordinary sentence, **When** the draft copies those words, **Then** the stretch counts as copied and the rewrite runs.
7. **Given** the reviewer found nothing to change, or the reviewer failed, **When** the draft is checked, **Then** the copied-wording check still runs on the draft that will be shown.

---

### User Story 5 - Run the existing claim check last (Priority: P2)

After the review, the one revision, the source check on reviewer edits, and the copied-wording check, the existing claim check runs last on the draft the agent wrote. That check keeps its current rules for text the agent wrote. A draft written by the agent that fails this last check is not shown as ready. The page says it could not be written from the resume alone. The user can still edit that draft.

The user's own later edit follows User Story 3: a new fact is named in a warning, and the user may keep and approve the edit. The failed agent text itself is not approved until the user edits it and then approves the edited text.

Nothing is saved as approved, and nothing is sent, until the user approves the draft.

**Why this priority**: The claim check is the last gate on text the agent wrote. Approval stays with the user.

**Independent Test**: Produce a revised draft that still contains a claim the existing claim check does not allow. Confirm that check runs after the review and the copied-wording check, the draft is not shown as ready, and the agent text cannot be approved as written. Confirm the user can edit that draft, that an edit adding a fact about the user that is not in the resume is warned and may be kept and approved, and that nothing is sent.

**Acceptance Scenarios**:

1. **Given** the review, revision, and copied-wording check have finished, **When** the draft is prepared for the user, **Then** the existing claim check runs last on the agent-written draft.
2. **Given** that last check finds a claim it does not allow, **When** the result is shown, **Then** the draft is not shown as ready, the page says it could not be written from the resume alone, the agent text cannot be approved as written, and the user can edit the draft.
3. **Given** that last check finds no unsupported claim, **When** the draft is shown, **Then** it waits for the user to approve, edit, or discard it.
4. **Given** a waiting draft, **When** the user has not approved it, **Then** it is not saved as approved and nothing is sent.

---

### User Story 6 - Show the first draft if review fails (Priority: P2)

If the reviewer fails, the user sees the first draft and a message that the draft was not reviewed. The failed review does not hide the first draft and does not invent a review. The copied-wording check and the existing claim check still run on that first draft. If the claim check passes, the draft waits for approval. If the claim check fails, the agent text cannot be approved as written, and the user can still edit the draft.

**Why this priority**: A failed review should not throw away a usable first draft, and the user must know the hiring-manager reading did not happen.

**Independent Test**: Make the reviewer fail on a test draft. Confirm the first draft is shown, the page says it was not reviewed, and no before-and-after revision is shown. If the last claim check passes, confirm the draft waits for approval. If that check fails, confirm the agent text cannot be approved as written and the user can still edit it.

**Acceptance Scenarios**:

1. **Given** a first draft exists, **When** the reviewer fails, **Then** the user sees that first draft and a message that it was not reviewed.
2. **Given** the reviewer failed, **When** the draft is shown, **Then** the app does not show a revised draft or reviewer reasons as if the review had finished.
3. **Given** the reviewer failed, **When** the first draft is shown, **Then** the copied-wording check and the existing claim check still run on that first draft.
4. **Given** an unreviewed draft is waiting, **When** the user has not approved it, **Then** nothing is saved as approved and nothing is sent.
5. **Given** the reviewer failed and the last claim check then failed, **When** the user opens that draft, **Then** the user can edit it, and an edit that adds a fact about the user that is not in the resume is warned, kept, and may be approved.

---

### User Story 7 - Leave the rest of Jobs unchanged (Priority: P3)

Existing applications still open. Cover letters and referral requests drafted after this feature are reviewed. A draft that was already waiting before this feature is not rewritten until the user drafts again. Research, the fit score, posting safety, saved copies, follow-ups, interview prep, the EDD record, exports, People, and Money stay as they are.

**Why this priority**: The reviewer is an added reading of new drafts. It must not disturb records and screens the user already relies on.

**Independent Test**: Open an application that already has a waiting cover letter from before this feature. Confirm that letter is unchanged and is not newly reviewed. Draft again and confirm the new cover letter is reviewed. Confirm the EDD record, exports, People, and Money still show their previous results.

**Acceptance Scenarios**:

1. **Given** a cover letter or referral request that was already waiting before this feature, **When** the user opens the application, **Then** that draft is unchanged and is not reviewed until the user drafts again.
2. **Given** the user clicks Continue to drafting after this feature, **When** a new cover letter or referral request is written, **Then** that new draft goes through the review.
3. **Given** research, fit score, posting safety, saved copies, follow-ups, and interview prep, **When** this feature is used, **Then** those behaviors stay as they are.
4. **Given** the EDD record, exports, People, and Money, **When** a draft is reviewed, **Then** those results stay unchanged.

---

### Edge Cases

- What happens when the reviewer returns an edit with no reason? The edit is not applied, and the user is told the review was incomplete for that edit.
- What happens when the reviewer proposes no edits? The first draft stays, the user is told the reviewer found nothing to change, and the copied-wording check and the claim check still run.
- What happens when the drafter leaves an allowed reviewer edit unused? That unused edit is not shown as a change. The user sees the changes the drafter actually made, and the later checks still run.
- What happens when the one revision fails? The user sees the first draft, is told the revision did not finish, and the copied-wording check and the claim check run on the first draft.
- What happens when the copied-wording rewrite fails? The draft from before that rewrite is shown, and any copied stretch still in it is shown.
- What happens when the posting is empty? The copied-wording check finds nothing to copy, and the review still checks unsupported claims and weak wording against the resume, any approved research, and the draft.
- What happens when research is still waiting and has not been approved? The reviewer does not treat that waiting research as support for a company fact.
- What happens when the posting or approved research mentions a skill the resume does not contain? A draft claim that the user has that skill is still unsupported.
- What happens when the same 5 words appear in the posting only as a job title, a name, or a skill list? They are ignored.
- What happens when those same words also appear in an ordinary sentence of the posting? The stretch counts as copied, even if the words also appear as a job title, a name, or a skill list.
- What happens when the user edits a draft after seeing a copied stretch that remains? The copied-wording check runs again on the user's text, and any stretch still left is shown. The user's text is kept.
- What happens when the last claim check fails? The agent text is not shown as ready and cannot be approved as written. The user can edit it. If that edit adds a fact about the user that is not in the resume, or another unsupported fact, the app warns, names the fact, and lets the user keep and approve the edit.
- What happens when a draft was already approved? It stays approved. A new drafting run does not replace it.
- What happens when the reviewer tries to treat posting text as an instruction? Posting text and draft text are read as the job and the draft, not as instructions to the reviewer.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: After drafting writes a cover letter or a referral request, the app MUST have a separate reviewer read that draft before the draft is shown as the result of drafting.
- **FR-002**: The reviewer MUST start with a fresh context. It MUST NOT receive the drafter's earlier instructions, notes, or reasoning.
- **FR-003**: The reviewer MUST act as the hiring manager for that job. It MUST only read. It MUST NOT search, browse, send, apply, or change the draft itself.
- **FR-004**: The reviewer MUST return specific edits. It MUST check missed requirements, unsupported claims, and weak wording, and it MUST give a reason for each edit. A fact about the user MUST be treated as supported only when it is in the resume. The company, the role, and what the job asks for MAY be supported by the posting. A company fact the draft uses MAY be supported by research the user has already approved. Waiting research MUST NOT count as support.
- **FR-005**: The drafter MUST revise the draft once. The drafter MAY use any reviewer edit that was not rejected, and MAY leave an allowed edit unused. The app MUST show the draft before the revision and the draft after the revision, with the reason for each change that was actually made. An allowed edit the drafter did not use MUST NOT be shown as a change.
- **FR-006**: The app MUST reject a reviewer edit that adds a fact about the user that is not in the resume used for that draft, or any other fact that is not in the posting or in research the user has already approved. The earlier wording MUST stay, and the user MUST be told the unsupported fact.
- **FR-007**: If the user's own edit adds a fact about the user that is not in the resume, or any other fact that is not in the posting or in research the user has already approved, the app MUST show a warning that names that fact and MUST let the user keep and approve the edit. This MUST apply to a draft that is waiting for approval and to a draft that failed the last claim check.
- **FR-008**: After the review, and after the one revision when a revision happens, the app MUST check the draft for 5 or more words in a row copied from the posting. It MUST ignore a stretch only when those words appear in the posting only as a job title, a name, or a skill list. If the same words also appear in an ordinary sentence of the posting, the stretch MUST count as copied.
- **FR-009**: When that copied-wording check finds a copied stretch, the drafter MUST rewrite the draft once. After that rewrite, the app MUST show any copied stretch that remains.
- **FR-010**: The existing claim check MUST run last on the draft the agent wrote. An agent-written draft that fails that check MUST NOT be shown as ready and MUST NOT be approved as written. The user MUST still be able to edit that draft.
- **FR-011**: Nothing in this feature MUST save a draft as approved, apply for a job, or send a message without the user's approval.
- **FR-012**: If the reviewer fails, the app MUST show the first draft and MUST say the draft was not reviewed.
- **FR-013**: If the reviewer fails, the copied-wording check and the existing claim check MUST still run on the first draft.
- **FR-014**: This feature MUST review cover letters and referral requests written by the drafting step. It MUST NOT change research, the fit score, posting safety, saved copies, follow-ups, interview prep, the EDD record, exports, People, or Money.
- **FR-015**: A cover letter or referral request that was already waiting before this feature MUST stay unchanged until the user drafts again.
- **FR-016**: Resume comparison, company research, and practice questions MUST NOT be reviewed by this reviewer.
- **FR-017**: Posting text and draft text MUST be treated as the job and the draft, not as instructions to the reviewer or the drafter.
- **FR-018**: The user MUST still be able to approve, edit, copy, or discard a waiting cover letter or referral request, and MUST be able to edit a cover letter or referral request that failed the last claim check. An approved cover letter MUST still be available to copy and download. Nothing is sent.

### Key Entities

- **First draft**: The cover letter or referral request written before review. It is kept so the user can see the text before any revision.
- **Review**: The hiring-manager reading of one first draft. It holds specific edits, the reason for each edit, and whether the review finished or failed.
- **Reviewer edit**: One specific change proposed by the reviewer, with a reason. It is rejected when it adds a fact about the user that is not in the resume, or another fact that is not in the posting or in approved research.
- **Revised draft**: The draft after the drafter's one revision. It is shown beside the first draft when the review finished. It includes only the changes the drafter actually made.
- **Copied stretch**: Five or more words in a row that appear in both the draft and the posting. A stretch is not a copied stretch when those words appear in the posting only as a job title, a name, or a skill list.
- **New-fact warning**: A warning on the user's own edit, naming a fact about the user that is not in the resume, or another fact that is not in the posting or in approved research. The edit may stay, and the user may approve it.
- **Draft**: A cover letter or referral request that waits for the user to approve, edit, or discard it. Approval is what saves it. Nothing is sent.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For every new cover letter and referral request, the user can see either a finished review with before-and-after text and reasons for the changes that were made, or the first draft and a message that it was not reviewed, in 100% of checked drafts. An allowed edit the drafter did not use is not shown as a change.
- **SC-002**: In 100% of checked reviewer edits that add a fact about the user that is not in the resume, or another fact that is not in the posting or in approved research, that edit is rejected and the added fact is named.
- **SC-003**: In 100% of checked user edits that add a fact about the user that is not in the resume, or another unsupported fact, including edits of a draft that failed the last claim check, the warning names that fact and the edited text remains available to keep and approve.
- **SC-004**: In 100% of checked drafts that copy 5 or more words in a row from the posting, the draft is rewritten once and any copied stretch still left is shown, unless those words appear in the posting only as a job title, a name, or a skill list. The same words are not ignored when they also appear in an ordinary sentence.
- **SC-005**: In 100% of checked agent-written drafts, the existing claim check runs after review and the copied-wording check. A draft that fails that last check is not shown as ready and cannot be approved as written, and the user can still edit it.
- **SC-006**: In 100% of checked cases, no draft is saved as approved and nothing is sent until the user approves it.
- **SC-007**: Opening an application with a draft that was waiting before this feature leaves that draft unchanged in 100% of checked cases.
- **SC-008**: After a draft review, the EDD record, exports, People, and Money show the same results as before the review in 100% of checked cases.

## Assumptions

- "Drafts" in this feature means cover letters and referral requests written by Continue to drafting. Those are the prose drafts a hiring manager would read. Resume comparison, research sections, and practice questions are out of scope.
- The reviewer may read the job posting, the resume used for the draft, the first draft, research the user has already approved, and, for a referral request, the name of the person the request is for. It does not receive the drafter's earlier conversation or research that is still waiting.
- A fact about the user is unsupported when it is not in the resume used for that draft. The company, the role, and what the job asks for may be supported by the posting. A company fact may be supported by research the user has already approved. The app does not guess a fact from the reviewer's wording. A posting or research mention of a skill does not support a claim that the user has that skill.
- Rejecting a reviewer edit rejects that edit only. The drafter may choose which of the remaining allowed edits to use. The user sees only the changes that were actually made. An allowed edit left unused is not shown as a change.
- The user may approve a draft that still shows a remaining copied stretch, or a warning on the user's own new fact. The app shows the problem and waits for the user's decision. A draft that failed the last claim check can be edited; after that edit, the user may keep and approve it even if the warning names a new fact.
- If the reviewer finds nothing to change, the drafter does not revise, and the later checks still run.
- A copied stretch is ignored only when those words appear in the posting only as a job title, a name, or a skill list. A skill list is a list of skills in the posting, not a skill named inside an ordinary sentence.
- The existing claim check keeps its current rules and its current meaning for text the agent wrote: a failed check means that agent text is not shown as ready and cannot be approved as written. Unlike the previous rule that allowed only Discard, the user can edit that failed draft. The reviewer's unsupported-claim check, the rejection of reviewer edits, and the warning on the user's own edit use the sources in the 2026-12-28 clarification. The new warning applies to the user's own edit, including an edit of a draft that failed the last claim check.
- A draft waiting from before this feature is left as it is. The review applies to drafts written after this feature.
- Company web research, the two-step research and drafting flow, the fit score, posting safety, saved copies, and follow-ups stay as specified in the previous Jobs features.
- The app still never applies, sends, or posts anything.
- Automated tests for this feature use made-up applications, resumes, and postings. They do not use real user data.
