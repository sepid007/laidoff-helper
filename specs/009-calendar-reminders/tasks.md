# Tasks: Calendar Email Reminders

**Input**: Design documents from `/specs/009-calendar-reminders/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Automated tests are required by the constitution. Write the tests first and confirm they fail before implementation. Automated tests use a fake email sender and do not need a real API key.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

**Build order**: The plan asks for calendar, then test email, then reminders, then the minute job. Follow that order in the Implementation Strategy, even though Send test email belongs to User Story 3.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (for example, US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the existing project is ready and add the calendar and email setup this feature needs

- [X] T001 Confirm the existing backend and frontend still run locally, using `backend/app/main.py` and `frontend/src/App.tsx`
- [X] T002 [P] Add FullCalendar packages for month, week, and list views to `frontend/package.json`
- [X] T003 [P] Keep `.env` ignored by `.gitignore` and add an empty `RESEND_API_KEY` placeholder with no secret value to `.env.example`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared calendar storage that every user story depends on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Create calendar event and email reminder tables in `backend/app/db.py`, using `Calendar Event.id`, `Calendar Event.event_type`, `Calendar Event.title`, `Calendar Event.starts_at_utc`, `Calendar Event.time_zone`, `Calendar Event.notes`, `Calendar Event.contact_name`, `Calendar Event.contact_phone_or_link`, `Calendar Event.company`, `Calendar Event.role`, `Calendar Event.interviewer`, `Calendar Event.location_or_link`, `Email Reminder.id`, `Email Reminder.event_id`, `Email Reminder.offset`, `Email Reminder.send_at_utc`, `Email Reminder.status`, and `Email Reminder.sent_at` from `data-model.md`
- [X] T005 [P] Add calendar event and reminder request and response models in `backend/app/models.py`, using `Calendar Event.event_type`, `Calendar Event.title`, `Calendar Event.starts_at_utc`, `Calendar Event.time_zone`, `Calendar Event.notes`, `Calendar Event.contact_name`, `Calendar Event.contact_phone_or_link`, `Calendar Event.company`, `Calendar Event.role`, `Calendar Event.interviewer`, `Calendar Event.location_or_link`, and `Email Reminder.offset` from `data-model.md`

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Keep events on a calendar (Priority: P1) 🎯 MVP

**Goal**: The user opens Calendar from the nav bar, sees only that section, switches among month, week, and list views, and can create, edit, and delete events of each type.

**Independent Test**: Open Calendar, create one event of each type, switch among month, week, and list views, edit one event, and delete another. Confirm the remaining events keep their details.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T006 [P] [US1] Add backend tests for creating, reading, updating, and deleting events, including call and interview fields, in `backend/tests/test_events.py`
- [X] T007 [P] [US1] Add frontend tests for month, week, and list views, creating and editing each event type, delete confirmation, and an empty calendar in `frontend/tests/calendar.test.tsx`
- [X] T008 [P] [US1] Add a navigation test that Calendar shows only its own section in `frontend/tests/navigation.test.tsx`

### Implementation for User Story 1

- [X] T009 [US1] Save, update, load, and delete calendar events in `backend/app/db.py`, using `Calendar Event.id`, `Calendar Event.event_type`, `Calendar Event.title`, `Calendar Event.starts_at_utc`, `Calendar Event.time_zone`, `Calendar Event.notes`, `Calendar Event.contact_name`, `Calendar Event.contact_phone_or_link`, `Calendar Event.company`, `Calendar Event.role`, `Calendar Event.interviewer`, and `Calendar Event.location_or_link` from `data-model.md`
- [X] T010 [US1] Implement `GET /api/events`, `POST /api/events`, `PUT /api/events/{id}`, and `DELETE /api/events/{id}` in `backend/app/api/events.py`, converting the saved date and time to `Calendar Event.starts_at_utc` and keeping `Calendar Event.time_zone` from `data-model.md`, and cancel that event's reminders on delete using `Email Reminder.status` from `data-model.md`
- [X] T011 [US1] Register the events router in `backend/app/main.py`
- [X] T012 [P] [US1] Add calendar event client functions and types in `frontend/src/api.ts`
- [X] T013 [US1] Add Calendar after Journals in `frontend/src/components/NavBar.tsx`
- [X] T014 [US1] Show only the Calendar section for `#calendar` and keep every other section hidden in `frontend/src/App.tsx`
- [X] T015 [US1] Build Calendar with FullCalendar month, week, and list views, showing month view first, in `frontend/src/components/Calendar.tsx`
- [X] T016 [US1] Add create and edit forms for Reminder, Call, Interview, and Other events in `frontend/src/components/Calendar.tsx`, using `Calendar Event.event_type`, `Calendar Event.title`, `Calendar Event.time_zone`, `Calendar Event.notes`, `Calendar Event.contact_name`, `Calendar Event.contact_phone_or_link`, `Calendar Event.company`, `Calendar Event.role`, `Calendar Event.interviewer`, and `Calendar Event.location_or_link` from `data-model.md`
- [X] T017 [US1] Ask for confirmation before deleting an event, and keep the event when confirmation is canceled, in `frontend/src/components/Calendar.tsx`
- [X] T018 [US1] Style Calendar to follow `docs/design/DESIGN.md` at 375px and 1440px in `frontend/src/styles.css`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Receive email reminders (Priority: P1)

