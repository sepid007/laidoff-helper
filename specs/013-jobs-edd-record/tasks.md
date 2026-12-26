# Tasks: Jobs and EDD Record

**Input**: Design documents from `/specs/013-jobs-edd-record/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Automated tests are required by the constitution and by the independent tests in the spec. Write the tests first and confirm they fail before implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (for example, US1, US2)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm Jobs uses the existing local app and adds no new dependency

- [X] T001 Confirm Jobs needs no new package in `backend/requirements.txt` or `frontend/package.json`, that `pypdf` is already listed for reading exported PDFs in tests, and that no secret is added to those files

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared Jobs storage, models, profile gate, and exclusive navigation that every story depends on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Create the Jobs SQLite tables in `backend/app/db.py` for `Job Application.id`, `Job Application.company`, `Job Application.company_address`, `Job Application.position`, `Job Application.type_of_work`, `Job Application.job_id`, `Job Application.found_at`, `Job Application.link`, `Job Application.description`, `Job Application.person_contacted`, `Job Application.notes`, `Job Application.status`, `Job Application.applied_on`, `Job Application.resume_id`, `Job Application.created_at`, `Job Application.updated_at`, `Status Change.id`, `Status Change.application_id`, `Status Change.status`, `Status Change.changed_on`, `Status Change.is_start`, `Status Change.created_at`, `Resume Version.id`, `Resume Version.original_name`, `Resume Version.stored_name`, `Resume Version.content_type`, `Resume Version.size_bytes`, `Resume Version.is_main`, `Resume Version.uploaded_at`, `Work-Search Activity.id`, `Work-Search Activity.activity_on`, `Work-Search Activity.company`, `Work-Search Activity.company_address`, `Work-Search Activity.person_contacted`, `Work-Search Activity.type_of_work`, `Work-Search Activity.result`, `Work-Search Activity.created_at`, `Work-Search Activity.updated_at`, `Certification Reminder.enabled`, `Certification Reminder.first_on`, `Certification Reminder.updated_at`, `Certification Event Link.event_id`, and `Certification Event Link.occurs_on` from `data-model.md`. Deleting an application cascades to its status changes.
- [X] T003 Add Jobs request and response models in `backend/app/models.py`, using the `data-model.md` fields cited in T002 plus `EDD Record Row.week_start`, `EDD Record Row.date`, `EDD Record Row.company`, `EDD Record Row.company_address`, `EDD Record Row.person_contacted`, `EDD Record Row.type_of_work`, `EDD Record Row.result`, `EDD Record Row.missing`, and `EDD Record Row.source` from `data-model.md`
- [X] T004 Add the profile-gated Jobs router in `backend/app/api/jobs.py` and register it in `backend/app/main.py`
- [X] T005 Add the Jobs link after People in `frontend/src/components/NavBar.tsx`, add `#jobs` to the sections in `frontend/src/App.tsx`, and create `frontend/src/components/Jobs.tsx` with the Applications, Resumes, and EDD record tabs using the People tab style

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Track job applications (Priority: P1) 🎯 MVP

**Goal**: The user adds and edits applications with a full job description, changes status with dated history, is blocked on duplicate company and position, and can delete only Saved applications.

**Independent Test**: Add an application with a job description and status, change the status, and confirm the new status and the dated status history are both kept. Try to save another application with the same company and position, and confirm the warning and that the second application is not saved.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T006 [P] [US1] Add pytest coverage in `backend/tests/test_jobs.py` for the profile gate, required company and position, duplicate blocking that ignores letter case and surrounding spaces, keeping an application's own pair on edit, the full description saved and read back, empty date applied for Saved, date applied starting as today for other statuses, the first change from Saved setting date applied, rejecting future date applied and status change dates, rejecting a change to the same status, newest-first history, editing date applied moving the start change, and delete allowed only for Saved, using `Job Application.company`, `Job Application.position`, `Job Application.status`, `Job Application.applied_on`, `Job Application.description`, `Status Change.status`, `Status Change.changed_on`, and `Status Change.is_start` from `data-model.md`
- [X] T007 [P] [US1] Add Vitest coverage in `frontend/tests/jobs.test.tsx` and `frontend/tests/navigation.test.tsx` for exclusive Jobs navigation after People, the three tabs, the application form with date applied hidden for Saved and starting as today otherwise, the duplicate warning, the status change control with its date, status history display, and delete offered only for Saved with confirmation

