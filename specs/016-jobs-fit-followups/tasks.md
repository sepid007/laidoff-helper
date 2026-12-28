---

description: "Task list for Jobs Fit, Safety, Saved Copies, and Follow-ups"
---

# Tasks: Jobs Fit, Safety, Saved Copies, and Follow-ups

**Input**: Design documents from `/specs/016-jobs-fit-followups/`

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

- [X] T001 Confirm `backend/requirements.txt` and `frontend/package.json` stay unchanged, and that backend and frontend tests still start from the repo root as in `specs/016-jobs-fit-followups/quickstart.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Additive storage and response fields that every story reads

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Add startup migrations in `backend/app/db.py` that only add missing pieces. Add Profile columns from data-model.md `Profile.career_goals`, `Profile.preferred_locations`, `Profile.remote_preference`, and `Profile.work_authorization`. Create `jobs_fit_scores` with data-model.md `Fit score.id`, `Fit score.application_id`, `Fit score.run_id`, `Fit score.partial`, `Fit score.career_goals_used`, `Fit score.profile_note`, and `Fit score.created_at`. Create `jobs_fit_checks` with data-model.md `Fit check.location_result`, `Fit check.location_quote`, `Fit check.remote_result`, `Fit check.remote_quote`, `Fit check.authorization_result`, and `Fit check.authorization_quote`. Create `jobs_applied_copies` with data-model.md `Applied copy.application_id`, `Applied copy.applied_on`, `Applied copy.posting_text`, `Applied copy.resume_text`, `Applied copy.letter_text`, and `Applied copy.created_at`. Create `jobs_followup_suggestions` with data-model.md `Follow-up suggestion.id`, `Follow-up suggestion.application_id`, `Follow-up suggestion.sequence`, `Follow-up suggestion.proposed_on`, `Follow-up suggestion.state`, `Follow-up suggestion.event_id`, `Follow-up suggestion.created_at`, and `Follow-up suggestion.decided_at`. Do not rename or delete existing tables, columns, or rows
- [X] T003 Add read and write helpers in `backend/app/db.py` for the four new tables, and include `fit_skills`, `fit_experience`, and `fit_goals` as allowed `agent_items` kinds. Keep old application, profile, suggestion, and item reads working when the new rows are absent
- [X] T004 [P] Add the new Profile fields, summary fields, prepare and research `safety_confirmed`, and the 409 safety body from `specs/016-jobs-fit-followups/contracts/api.md` to `backend/app/models.py`
- [X] T005 Extend `GET /api/jobs/applications/{id}/agent` in `backend/app/api/jobs_agent.py` so an application with no new rows returns `fit.available` false, `applied_copy.available` false, and the current research, drafts, and suggestions unchanged

**Checkpoint**: The database migrates on startup, older applications still open, and existing tests that do not depend on the 7-day follow-up or same-run drafts still pass

---

## Phase 3: User Story 1 - Research first, then choose to draft (Priority: P1) 🎯 MVP

**Goal**: Research and drafts researches the company and stops. Continue to drafting starts a second run that writes the comparison, cover letter, and referral requests from approved research only.

**Independent Test**: Start Research and drafts on a test application. Confirm the run ends with research sections and no new comparison, cover letter, or referral request. Leave research waiting, click Continue to drafting, and confirm those drafts are made, wait for approval, and do not treat a waiting finding as a fact.

### Tests for User Story 1

- [X] T006 [P] [US1] Write backend tests in `backend/tests/test_jobs_agent.py` and `backend/tests/test_jobs_graph.py` for: the research run creates no comparison, cover letter, or referral; the fallback research path also creates none; Continue to drafting is refused before the research run ends; after it ends, the draft run starts even if research is still waiting; drafts use only approved research; a second research run does not start drafting by itself
- [X] T007 [P] [US1] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: Research and drafts ends without new drafts; Continue to drafting is hidden until the run ends; the button stays available while research is waiting; clicking it starts the draft run

### Implementation for User Story 1

- [X] T008 [US1] Change `backend/app/jobs_graph.py` so the research graph goes from sections to the approval gate and does not call the draft functions. Keep company research, limits, the log, and fallback research
- [X] T009 [US1] Change the standard research steps in `backend/app/jobs_agent.py` so fallback research no longer drafts first. Add a draft run that calls the existing comparison, cover letter, and referral functions with approved research only, and with posting, resume, and Profile when none is approved
- [X] T010 [US1] Add `POST /api/jobs/applications/{id}/agent/draft` in `backend/app/api/jobs_agent.py`, returning 202 when a research run has ended and 409 when it has not or another run is going, as in `specs/016-jobs-fit-followups/contracts/api.md`
- [X] T011 [US1] Update `frontend/src/api.ts` and `frontend/src/components/JobsAgent.tsx` so Research and drafts stays the first action, the finished research run shows no new drafts from that run, and Continue to drafting starts the draft run. Reuse `Button` and `StatusMessage`

**Checkpoint**: The two-run split works. The fit score shown by User Story 1 scenario 1 is completed in User Story 2

---

## Phase 4: User Story 2 - See a fit score with reasons (Priority: P1)

**Goal**: The first run scores skills, experience, and career goals when career goals are filled in. Python calculates the total after the user approves the parts. Empty career goals produce a Partial score.

**Independent Test**: Fill in career goals, run research and fit, and confirm three part scores with reasons and resume evidence, a total that matches 40/35/25 after approval, and no total before approval. Clear career goals, run again, and confirm Partial score and a total that matches 53/47.

### Tests for User Story 2

- [X] T012 [P] [US2] Write backend tests in `backend/tests/test_jobs_fit.py` for: part scores are whole numbers from 0 to 100; evidence missing from the resume rejects the part; a model-supplied total is ignored; approved full parts produce the 40/35/25 total rounded half up; empty career goals skip `fit_goals` and use 53/47 with label Partial score; a waiting part leaves the total not final; a discarded or unscored part makes the total Not available; Profile fields save empty and are not guessed
- [X] T013 [P] [US2] Write frontend tests in `frontend/tests/profile.test.tsx` and `frontend/tests/jobs_agent.test.tsx` for the four optional Profile fields, per-part Approve and Discard, "The total is waiting for approval.", the final Fit score or Partial score, and Not available when no score exists

### Implementation for User Story 2

- [X] T014 [US2] Save and return data-model.md `Profile.career_goals`, `Profile.preferred_locations`, `Profile.remote_preference`, and `Profile.work_authorization` in `backend/app/api/profile.py` and `backend/app/db.py`, leaving an empty field empty
- [X] T015 [US2] Add the four optional fields to `frontend/src/api.ts` and `frontend/src/components/ProfileForm.tsx`, reusing `Field` and `Button`
- [X] T016 [US2] Create `backend/app/jobs_fit.py` to request part scores, reject evidence that is not in the run resume, store fit parts with data-model.md `Fit part.state`, `Fit part.payload.score`, `Fit part.payload.reason`, `Fit part.payload.evidence`, and `Fit part.payload.unscored_reason`, save data-model.md `Fit score.partial`, `Fit score.career_goals_used`, and `Fit score.profile_note`, and calculate the total only from approved parts
- [X] T017 [US2] Call fit scoring at the end of the research-and-fit run in `backend/app/jobs_agent.py` and `backend/app/jobs_graph.py`, including the fallback path, and return the fit summary from `backend/app/api/jobs_agent.py`
- [X] T018 [US2] Let `PATCH /api/jobs/agent/items/{id}` in `backend/app/api/jobs_agent.py` approve or discard fit parts and recalculate the total
- [X] T019 [US2] Show the fit parts, waiting total, final total, Partial score label, earlier-Profile note, and Not available state in `frontend/src/components/JobsAgent.tsx`

**Checkpoint**: A finished research run shows a fit score that the user can approve, and Continue to drafting still works while parts are waiting

---

## Phase 5: User Story 3 - Warnings for location and work authorization (Priority: P1)

**Goal**: After the first run, show location, remote, and work-authorization results from saved Profile text and stated posting text only. Empty or unclear checks show Not checked. The user can still continue.

**Independent Test**: Set a preferred location and work authorization, use a posting that states a different location and authorization, run research and fit, and confirm a warning for each conflict. Clear those Profile fields, run again, and confirm Not checked and that Continue to drafting is still offered.

### Tests for User Story 3

- [X] T020 [P] [US3] Write backend tests in `backend/tests/test_jobs_fit.py` for: a clear conflict quotes the posting; an empty Profile field is Not checked; a posting that states no matching fact is Not checked; an unclear comparison is Not checked; location and remote are separate results; a warning does not block the draft run
- [X] T021 [P] [US3] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for the three check results, the quoted posting text, Not checked, and Continue to drafting remaining available

### Implementation for User Story 3

- [X] T022 [US3] Add the location, remote, and work-authorization checks to `backend/app/jobs_fit.py`, writing data-model.md `Fit check.location_result`, `Fit check.location_quote`, `Fit check.remote_result`, `Fit check.remote_quote`, `Fit check.authorization_result`, and `Fit check.authorization_quote`. Use no model call, and do not treat a missing fact as a match or a conflict
- [X] T023 [US3] Run those checks at the end of the research-and-fit run in `backend/app/jobs_agent.py` and return them on the application summary in `backend/app/api/jobs_agent.py`
- [X] T024 [US3] Show the three check results in `frontend/src/components/JobsAgent.tsx` without hiding Continue to drafting

**Checkpoint**: Fit checks appear after the first run and never block drafting

---

## Phase 6: User Story 4 - Posting text is checked before a model sees it (Priority: P1)

**Goal**: Before Prepare, research, or interview prep sends posting text, remove hidden text from the copy that is sent, show instruction-like lines, and keep the original text.

**Independent Test**: Paste a posting with a hidden line and a visible "ignore instructions" line. Start Prepare. Confirm the original paste is unchanged, the hidden line is absent from the text used for Prepare, and the instruction-like line is shown before any field is filled. Repeat for research and interview prep.

### Tests for User Story 4

- [X] T025 [P] [US4] Write backend tests in `backend/tests/test_posting_safety.py` and `backend/tests/test_jobs_agent.py` for: hidden characters and hidden markup are removed from the sent copy; the stored original is unchanged; instruction-like lines return 409 until `safety_confirmed` is true; Stop writes nothing; a posting with no hidden text and no instruction-like lines continues with no warning; company page reads are unchanged
- [X] T026 [P] [US4] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for the instruction-like lines panel, Continue, and Stop on Prepare, Research and drafts, and interview prep

### Implementation for User Story 4

- [X] T027 [US4] Create `backend/app/posting_safety.py` to produce data-model.md `Posting safety result.cleaned_text` and `Posting safety result.instruction_lines`, and to require data-model.md `Posting safety result.confirmed` before the cleaned copy is sent when instruction-like lines exist
- [X] T028 [US4] Apply the safety check in `backend/app/jobs_agent.py` before Prepare, research, and interview prep send posting text, including pasted text and text read from a job link. Return the 409 body from `specs/016-jobs-fit-followups/contracts/api.md` in `backend/app/api/jobs_agent.py`. When a status change to Interview finds instruction-like lines, do not start interview prep until the user continues
- [X] T029 [US4] Make `read_job_posting` in `backend/app/jobs_tools.py` return the cleaned posting copy to the research model, without rewriting the saved description
- [X] T030 [US4] Add the safety panel, Continue, and Stop to `frontend/src/components/JobsAgent.tsx` and `frontend/src/api.ts`, reusing `Button` and `StatusMessage`

**Checkpoint**: Prepare, research, and interview prep pause on instruction-like lines and never rewrite the original posting

---

## Phase 7: User Story 5 - Keep a read-only copy when the job is first marked Applied (Priority: P2)

**Goal**: The first Applied mark saves a read-only copy of the posting, resume, and approved letter. Interview prep uses that copy when it exists.

**Independent Test**: Approve a cover letter, mark a test application Applied, then edit the live posting and resume. Start interview prep and confirm the questions use the saved posting and saved resume, and that the copy cannot be edited. On an application never marked Applied, confirm interview prep uses the current posting and resume.

### Tests for User Story 5

- [X] T031 [P] [US5] Write backend tests in `backend/tests/test_jobs_agent.py` for: first Applied saves the copy; a missing approved letter stores an empty letter; a missing resume stores an empty resume; later edits and a later Applied mark do not change the copy; interview prep uses the copy when it exists and current files when it does not; an application Applied before this feature has no copy
- [X] T032 [P] [US5] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for the read-only copy, Not available when no copy exists, Not available for a missing letter or resume, and the interview-prep note that the saved copy was used

### Implementation for User Story 5

- [X] T033 [US5] On the first change to Applied in `backend/app/api/jobs.py`, insert `jobs_applied_copies` with data-model.md `Applied copy.application_id`, `Applied copy.applied_on`, `Applied copy.posting_text`, `Applied copy.resume_text`, `Applied copy.letter_text`, and `Applied copy.created_at`. Save the approved cover letter only. Do not update the row later
- [X] T034 [US5] Add read-only `GET /api/jobs/applications/{id}/applied-copy` in `backend/app/api/jobs_agent.py`, and make interview prep in `backend/app/jobs_agent.py` use the saved posting, resume, and letter when the copy exists. If the saved resume is empty, use the current resume and say the saved resume was not available
- [X] T035 [US5] Show the read-only copy and the interview-prep note in `frontend/src/components/JobsAgent.tsx`

**Checkpoint**: Interview prep after the first Applied mark uses the saved copy, and the copy cannot be edited

---

## Phase 8: User Story 6 - Follow-up suggestion after 10 quiet days (Priority: P2)

**Goal**: Replace the 7-day follow-up. Suggest one follow-up only while the job is still Applied and the status has not changed for 10 days. Allow at most two suggestions. Keep approved follow-ups.

**Independent Test**: Mark a job Applied and make no status change for 10 days. Confirm one suggestion and none at 7 days. Leave the first suggestion waiting and confirm no second one. Approve it, stay Applied for 10 more days, and confirm a second suggestion. Confirm a third is never created, and marking Applied again creates no duplicate.

### Tests for User Story 6

- [X] T036 [P] [US6] Write backend tests in `backend/tests/test_jobs_followups.py` for: no suggestion at 7 days; first suggestion after 10 Applied days with no status change; a status change away from Applied creates none; notes, person contacted, and next step edits do not restart the 10 days; a waiting suggestion is not duplicated; the second suggestion waits until the first is approved or dismissed and then 10 Applied days from that decision; a third is never created; marking Applied again creates none; an old waiting 7-day suggestion stays and counts toward the two; an approved follow-up and its Calendar reminder stay
- [X] T037 [P] [US6] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for the new follow-up suggestion, approve and dismiss, and the absence of a suggestion created at Applied time

### Implementation for User Story 6

- [X] T038 [US6] Create `backend/app/jobs_followups.py` to apply the creation rules in data-model.md `Follow-up suggestion.sequence`, `Follow-up suggestion.proposed_on`, `Follow-up suggestion.state`, and `Follow-up suggestion.decided_at`, counting old `agent_suggestions` follow-ups toward the two
- [X] T039 [US6] Stop `suggest_for_change` in `backend/app/jobs_agent.py` from creating a follow-up when status becomes Applied. Run the due check from `backend/app/api/jobs.py` on status change and from the application summary in `backend/app/api/jobs_agent.py`
- [X] T040 [US6] Let the suggestion decision route in `backend/app/api/jobs_agent.py` approve or dismiss a new follow-up and add the same Calendar reminder as today. Do not send anything
- [X] T041 [US6] Show new follow-up suggestions with the existing approve and dismiss actions in `frontend/src/components/JobsAgent.tsx`

**Checkpoint**: Follow-ups appear only under the 10-day Applied rule, at most two per application

---

## Phase 9: User Story 7 - Existing applications keep working (Priority: P3)

**Goal**: Older applications still open. Missing fit scores and saved copies show Not available. EDD, exports, People, and Money stay unchanged.

**Independent Test**: Open an application created before this feature. Confirm its status, posting, research, drafts, and follow-ups are still there, and that the fit score and saved copy show Not available. Confirm exports, the EDD record, People, and Money are unchanged.

### Tests for User Story 7

- [X] T042 [P] [US7] Write backend tests in `backend/tests/test_jobs_agent.py` for: an older application still returns its posting, status, research, drafts, and follow-ups; missing fit and copy are marked unavailable; a new Research and drafts run uses the two-run flow and keeps previously approved research; export, EDD, People, and Money responses match their previous results
- [X] T043 [P] [US7] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for Not available on an application with no fit score and no saved copy, and for the older application's existing sections still showing

### Implementation for User Story 7

- [X] T044 [US7] Make the summary in `backend/app/api/jobs_agent.py` and the Jobs panel in `frontend/src/components/JobsAgent.tsx` show Not available for a missing fit score or Applied copy, without hiding existing research, drafts, or follow-ups
- [X] T045 [US7] Confirm `backend/app/api/jobs.py` export and EDD routes, `backend/app/api/people.py`, and `backend/app/api/money.py` are unchanged, and that a migrated older database still opens

**Checkpoint**: Older applications remain usable, and the untouched areas still behave as before

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Update old expectations, run the full test commands, and check the Jobs and Profile screens

- [X] T046 Update existing follow-up and research tests in `backend/tests/test_jobs_agent.py` and `backend/tests/test_jobs_graph.py` so they expect no draft inside Research and drafts and no follow-up created at the Applied mark
- [X] T047 Run `.venv/bin/python -m pytest backend/tests -q`, then `npx vitest run` and `npx tsc --noEmit` in `frontend/`, and fix failures from this feature
- [X] T048 Check Profile and the Jobs panel in `frontend/src/components/ProfileForm.tsx` and `frontend/src/components/JobsAgent.tsx` at 375px and 1440px, with WCAG AA contrast and the shared `Button`, `Field`, `Panel`, and `StatusMessage` components
- [X] T049 Walk through the automated and compatibility checks in `specs/016-jobs-fit-followups/quickstart.md` with a throwaway `LAIDOFF_DATA_DIR`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup and blocks every user story
- **User Story 1 (Phase 3)**: Depends on Foundational
- **User Story 2 (Phase 4)**: Depends on User Story 1, because the fit score is produced by the research-and-fit run
- **User Story 3 (Phase 5)**: Depends on User Story 1 for the finished run, and on User Story 2 for the Profile fields
- **User Story 4 (Phase 6)**: Depends on Foundational. Research and interview-prep pauses also need the User Story 1 run entry points
- **User Story 5 (Phase 7)**: Depends on Foundational. Interview prep's posting check is completed with User Story 4
- **User Story 6 (Phase 8)**: Depends on Foundational
- **User Story 7 (Phase 9)**: Depends on User Stories 2, 5, and 6 so Not available can be distinguished from new data
- **Polish (Phase 10)**: Depends on the stories being delivered

### User Story Dependencies

- **User Story 1 (P1)**: Starts after Foundational. Its own check is the two-run split. Scenario 1's fit score is finished in User Story 2
- **User Story 2 (P1)**: Starts after User Story 1
- **User Story 3 (P1)**: Starts after User Stories 1 and 2
- **User Story 4 (P1)**: Can start after Foundational, and should be wired into research before User Story 1 is treated as complete for posting safety
- **User Story 5 (P2)**: Can start after Foundational
- **User Story 6 (P2)**: Can start after Foundational
- **User Story 7 (P3)**: Starts after the new fit, copy, and follow-up data exist

### Within Each User Story

- Tests are written first and should fail before implementation
- Storage helpers before services
- Services before routes
- Routes before UI
- Story checkpoint before the next dependent story

### Parallel Opportunities

- T004 can run beside T002 and T003 only after the model fields are known; T002 and T003 touch `backend/app/db.py` and should stay sequential
- Within a story, the backend test task and the frontend test task marked [P] can run together
- After Foundational, User Stories 5 and 6 can proceed beside User Story 1 if different people own `jobs_agent.py` conflicts carefully. Prefer sequential work on `backend/app/jobs_agent.py` and `frontend/src/components/JobsAgent.tsx`

---

## Parallel Example: User Story 1

```bash
# Launch both User Story 1 test tasks together:
Task: "Write backend tests in backend/tests/test_jobs_agent.py and backend/tests/test_jobs_graph.py"
Task: "Write frontend tests in frontend/tests/jobs_agent.test.tsx"
```

## Parallel Example: User Story 2

```bash
Task: "Write backend tests in backend/tests/test_jobs_fit.py"
Task: "Write frontend tests in frontend/tests/profile.test.tsx and frontend/tests/jobs_agent.test.tsx"
```

## Parallel Example: User Story 4

```bash
Task: "Write backend tests in backend/tests/test_posting_safety.py and backend/tests/test_jobs_agent.py"
Task: "Write frontend tests in frontend/tests/jobs_agent.test.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1, then User Story 2)

1. Complete Phase 1 and Phase 2
2. Complete User Story 1 and confirm research stops before drafts
3. Complete User Story 2 so the first run also shows the fit score required by User Story 1 scenario 1
4. Stop and validate the split run and the fit score

### Incremental Delivery

1. Setup and Foundational
2. User Story 1: two-run split
3. User Story 2: fit score and Profile fields
4. User Story 3: location and authorization checks
5. User Story 4: posting safety
6. User Story 5: Applied copy
7. User Story 6: 10-day follow-ups
8. User Story 7: older applications and untouched areas
9. Polish and quickstart

### Suggested MVP scope

User Story 1 is the first deliverable: Research and drafts stops, and Continue to drafting writes the drafts. Include User Story 2 before calling the first-run acceptance complete, because that story requires the run to produce a fit score.

---

## Notes

- [P] tasks use different files and do not depend on an unfinished task
- [US1] through [US7] map to the spec user stories
- Every constrained field in data-model.md is cited on the task that stores or checks it
- Do not change EDD, export, People, or Money behavior
- Commit only when asked