**Goal**: A new event starts with a reminder 1 hour before. The user can choose one or more reminder times. Reminders go only to the email address saved in Profile. The email shows the title, time with time zone, and event link, and leaves notes out.

**Independent Test**: Save an email address, create an event with the default reminder, make that reminder due, and confirm the reminder email is sent to that address with the title, time, time zone, and event link, and without the notes.

### Tests for User Story 2

- [X] T019 [P] [US2] Add backend tests that Profile saves `Profile Email Address.email` from `data-model.md` and treats that saved address as verified, in `backend/tests/test_profile.py`
- [X] T020 [P] [US2] Add backend tests for the default 1 hour reminder, chosen reminder times, sending only to the saved profile email, and reminder email content without notes, in `backend/tests/test_events.py`
- [X] T021 [P] [US2] Add frontend tests that Profile asks for an email address and keeps the saved address, in `frontend/tests/profile.test.tsx`
- [X] T022 [P] [US2] Add frontend tests that a new event defaults to a reminder 1 hour before and that the user can choose one or more reminder times, in `frontend/tests/calendar.test.tsx`

### Implementation for User Story 2

- [X] T023 [US2] Add and save the profile email column in `backend/app/db.py`, using `Profile Email Address.email` from `data-model.md`
- [X] T024 [US2] Accept and return `Profile Email Address.email` from `data-model.md` in `backend/app/models.py` and `backend/app/api/profile.py`
- [X] T025 [US2] Ask for an email address, save it with the profile, and treat the saved address as verified without a confirmation email, using `Profile Email Address.email` from `data-model.md`, in `frontend/src/components/ProfileForm.tsx` and `frontend/src/api.ts`
- [X] T026 [US2] Add a fake email sender for automated tests in `backend/tests/conftest.py`
- [X] T027 [US2] Read `RESEND_API_KEY` from the environment and send email only to `Profile Email Address.email` from `data-model.md`, in `backend/app/emailer.py`
- [X] T028 [US2] Store event reminders, default a new event to one reminder 1 hour before, and allow an event to keep no reminders, using `Email Reminder.event_id`, `Email Reminder.offset`, `Email Reminder.send_at_utc`, and `Email Reminder.status` from `data-model.md`, in `backend/app/db.py` and `backend/app/api/events.py`
- [X] T029 [US2] Let the user choose one or more reminders at the event time, 15 minutes before, 1 hour before, or 1 day before, using `Email Reminder.offset` from `data-model.md`, in `frontend/src/components/Calendar.tsx`
- [X] T030 [US2] Build each reminder email with the event title, the time using `Calendar Event.time_zone` from `data-model.md`, and a link to the event, and leave `Calendar Event.notes` from `data-model.md` out, in `backend/app/emailer.py`
- [X] T031 [US2] Send a due reminder through the fake-or-real email sender and tell the user to save a profile email when none is saved, in `backend/app/reminder_job.py` and `frontend/src/components/Calendar.tsx`