### Implementation for User Story 1

- [X] T008 [US1] Implement application save, edit, list, read, and delete helpers in `backend/app/db.py`, and the duplicate check on normalized `Job Application.company` and `Job Application.position` from `data-model.md`
- [X] T009 [US1] Implement status change helpers in `backend/app/db.py`: add a change row, set `Job Application.applied_on` on the first change from Saved, mark that change with `Status Change.is_start`, and keep its `Status Change.changed_on` equal to `Job Application.applied_on` when date applied is edited, from `data-model.md`
- [X] T010 [US1] Add the application and status routes from `contracts/api.md` in `backend/app/api/jobs.py`, returning `400` for invalid fields and dates, `409` for a duplicate pair, and `409` when deleting a non-Saved application
- [X] T011 [US1] Add Jobs application and status client functions and types in `frontend/src/api.ts`
- [X] T012 [US1] Build the application list, form, detail view, status history, status change control, duplicate warning, and Saved-only delete in `frontend/src/components/JobsApplications.tsx`, reusing `frontend/src/components/shared/Panel.tsx`, `frontend/src/components/shared/Field.tsx`, `frontend/src/components/shared/Button.tsx`, and `frontend/src/components/shared/StatusMessage.tsx`
- [X] T013 [US1] Style Jobs tabs, the application list, form, and detail view for 375px and 1440px in `frontend/src/styles.css`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - See people at the company and add a follow-up (Priority: P1)

**Goal**: An application lists People with a matching company, and the user can add a follow-up for one of them without logging a contact.

**Independent Test**: Save a person in People with a company, save an application with the same company, open the application, and confirm that person is shown. Use the follow-up button and confirm the person has an open follow-up.

### Tests for User Story 2

- [X] T014 [P] [US2] Add pytest coverage in `backend/tests/test_people.py` for `POST /api/people/{id}/follow-ups` with a picked date and with 3 days, 1 week, and 2 weeks counted from today, rejecting a date before today, returning `409` with the existing open follow-up, creating the 9:00 Calendar reminder with a 1 hour email reminder, and the one-time rebuild that makes `people_follow_ups.contact_id` optional while keeping existing rows, from `data-model.md`
- [X] T015 [P] [US2] Add pytest coverage in `backend/tests/test_jobs.py` for matching People by company, ignoring letter case and surrounding spaces, and returning each match's open follow-up date
- [X] T016 [P] [US2] Add Vitest coverage in `frontend/tests/jobs.test.tsx` for People at this company, the no-match message, adding a follow-up, and showing the existing follow-up instead of adding another

### Implementation for User Story 2

- [X] T017 [US2] Make `people_follow_ups.contact_id` optional in `backend/app/db.py` from `data-model.md`, rebuilding the table once at startup inside one transaction when the column still requires a value
- [X] T018 [US2] Add `POST /api/people/{id}/follow-ups` in `backend/app/api/people.py`, reusing the existing follow-up event creation and the People quick choices counted from today
- [X] T019 [US2] Return matching People with open follow-up dates from `GET /api/jobs/applications/{id}` in `backend/app/api/jobs.py`
- [X] T020 [US2] Add the People follow-up client function in `frontend/src/api.ts`, and show People at this company with the Add follow-up control in `frontend/src/components/JobsApplications.tsx`

**Checkpoint**: At this point, User Stories 1 and 2 should both work independently

---

## Phase 5: User Story 3 - Keep resume versions (Priority: P1)

**Goal**: The user uploads several resume versions, chooses one main version, records which version was used on each application, and cannot delete a version that an application uses.

