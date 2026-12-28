---

description: "Task list for Jobs Draft Reviewer"
---

# Tasks: Jobs Draft Reviewer

**Input**: Design documents from `/specs/017-jobs-draft-reviewer/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.md, contracts/ui.md, contracts/flow.md, quickstart.md

**Tests**: Required. Constitution Principle II says every feature needs automated tests, and the spec defines an independent test for each user story. Within each story, write the tests first and check that they fail.

**Organization**: Tasks are grouped by user story, so each story can be built and tested on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story the task belongs to (US1 to US7)
- Paths follow the web app layout in plan.md: `backend/app/`, `backend/tests/`, `frontend/src/`, `frontend/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm this feature uses the existing app and adds no package

- [X] T001 Confirm `backend/requirements.txt` and `frontend/package.json` stay unchanged, and that backend and frontend tests still start from the repo root as in `specs/017-jobs-draft-reviewer/quickstart.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Review payload shape and fake replies that every story reads

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Add review payload types in `backend/app/models.py` and `frontend/src/api.ts` for data-model.md `Draft item.payload.review`, data-model.md `Review payload.status`, data-model.md `Review payload.message`, data-model.md `Review payload.first_draft`, data-model.md `Review payload.rejected_edits`, data-model.md `Review payload.changes`, data-model.md `Review payload.copied_stretches`, and data-model.md `Review payload.new_fact_warnings`. Keep `agent_items` with no new table or column. An older draft with no review payload must still load
- [X] T003 [P] Create `backend/app/jobs_review.py` with the source set a review may use: resume, cleaned posting, and approved research only. Do not treat waiting research as a source
- [X] T004 Add default FakeWriter replies in `backend/tests/test_jobs_agent.py` for `draft_review`, `draft_revise`, and `draft_uncopy`. The default review returns no edits, so existing cover-letter and referral tests can keep today's letter text once the review call exists

**Checkpoint**: Older applications still open, item payloads still load, and tests that do not yet expect a review still start

---

## Phase 3: User Story 1 - Review a draft as a hiring manager (Priority: P1) 🎯 MVP

**Goal**: After Continue to drafting writes a cover letter or a referral request, a separate reviewer with a fresh context returns specific edits. The drafter revises once and may use only some allowed edits. The user sees Before, After, and the reasons for changes that were actually made.

**Independent Test**: Draft a cover letter and a referral request for a test application. Confirm a separate review happens after each first draft, that the review names missed requirements, unsupported claims, or weak wording with specific edits, that the drafter revises once, and that the user can see the text before and after with reasons for the changes that were made. Confirm an allowed edit the drafter did not use is not shown as a change.

### Tests for User Story 1

- [X] T005 [P] [US1] Write backend tests in `backend/tests/test_jobs_agent.py` for: each new cover letter and referral request gets a `draft_review` call after the first draft; the review call includes the posting, resume, first draft, and approved research, and does not include the drafter instructions; the reviewer call has no search or save step; a missed requirement, an unsupported claim, and weak wording can each return an edit; no edits means no `draft_revise` call and data-model.md `Review payload.status` `nothing_to_change`; the drafter may use only one of two allowed edits; data-model.md `Review payload.changes` lists only changes actually made; the comparison and practice questions are not reviewed; the existing claim check still runs on the draft
- [X] T006 [P] [US1] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: Before and After with reasons for changes that were made; an unused allowed edit is not shown as a change; "The reviewer found nothing to change." when there are no edits; Approve, Edit, and Discard still wait for the user

### Implementation for User Story 1

- [X] T007 [US1] After `_cover_letter` and `_referrals` write the first draft in `backend/app/jobs_agent.py`, call a separate `draft_review` with only the allowed reading set. Store data-model.md `Review payload.first_draft` and data-model.md `Draft item.payload.review`. Treat posting text and draft text as data, not instructions. Do not review the comparison, research, or practice questions
- [X] T008 [US1] In `backend/app/jobs_agent.py`, drop a reviewer edit whose data-model.md `Reviewer edit.reason` is empty and record that the review was incomplete for that edit. Accept data-model.md `Reviewer edit.find`, data-model.md `Reviewer edit.replace`, and data-model.md `Reviewer edit.issue`. When allowed edits remain, call `draft_revise` once. The drafter may leave an allowed edit unused. Save data-model.md `Review payload.changes` for changes actually made, and set data-model.md `Draft item.text` to the revised draft
- [X] T009 [US1] Keep the existing claim check on the draft in `backend/app/jobs_agent.py` until User Story 5 moves it after the copied-wording check. Save data-model.md `Draft item.state` and data-model.md `Draft item.check_message` with the current claim-check result. Do not approve or send the draft
- [X] T010 [US1] Update `frontend/src/components/JobsAgent.tsx` to show Before, After, and the reasons from data-model.md `Review payload.changes`, and to show data-model.md `Review payload.message` when the reviewer found nothing to change. Reuse `Button`, `Panel`, and `StatusMessage`. Keep the layout usable at 375px and 1440px

**Checkpoint**: A new cover letter and referral request are reviewed, and the user can see the changes that were made. Unsupported-edit rejection, user warnings, copied wording, and review failure come in later stories

---

## Phase 4: User Story 2 - Keep reviewer edits inside the allowed sources (Priority: P1)

**Goal**: A reviewer edit is used only when every fact it adds is supported. A fact about the user must be in the resume. The posting may support the company, the role, and what the job asks for. Approved research may support a company fact. A rejected edit leaves the earlier wording and names the unsupported fact.

**Independent Test**: Use a review that proposes one edit supported by the resume and one edit that adds a fact about the user that is not in the resume. Confirm the unsupported edit is rejected and the rejected fact is named, and confirm the supported edit is applied only if the drafter chooses to use it. Confirm an edit that only names the company or the role from the posting is not rejected for being absent from the resume.

### Tests for User Story 2

- [X] T011 [P] [US2] Write backend tests in `backend/tests/test_jobs_review.py` and `backend/tests/test_jobs_agent.py` for: a user skill, employer, title, credential, date, or number absent from the resume is rejected even if the posting or research mentions it; a posting company, role, or job requirement is not rejected only because it is absent from the resume; an approved-research company fact is allowed; waiting research is not support; one rejected edit does not block another allowed edit; data-model.md `Review payload.rejected_edits` names the unsupported fact
- [X] T012 [P] [US2] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: a rejected edit is shown with the named fact; the rejected wording is not in the revised draft; an allowed change appears only if the drafter made it

### Implementation for User Story 2

- [X] T013 [US2] Implement reviewer-edit rejection in `backend/app/jobs_review.py` using data-model.md `Reviewer edit.replace`. Reject a fact about the user that is not in the resume, and any other fact that is not in the posting or in approved research. Return the named fact
- [X] T014 [US2] In `backend/app/jobs_agent.py`, run that rejection before `draft_revise`. Do not pass a rejected edit to the drafter. Keep the earlier wording for that edit. Save the rejection on data-model.md `Review payload.rejected_edits`
- [X] T015 [US2] Show each rejected edit and its named fact in `frontend/src/components/JobsAgent.tsx`. Do not show the rejected replacement as part of After

**Checkpoint**: Reviewer edits cannot add an unsupported fact. User-edit warnings are User Story 3

---

## Phase 5: User Story 3 - Warn about a fact the user adds (Priority: P1)

**Goal**: The user can edit a waiting cover letter or referral request, and a draft that failed the last claim check. If that edit adds an unsupported fact, the app names the fact, keeps the text, and lets the user approve it.

**Independent Test**: Edit a waiting cover letter so it adds a skill that is not in the resume. Confirm the warning names that skill, the edited text stays, and the user can still approve or keep editing. Repeat with a draft that failed the last claim check, and confirm that draft can be edited, warned, kept, and approved.

### Tests for User Story 3

- [X] T016 [P] [US3] Write backend tests in `backend/tests/test_jobs_agent.py` for: an edit that adds a user skill not in the resume keeps the text and fills data-model.md `Review payload.new_fact_warnings`; a posting company or role does not create a warning; an edit with no new unsupported fact leaves the warning list empty; a `check_failed` cover letter or referral request can be edited; after that edit data-model.md `Draft item.state` is `waiting` and data-model.md `Draft item.edited` is true; approval is allowed after the warned edit; approval is still refused while agent text remains `check_failed`; nothing is sent; a too-long cover letter edit is still refused
- [X] T017 [P] [US3] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: the warning names the new fact; the edited text stays; Approve remains available after the warning; a failed draft shows Edit and Discard, and Approve only after an edit is saved

### Implementation for User Story 3

- [X] T018 [US3] Implement the user-edit fact check in `backend/app/jobs_review.py` for data-model.md `New-fact warning`. Use the same sources as reviewer-edit rejection. Return each named fact
- [X] T019 [US3] Change `PATCH /api/jobs/agent/items/{id}` in `backend/app/api/jobs_agent.py` so a `check_failed` cover letter or referral request can be edited or discarded, but not approved while it stays `check_failed`. A saved edit sets data-model.md `Draft item.text`, data-model.md `Draft item.edited`, and data-model.md `Draft item.state` `waiting`, and stores data-model.md `Review payload.new_fact_warnings`. Keep practice-question edit rules unchanged
- [X] T020 [US3] Update `frontend/src/components/JobsAgent.tsx` so a failed cover letter or referral request offers Edit, the saved edit shows each new-fact warning, and Approve is available after that edit. Reuse `Button`, `Field`, and `StatusMessage`

**Checkpoint**: The user can keep a warned edit and approve it. Copied-wording recheck on that edit is finished in User Story 4

---

## Phase 6: User Story 4 - Catch wording copied from the posting (Priority: P2)

**Goal**: After the review, and after the revision when one happens, Python checks for 5 or more words in a row copied from the posting. A stretch is ignored only when those words appear in the posting only as a job title, a name, or a skill list. The drafter rewrites once, and any stretch still left is shown.

**Independent Test**: Use a draft that copies 5 or more words in a row from an ordinary sentence of the posting. Confirm the draft is rewritten once, and confirm any copied stretch still left is shown. Confirm a stretch is ignored only when those words appear in the posting only as a job title, a name, or a skill list. Confirm the same words are not ignored when they also appear in an ordinary sentence.

### Tests for User Story 4

- [X] T021 [P] [US4] Write backend tests in `backend/tests/test_jobs_review.py` and `backend/tests/test_jobs_agent.py` for: 5 copied words from an ordinary sentence cause one `draft_uncopy` call; 4 copied words do not; a title, name, or skill list is ignored only when those words appear in the posting only in that form; the same words count as copied when they also appear in an ordinary sentence; case and edge punctuation do not hide a copied stretch; a leftover stretch is stored in data-model.md `Review payload.copied_stretches`; a failed rewrite keeps the draft from before the rewrite and shows the stretches still in it; a user edit re-runs the check and keeps the user's text; fewer than 5 words needs no rewrite. Use the data-model.md `Copied stretch` rules
- [X] T022 [P] [US4] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: each remaining copied stretch is shown; Approve stays available when a stretch remains and the draft is waiting

### Implementation for User Story 4

- [X] T023 [US4] Implement copied-stretch detection in `backend/app/jobs_review.py` using data-model.md `Copied stretch`. Compare words without regard to case. Ignore a stretch only when every posting occurrence lies inside a job title, a name, or a skill list
- [X] T024 [US4] In `backend/app/jobs_agent.py`, run the copied-wording check after the review and after the revision when one happens, including when the reviewer found nothing to change. On a hit, call `draft_uncopy` once, check again, and save remaining stretches on data-model.md `Review payload.copied_stretches` and the resulting text on data-model.md `Draft item.text`
- [X] T025 [US4] On a user edit in `backend/app/api/jobs_agent.py`, re-run the copied-wording check, keep data-model.md `Draft item.text`, and update data-model.md `Review payload.copied_stretches`
- [X] T026 [US4] Show each remaining copied stretch in `frontend/src/components/JobsAgent.tsx` and say it is still copied from the posting

**Checkpoint**: Copied wording is rewritten once and leftovers are visible. The claim check still needs to move last in User Story 5

---

## Phase 7: User Story 5 - Run the existing claim check last (Priority: P2)

**Goal**: After review, revision, reviewer-edit rejection, and the copied-wording check, the existing claim check runs last on the agent text. Failed agent text is not shown as ready and cannot be approved as written. The user can still edit it. Nothing is approved or sent without the user.

**Independent Test**: Produce a revised draft that still contains a claim the existing claim check does not allow. Confirm that check runs after the review and the copied-wording check, the draft is not shown as ready, and the agent text cannot be approved as written. Confirm the user can edit that draft, that an edit adding a fact about the user that is not in the resume is warned and may be kept and approved, and that nothing is sent.

### Tests for User Story 5

- [X] T027 [P] [US5] Write backend tests in `backend/tests/test_jobs_agent.py` for: `claim_check` runs after `draft_review`, `draft_revise`, and `draft_uncopy`; a failed last check sets data-model.md `Draft item.state` `check_failed` and data-model.md `Draft item.check_message` to the current failure text; that agent text cannot be approved; the user can edit it; a later warned edit may be approved; a passing check leaves the draft waiting; an unapproved draft is not saved as approved and nothing is sent
- [X] T028 [P] [US5] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: a failed claim check still shows "This draft could not be written from the resume alone."; Approve is hidden until an edit is saved; a waiting draft with a copied stretch or a warning can still be approved

### Implementation for User Story 5

- [X] T029 [US5] Move the existing claim check in `backend/app/jobs_agent.py` so it runs last on the agent text, after review, revision, and the copied-wording rewrite. Keep the current number, page-length, and resume-quote rules. Set data-model.md `Draft item.state` and data-model.md `Draft item.check_message` from that last result
- [X] T030 [US5] In `backend/app/api/jobs_agent.py`, refuse approval while data-model.md `Draft item.state` is `check_failed`. Allow approval of a `waiting` draft even when data-model.md `Review payload.copied_stretches` or data-model.md `Review payload.new_fact_warnings` is not empty. Do not send anything
- [X] T031 [US5] Update `frontend/src/components/JobsAgent.tsx` so failed agent text shows the current failure message, Edit, and Discard, and so Approve appears only after the draft is waiting

**Checkpoint**: The existing claim check is the last gate on agent text, and the user can still edit and then approve

---

## Phase 8: User Story 6 - Show the first draft if review fails (Priority: P2)

**Goal**: If the reviewer fails, the user sees the first draft and "This draft was not reviewed." The copied-wording check and the claim check still run. A failed revision shows the first draft and says the revision did not finish.

**Independent Test**: Make the reviewer fail on a test draft. Confirm the first draft is shown, the page says it was not reviewed, and no before-and-after revision is shown. If the last claim check passes, confirm the draft waits for approval. If that check fails, confirm the agent text cannot be approved as written and the user can still edit it.

### Tests for User Story 6

- [X] T032 [P] [US6] Write backend tests in `backend/tests/test_jobs_agent.py` for: a failed or unusable `draft_review` saves data-model.md `Draft item.text` as data-model.md `Review payload.first_draft`, sets data-model.md `Review payload.status` `not_reviewed`, and sets data-model.md `Review payload.message` "This draft was not reviewed."; no `draft_revise` call is made; copied-wording and claim checks still run; a failed `draft_revise` sets `revision_failed` and "The revision did not finish."; a failed review does not drop the first draft; nothing is approved or sent
- [X] T033 [P] [US6] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: the first draft and "This draft was not reviewed."; no Before, After, or reviewer reasons; "The revision did not finish." when the revision fails

### Implementation for User Story 6

- [X] T034 [US6] In `backend/app/jobs_agent.py`, catch review failure and unusable review data. Save the first draft, set data-model.md `Review payload.status` and data-model.md `Review payload.message`, skip the revision, and still run the copied-wording check and the last claim check. On revision failure, keep the first draft and record `revision_failed`
- [X] T035 [US6] Update `frontend/src/components/JobsAgent.tsx` to show the not-reviewed and revision-failed messages from data-model.md `Review payload.message`, and to hide Before and After in those cases

**Checkpoint**: A failed review still leaves a usable first draft, clearly marked as not reviewed

---

## Phase 9: User Story 7 - Leave the rest of Jobs unchanged (Priority: P3)

**Goal**: A draft that was already waiting before this feature stays unchanged until the user drafts again. New drafts are reviewed. Research, fit, safety, saved copies, follow-ups, interview prep, EDD, exports, People, and Money stay as they are.

**Independent Test**: Open an application that already has a waiting cover letter from before this feature. Confirm that letter is unchanged and is not newly reviewed. Draft again and confirm the new cover letter is reviewed. Confirm the EDD record, exports, People, and Money still show their previous results.

### Tests for User Story 7

- [X] T036 [P] [US7] Write backend tests in `backend/tests/test_jobs_agent.py` for: opening an application does not add data-model.md `Draft item.payload.review` to a draft saved without one; Continue to drafting after this feature reviews the new cover letter and referral request; an approved draft stays approved when drafting runs again; research, fit, safety, saved copies, follow-ups, and interview prep keep their current results
- [X] T037 [P] [US7] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: an older waiting draft shows no Before, After, or not-reviewed label; a newly drafted letter shows the review

### Implementation for User Story 7

- [X] T038 [US7] In `backend/app/api/jobs_agent.py` and `backend/app/jobs_agent.py`, leave a draft with no data-model.md `Draft item.payload.review` unchanged when the application is opened. Review only cover letters and referral requests written by a later draft run
- [X] T039 [US7] In `frontend/src/components/JobsAgent.tsx`, show review headings only when data-model.md `Draft item.payload.review` is present. Do not change EDD, export, People, or Money screens

**Checkpoint**: Old drafts and the rest of the app stay as they were. New drafts are reviewed

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Confirm the full review flow and that untouched areas still pass

- [X] T040 Run `.venv/bin/python -m pytest backend/tests -q` from the repo root and fix failures in the Jobs draft, review, and claim-check tests
- [X] T041 Run `npx vitest run` and `npx tsc --noEmit` in `frontend/` and fix failures in `frontend/tests/jobs_agent.test.tsx`
- [X] T042 Walk `specs/017-jobs-draft-reviewer/quickstart.md` on a throwaway `LAIDOFF_DATA_DIR`, including Before and After, a named new-fact warning, and an older draft with no review. Confirm EDD, exports, People, and Money are unchanged
- [X] T043 [P] Confirm `frontend/src/components/JobsAgent.tsx` reuses `Button`, `Field`, `Panel`, and `StatusMessage`, meets WCAG AA contrast, and stays usable at 375px and 1440px

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup. Blocks all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational. This is the review MVP
- **User Story 2 (Phase 4)**: Depends on User Story 1, because rejection happens on reviewer edits
- **User Story 3 (Phase 5)**: Depends on Foundational. The failed-draft edit path is used again by User Story 5
- **User Story 4 (Phase 6)**: Depends on User Story 1 for the draft to check. The user-edit recheck depends on User Story 3
- **User Story 5 (Phase 7)**: Depends on User Story 1 and User Story 4, because the claim check must run after those steps. The edit-after-failure path depends on User Story 3
- **User Story 6 (Phase 8)**: Depends on User Story 4 and User Story 5, because a failed review still runs those checks
- **User Story 7 (Phase 9)**: Depends on User Story 1, so a new draft can be reviewed while an older draft stays unchanged
- **Polish (Phase 10)**: Depends on all user stories

### User Story Dependencies

- **User Story 1 (P1)**: After Foundational. No other story required
- **User Story 2 (P1)**: After User Story 1
- **User Story 3 (P1)**: After Foundational. Can proceed beside User Story 2 after User Story 1 if the edit route is free
- **User Story 4 (P2)**: After User Story 1 and User Story 3
- **User Story 5 (P2)**: After User Story 3 and User Story 4
- **User Story 6 (P2)**: After User Story 5
- **User Story 7 (P3)**: After User Story 1

### Within Each User Story

- Tests are written first and should fail before implementation
- Payload and check helpers before the draft-run wiring
- Draft-run wiring before the API change
- API change before the UI
- Story complete before the next dependent story

### Parallel Opportunities

- T003 can run beside T002
- Backend and frontend tests for the same story can be written together
- After User Story 1, User Story 2 and User Story 3 touch different rules, but both later edit `backend/app/jobs_agent.py` or `frontend/src/components/JobsAgent.tsx`, so the UI tasks should not run at the same time

---

## Parallel Example: User Story 1

```bash
Task: "Write backend tests in backend/tests/test_jobs_agent.py"
Task: "Write frontend tests in frontend/tests/jobs_agent.test.tsx"
```

## Parallel Example: User Story 2

```bash
Task: "Write backend tests in backend/tests/test_jobs_review.py and backend/tests/test_jobs_agent.py"
Task: "Write frontend tests in frontend/tests/jobs_agent.test.tsx"
```

## Parallel Example: User Story 4

```bash
Task: "Write backend tests in backend/tests/test_jobs_review.py and backend/tests/test_jobs_agent.py"
Task: "Write frontend tests in frontend/tests/jobs_agent.test.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1)

1. Complete Phase 1 and Phase 2
2. Complete User Story 1 and confirm a new cover letter and referral request are reviewed
3. Stop and validate Before, After, and the reasons for changes that were made

### Incremental Delivery

1. Setup and Foundational
2. User Story 1: hiring-manager review and one revision
3. User Story 2: reject reviewer edits that add unsupported facts
4. User Story 3: warn on the user's own new fact and allow the edit to stay
5. User Story 4: copied-wording check and one rewrite
6. User Story 5: existing claim check last
7. User Story 6: show the first draft when review fails
8. User Story 7: older drafts and untouched areas
9. Polish and quickstart

### Suggested MVP scope

User Story 1 is the first deliverable: a separate review, one revision, and before-and-after text with reasons. Include User Story 2 before calling the review safe, because a reviewer edit must not add a fact the resume does not support.

---

## Notes

- [P] tasks use different files and do not depend on an unfinished task
- [US1] through [US7] map to the spec user stories
- Every constrained field in data-model.md is cited on the task that stores or checks it
- Do not change EDD, export, People, or Money behavior
- Commit only when asked