**Checkpoint**: At this point, User Stories 1 and 2 should both be functional. A due reminder can be sent, but the every-minute job is finished in User Story 3.

---

## Phase 5: User Story 3 - Keep reminders correct when events change (Priority: P1)

**Goal**: Editing an event reschedules its reminders. Deleting an event cancels them. The same reminder is never sent twice. A failed send is retried and shown. A missed reminder is sent late only if the event has not started. The user can send a test email. The local backend keeps sending reminders after the page is closed.

**Independent Test**: Edit an event and confirm its reminder moves with it. Delete another event and confirm its reminder is canceled. Cause a send to fail and confirm the failure is shown and retried. Send a test email.

### Tests for User Story 3

- [X] T032 [P] [US3] Add backend tests for rescheduling, canceling, never sending twice, retrying a failed send, late send only before the event starts, `POST /api/email/test`, and `GET /api/reminders/failed`, in `backend/tests/test_events.py`
- [X] T033 [P] [US3] Add frontend tests for Send test email, the missing-email message, and showing failed reminders, in `frontend/tests/calendar.test.tsx`

### Implementation for User Story 3

- [X] T034 [US3] Implement `POST /api/email/test` so it sends a test email only to `Profile Email Address.email` from `data-model.md`, returning 400 when no address is saved and 502 when sending fails, in `backend/app/api/events.py` and `backend/app/emailer.py`
- [X] T035 [US3] Add the Send test email button and show the result in `frontend/src/components/Calendar.tsx` and `frontend/src/api.ts`
- [X] T036 [US3] Reschedule reminders when an event is edited, updating `Email Reminder.send_at_utc` from `data-model.md`, in `backend/app/db.py` and `backend/app/api/events.py`
- [X] T037 [US3] Cancel an event's reminders when the event is deleted or a reminder is removed, using `Email Reminder.status` from `data-model.md`, in `backend/app/db.py`
- [X] T038 [US3] Run a reminder check every minute in the local backend, including after the page is closed, in `backend/app/reminder_job.py` and `backend/app/main.py`
- [X] T039 [US3] Send each due reminder only once, record `Email Reminder.sent_at` from `data-model.md`, and keep a sent reminder from being sent again, using `Email Reminder.status` from `data-model.md`, in `backend/app/reminder_job.py`
- [X] T040 [US3] Retry a failed send, keep the reminder failed until it succeeds, and use `Email Reminder.status` from `data-model.md`, in `backend/app/reminder_job.py`
- [X] T041 [US3] Send a missed reminder late only if the event has not started, using `Calendar Event.starts_at_utc` and `Email Reminder.send_at_utc` from `data-model.md`, in `backend/app/reminder_job.py`
- [X] T042 [US3] Implement `GET /api/reminders/failed` in `backend/app/api/events.py`
- [X] T043 [US3] Show failed reminders in `frontend/src/components/Calendar.tsx` and load them from `frontend/src/api.ts`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Confirm the feature, existing sections, tests, and secret handling together