**Independent Test**: Upload two resume versions, mark one as main, attach one version to an application, and confirm the main version and the application's recorded version are both kept.

### Tests for User Story 3

- [X] T021 [P] [US3] Add pytest coverage in `backend/tests/test_jobs.py` for resume upload type and 10 MB limits, the first upload becoming main, choosing another main, download, recording a version on an application, rejecting an unknown version, blocked delete with the list of applications, and deleting an unused main version leaving no main, using `Resume Version.original_name`, `Resume Version.content_type`, `Resume Version.size_bytes`, `Resume Version.is_main`, and `Job Application.resume_id` from `data-model.md`
- [X] T022 [P] [US3] Add Vitest coverage in `frontend/tests/jobs.test.tsx` for resume upload, the Main marker, Make main, the resume choice on an application, and the blocked delete message

### Implementation for User Story 3

- [X] T023 [US3] Implement resume save, list, main choice, usage count, and delete helpers in `backend/app/db.py`, storing files in the existing uploads folder and using `Resume Version.stored_name` and `Resume Version.is_main` from `data-model.md`
- [X] T024 [US3] Add the resume routes from `contracts/api.md` in `backend/app/api/jobs.py`, reusing `db.ALLOWED_EXTENSIONS` and `db.MAX_FILE_BYTES`, and validating `Job Application.resume_id` from `data-model.md` on application save
- [X] T025 [US3] Add resume client functions in `frontend/src/api.ts`, build the Resumes tab in `frontend/src/components/JobsResumes.tsx`, and add the resume version choice to the application form in `frontend/src/components/JobsApplications.tsx`

**Checkpoint**: At this point, User Stories 1, 2, and 3 should work independently

---

## Phase 6: User Story 4 - Review the weekly EDD work-search record (Priority: P1)

**Goal**: The user sees applications and hand-entered activities in Sunday-to-Saturday weeks, with missing fields flagged and later status changes shown in later weeks.

**Independent Test**: Save an Applied application and a hand-entered activity in the same Sunday-to-Saturday week, and one activity in another week. Change the application to Interview in a later week. Confirm the application appears in both weeks with the correct result, each week shows only its own rows, the six fields appear, and any missing field is flagged.

### Tests for User Story 4

- [X] T026 [P] [US4] Add pytest coverage in `backend/tests/test_jobs.py` for Sunday-to-Saturday weeks, the date-applied row result, one later-week row per week with that week's last status, no second row in the date-applied week, no row for a change to Saved, no rows while the current status is Saved, an earlier week keeping its status after a later change, a backdated date applied, hand-entered activity rows, missing-field flags, empty weeks through the current week, and no answer suggestions, using `EDD Record Row.week_start`, `EDD Record Row.result`, `EDD Record Row.missing`, `Work-Search Activity.activity_on`, and `Work-Search Activity.result` from `data-model.md`
- [X] T027 [P] [US4] Add Vitest coverage in `frontend/tests/jobs.test.tsx` for weeks newest first, the six columns, visible Missing flags, the no-activity week message, adding, editing, and deleting a hand-entered activity, and the Saved jobs note

### Implementation for User Story 4

- [X] T028 [US4] Implement work-search activity save, edit, list, and delete helpers in `backend/app/db.py`, requiring `Work-Search Activity.activity_on` from `data-model.md`
- [X] T029 [US4] Build EDD week rows in `backend/app/jobs_record.py` following the "EDD rows for one application" rules and `EDD Record Row.week_start`, `EDD Record Row.date`, `EDD Record Row.result`, `EDD Record Row.missing`, and `EDD Record Row.source` from `data-model.md`
- [X] T030 [US4] Add the activity routes and `GET /api/jobs/edd` from `contracts/api.md` in `backend/app/api/jobs.py`
- [X] T031 [US4] Add EDD record and activity client functions in `frontend/src/api.ts`, and build the EDD record tab with weeks, Missing flags, and the activity form in `frontend/src/components/JobsEddRecord.tsx`
- [X] T032 [US4] Style EDD weeks and tables so cells stack with labels at 375px and stay readable at 1440px in `frontend/src/styles.css`