- [X] T044 Run the backend tests in `backend/tests/test_profile.py` and `backend/tests/test_events.py`
- [X] T045 [P] Run the frontend tests in `frontend/tests/calendar.test.tsx`, `frontend/tests/profile.test.tsx`, and `frontend/tests/navigation.test.tsx`
- [X] T046 Keep Profile, Termination files, First-week checklist, and Journals showing only their own sections in `frontend/tests/navigation.test.tsx`
- [X] T047 Confirm `RESEND_API_KEY` is absent from source, tests, and git history, and that `.env` remains ignored by `.gitignore`
- [X] T048 Validate the Calendar reminder flow in `specs/009-calendar-reminders/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - Follow the plan build order below rather than finishing every User Story 2 task before any User Story 3 task
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Depends on User Story 1 events, and on a saved profile email before a reminder can be sent
- **User Story 3 (P1)**: Depends on User Story 1 events and User Story 2 reminders. Send test email can be built after the profile email exists and before reminder sending

### Build Order

1. Complete Setup, Foundational, and User Story 1 calendar tasks T001-T018
2. Complete profile email and email-sender tasks T019, T021, and T023-T027
3. Complete Send test email tasks T032-T035
4. Complete the remaining User Story 2 reminder tasks T020, T022, and T028-T031
5. Complete the remaining User Story 3 tasks T036-T043
6. Complete Polish tasks T044-T048

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Calendar UI tasks that edit `frontend/src/components/Calendar.tsx` stay sequential

### Parallel Opportunities

- T002 and T003 can run in parallel after T001
- T004 and T005 can run in parallel because they use different files
- User Story 1 tests T006, T007, and T008 can run in parallel
- T012 can run in parallel with backend User Story 1 tasks T009-T011
- User Story 2 tests T019, T020, T021, and T022 can run in parallel once their story work starts
- User Story 3 tests T032 and T033 can run in parallel
- T044 and T045 can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together:
Task: "Add backend tests for creating, reading, updating, and deleting events, including call and interview fields, in backend/tests/test_events.py"
Task: "Add frontend tests for month, week, and list views, creating and editing each event type, delete confirmation, and an empty calendar in frontend/tests/calendar.test.tsx"
Task: "Add a navigation test that Calendar shows only its own section in frontend/tests/navigation.test.tsx"

# After the backend event API exists, the frontend client can be added in parallel with nav wiring only if those files stay separate:
Task: "Add calendar event client functions and types in frontend/src/api.ts"
```

---

## Parallel Example: User Story 2

```bash
# Launch all tests for User Story 2 together:
Task: "Add backend tests that Profile saves Profile Email Address.email from data-model.md and treats that saved address as verified, in backend/tests/test_profile.py"
Task: "Add backend tests for the default 1 hour reminder, chosen reminder times, sending only to the saved profile email, and reminder email content without notes, in backend/tests/test_events.py"
Task: "Add frontend tests that Profile asks for an email address and keeps the saved address, in frontend/tests/profile.test.tsx"
Task: "Add frontend tests that a new event defaults to a reminder 1 hour before and that the user can choose one or more reminder times, in frontend/tests/calendar.test.tsx"
```

---

## Parallel Example: User Story 3

```bash
# Launch all tests for User Story 3 together:
Task: "Add backend tests for rescheduling, canceling, never sending twice, retrying a failed send, late send only before the event starts, POST /api/email/test, and GET /api/reminders/failed, in backend/tests/test_events.py"
Task: "Add frontend tests for Send test email, the missing-email message, and showing failed reminders, in frontend/tests/calendar.test.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. Stop and validate User Story 1 independently

### Incremental Delivery

1. Complete Setup and Foundational
2. Add User Story 1 calendar and validate it
3. Add the profile email, then Send test email
4. Add User Story 2 reminders and validate sending to the saved address
5. Add the minute job and the remaining User Story 3 reminder rules
6. Run Polish and the quickstart

### Build Order From The Plan

1. Calendar: T001-T018
2. Test email, after the profile email and sender exist: T019, T021, T023-T027, then T032-T035
3. Reminders: T020, T022, T028-T031
4. Minute job and reminder corrections: T036-T043

---

## Notes

- [P] tasks use different files and have no unfinished dependencies
- [Story] label maps a task to its user story
- Keep `RESEND_API_KEY` in `.env` and out of code, tests, and git
- Automated tests use the fake email sender
- Do not add Google sync, repeating events, or invitations
- Reminder choices stay at the event time, 15 minutes before, 1 hour before, and 1 day before