**Checkpoint**: At this point, User Stories 1 through 4 should work independently

---

## Phase 7: User Story 5 - Export chosen weeks (Priority: P2)

**Goal**: The user chooses one or more weeks and downloads them as CSV and PDF, without Saved jobs.

**Independent Test**: Save a Saved job, an Applied job, and a hand-entered activity in the same week. Export that week as PDF and CSV, and confirm the Saved job is absent and the other two rows are present.

### Tests for User Story 5

- [X] T033 [P] [US5] Add pytest coverage in `backend/tests/test_jobs.py` for CSV columns, the UTF-8 byte order mark, only the chosen weeks, no Saved jobs, Missing fields, rejecting no week or a non-Sunday week, and PDF text read back with `pypdf`, including week headings, rows, `Missing`, and `?` for characters the built-in font cannot draw
- [X] T034 [P] [US5] Add Vitest coverage in `frontend/tests/jobs.test.tsx` for week checkboxes and the Export PDF and Export CSV buttons enabled only when a week is chosen

### Implementation for User Story 5

- [X] T035 [P] [US5] Write the standard-library PDF writer in `backend/app/jobs_pdf.py`: Helvetica, US Letter turned sideways, a title, week headings, wrapped table rows, page breaks, and `Missing` for each empty field in `EDD Record Row.missing` from `data-model.md`
- [X] T036 [US5] Add the CSV builder to `backend/app/jobs_record.py` and the CSV and PDF export routes from `contracts/api.md` to `backend/app/api/jobs.py`
- [X] T037 [US5] Add week selection and the export downloads in `frontend/src/components/JobsEddRecord.tsx`, with export URL helpers in `frontend/src/api.ts`

**Checkpoint**: Exports work for chosen weeks

---

## Phase 8: User Story 6 - Get an optional certification reminder (Priority: P2)

**Goal**: The user can turn on a certification reminder that puts a Calendar reminder with a myEDD link every 14 days, and turn it off again.

**Independent Test**: Leave the reminder off and confirm no certification reminder is created. Turn it on, confirm a reminder appears with a myEDD link, and confirm the app does not submit anything to EDD.

### Tests for User Story 6

- [X] T038 [P] [US6] Add pytest coverage in `backend/tests/test_jobs.py` for the reminder starting off, rejecting a missing or past first date, 26 Calendar Reminder events 14 days apart at 9:00 local time with a 1 hour reminder, the myEDD link in event notes and in the reminder email, replacing upcoming events when the date changes, and turning off removing events that have not started while keeping past ones, using `Certification Reminder.enabled`, `Certification Reminder.first_on`, `Certification Event Link.event_id`, and `Certification Event Link.occurs_on` from `data-model.md`
- [X] T039 [P] [US6] Add Vitest coverage in `frontend/tests/jobs.test.tsx` for the reminder control starting off, the first date prompt, upcoming dates shown after turning on, the myEDD link opening in a new tab, and turning off

### Implementation for User Story 6

- [X] T040 [US6] Implement certification setting and event link helpers in `backend/app/db.py`, using `Certification Reminder.enabled`, `Certification Reminder.first_on`, `Certification Event Link.event_id`, and `Certification Event Link.occurs_on` from `data-model.md`
- [X] T041 [US6] Add `GET` and `PUT /api/jobs/certification` in `backend/app/api/jobs.py`, creating and removing Calendar events with `db.save_event`, `sync_reminders`, and `db.delete_event`
- [X] T042 [US6] Add the `myEDD: https://myedd.edd.ca.gov/` line for certification events in `reminder_message` in `backend/app/emailer.py`
- [X] T043 [US6] Add certification client functions in `frontend/src/api.ts`, and the certification reminder control with the myEDD link in `frontend/src/components/JobsEddRecord.tsx`

**Checkpoint**: Certification reminders work and Jobs makes no request to EDD

---

## Phase 9: User Story 7 - See clear empty, loading, and error states (Priority: P3)

**Goal**: Each Jobs tab shows clear empty, loading, and error states and stays usable at 375px and 1440px.

**Independent Test**: Open each Jobs tab with no saved items, confirm each empty message, confirm a loading message appears before the content, and confirm a failed load or save shows an error.

### Tests for User Story 7

- [X] T044 [P] [US7] Add Vitest coverage in `frontend/tests/jobs.test.tsx` for the profile-required message, loading, each tab's empty message, and load, save, upload, and export errors

### Implementation for User Story 7

- [X] T045 [US7] Show the profile-required, loading, empty, and error states in `frontend/src/components/Jobs.tsx`, `frontend/src/components/JobsApplications.tsx`, `frontend/src/components/JobsResumes.tsx`, and `frontend/src/components/JobsEddRecord.tsx` with `frontend/src/components/shared/StatusMessage.tsx`
- [X] T046 [US7] Confirm the Jobs layout and states stay usable at 375px and 1440px in `frontend/src/styles.css`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Confirm the feature against tests, the quickstart, design rules, and secret rules

- [X] T047 Run the full pytest suite in `backend/tests/` and the full Vitest suite in `frontend/tests/`
- [X] T048 Run the validation steps in `specs/013-jobs-edd-record/quickstart.md`
- [X] T049 Confirm Jobs follows `docs/design/DESIGN.md`, meets WCAG AA contrast, reuses shared components, makes no request to EDD, contains no text suggesting EDD answers, and adds no secrets to code or git

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 2 (P1)**: Depends on User Story 1, because matching People appear on a saved application
- **User Story 3 (P1)**: Resume upload can start after Foundational. Recording a version on an application depends on User Story 1
- **User Story 4 (P1)**: Hand-entered activities can start after Foundational. Application rows depend on User Story 1 status history
- **User Story 5 (P2)**: Depends on User Story 4 rows
- **User Story 6 (P2)**: Can start after Foundational. Its control lives on the EDD record tab from User Story 4
- **User Story 7 (P3)**: Depends on the tabs built in User Stories 1, 3, and 4

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Storage and models before endpoints
- Endpoints before the page
- Story complete before moving to the next dependent story

### Parallel Opportunities

- Within each story, the pytest and Vitest test tasks marked [P] can run together
- T014, T015, and T016 can run in parallel
- T035 can be written alongside T036 once User Story 4 rows exist
- After User Story 1, User Stories 2, 3, and 4 can proceed in parallel if they coordinate edits to `backend/app/db.py`, `backend/app/api/jobs.py`, and `frontend/src/api.ts`
- User Story 6 backend tasks T040 through T042 can proceed alongside User Story 4

---

## Parallel Example: User Story 1

```bash
# Launch both User Story 1 test tasks together:
Task: "Add pytest coverage in backend/tests/test_jobs.py"
Task: "Add Vitest coverage in frontend/tests/jobs.test.tsx and frontend/tests/navigation.test.tsx"
```

## Parallel Example: User Story 5

```bash
# Write the PDF writer while the export tests are added:
Task: "Write the standard-library PDF writer in backend/app/jobs_pdf.py"
Task: "Add Vitest coverage in frontend/tests/jobs.test.tsx for export buttons"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Demo application tracking if ready

### Incremental Delivery

1. Complete Setup + Foundational
2. Add User Story 1 → Test independently → MVP
3. Add User Story 2 → Test People matching and follow-ups
4. Add User Story 3 → Test resume versions
5. Add User Story 4 → Test EDD weeks
6. Add User Story 5 → Test CSV and PDF exports
7. Add User Story 6 → Test certification reminders and email text
8. Add User Story 7 → Test empty, loading, and error states
9. Finish polish and quickstart validation

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Constrained fields are cited from `specs/013-jobs-edd-record/data-model.md`
