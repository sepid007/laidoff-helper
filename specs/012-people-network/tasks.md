# Tasks: People Network

**Input**: Design documents from `/specs/012-people-network/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Automated tests are required by the constitution and by the independent tests in the spec. Write the tests first and confirm they fail before implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (for example, US1, US2)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm People uses the existing local app and adds no new dependency

- [X] T001 Confirm People needs no new package in `backend/requirements.txt` or `frontend/package.json`, and keep secrets out of those files

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared People storage, models, profile gate, and exclusive navigation that every story depends on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Create People SQLite tables and profile-gated helpers in `backend/app/db.py`, using `Person.id`, `Person.name`, `Person.email`, `Person.phone`, `Person.company`, `Person.how_known`, `Person.notes`, `Person.created_at`, `Person.updated_at`, `Contact Entry.id`, `Contact Entry.person_id`, `Contact Entry.contacted_on`, `Contact Entry.how`, `Contact Entry.result`, `Contact Entry.notes`, `Contact Entry.follow_up_requested`, `Contact Entry.created_at`, `Contact Entry.updated_at`, `Follow-up.id`, `Follow-up.person_id`, `Follow-up.contact_id`, `Follow-up.follow_up_on`, `Follow-up.status`, `Follow-up.event_id`, `Follow-up.created_at`, and `Follow-up.updated_at` from `data-model.md`
- [X] T003 Add People request and response models in `backend/app/models.py`, using the same `data-model.md` fields cited in T002, plus `Calendar Follow-up.event id`, `Calendar Follow-up.event type`, `Calendar Follow-up.title`, `Calendar Follow-up.date`, `Calendar Follow-up.time`, `Calendar Follow-up.time zone`, `Calendar Follow-up.reminders`, `List values.last contacted`, `List values.how`, `List values.result`, and `List values.next follow-up` from `data-model.md`
- [X] T004 Add the profile-gated People router in `backend/app/api/people.py` and register it in `backend/app/main.py`
- [X] T005 Add the People link after Money in `frontend/src/components/NavBar.tsx` and show only the People section for `#people` in `frontend/src/App.tsx`

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Keep a network of people (Priority: P1) 🎯 MVP

**Goal**: The user opens People, adds, edits, and deletes a person, is blocked when an email or phone already exists, and can open a saved email or phone in the matching app.

**Independent Test**: Add a person with a name and optional details, edit those details, try to save another person with the same email or phone and confirm the warning and that the second person is not saved, then delete the first person after confirming. Confirm a canceled delete keeps the person.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T006 [P] [US1] Add pytest coverage in `backend/tests/test_people.py` for saving and editing a person, rejecting a blank name, blocking a duplicate email or phone, ignoring an empty email or phone, allowing a person to keep their own email or phone, and deleting a person with confirmation left to the page, using `Person.name`, `Person.email`, `Person.phone`, `Person.company`, `Person.how_known`, and `Person.notes` from `data-model.md`
- [X] T007 [P] [US1] Add Vitest coverage in `frontend/tests/people.test.tsx` and `frontend/tests/navigation.test.tsx` for exclusive People navigation, adding and editing a person, the duplicate warning, delete confirmation, and email and phone links

### Implementation for User Story 1

- [X] T008 [US1] Implement person save, edit, duplicate blocking, and delete in `backend/app/db.py` and `backend/app/api/people.py`, using `Person.id`, `Person.name`, `Person.email`, `Person.phone`, `Person.company`, `Person.how_known`, `Person.notes`, `Person.created_at`, and `Person.updated_at` from `data-model.md`
- [X] T009 [US1] Add People API client functions for listing, saving, editing, and deleting a person in `frontend/src/api.ts`
- [X] T010 [US1] Build the person form, duplicate warning, delete confirmation, and email and phone links in `frontend/src/components/People.tsx`, reusing `frontend/src/components/shared/Panel.tsx`, `frontend/src/components/shared/Field.tsx`, `frontend/src/components/shared/Button.tsx`, and `frontend/src/components/shared/StatusMessage.tsx`
- [X] T011 [US1] Style the People person form so it stays usable at 375px and 1440px in `frontend/src/styles.css`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Log contacts and review history (Priority: P1)

**Goal**: The user logs contacts for a person, sees history newest first, and can edit or delete any saved contact.

**Independent Test**: Log two contacts for one person on different dates, and confirm both entries remain, newest first, with their own date, how, result, and notes. Confirm a follow-up date before today is rejected. Edit one contact and confirm its follow-up stays unchanged. Delete the other contact and confirm its follow-up and Calendar reminder are removed.

### Tests for User Story 2

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T012 [P] [US2] Add pytest coverage in `backend/tests/test_people.py` for logging a contact, requiring How and Result, defaulting Follow up to No, rejecting a future contact date, rejecting a follow-up date before today, counting quick choices from the contact date, keeping older contacts, newest-first history, editing only the contact, and deleting a contact with its follow-up, using `Contact Entry.person_id`, `Contact Entry.contacted_on`, `Contact Entry.how`, `Contact Entry.result`, `Contact Entry.notes`, `Contact Entry.follow_up_requested`, `Contact Entry.created_at`, `Follow-up.contact_id`, `Follow-up.follow_up_on`, and `Follow-up.status` from `data-model.md`
- [X] T013 [P] [US2] Add Vitest coverage in `frontend/tests/people.test.tsx` for Log contact defaults, required How and Result, newest-first history, contact edit, and contact delete

### Implementation for User Story 2

- [X] T014 [US2] Implement contact log, edit, delete, and newest-first history in `backend/app/db.py` and `backend/app/api/people.py`, using `Contact Entry.id`, `Contact Entry.person_id`, `Contact Entry.contacted_on`, `Contact Entry.how`, `Contact Entry.result`, `Contact Entry.notes`, `Contact Entry.follow_up_requested`, `Contact Entry.created_at`, and `Contact Entry.updated_at` from `data-model.md`
- [X] T015 [US2] Add contact API client functions in `frontend/src/api.ts`
- [X] T016 [US2] Build Log contact, history, contact edit, and contact delete in `frontend/src/components/People.tsx`

**Checkpoint**: At this point, User Stories 1 and 2 should both work independently

---

## Phase 5: User Story 3 - Find who to contact next (Priority: P1)

**Goal**: The main list shows each person's latest contact and next follow-up, and the user can search, sort by follow-up date, and open the tabs.

**Independent Test**: Save people in each tab state, search by part of a name and part of a company, sort by follow-up date, and confirm each tab shows only the matching people.

### Tests for User Story 3

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T017 [P] [US3] Add pytest coverage in `backend/tests/test_people.py` for list fields, name and company search, follow-up sort, and the All, Follow up today, Overdue, and Not contacted yet tabs, using `List values.last contacted`, `List values.how`, `List values.result`, `List values.next follow-up`, `Person.name`, `Person.company`, `Contact Entry.contacted_on`, `Contact Entry.how`, `Contact Entry.result`, `Follow-up.follow_up_on`, and `Follow-up.status` from `data-model.md`
- [X] T018 [P] [US3] Add Vitest coverage in `frontend/tests/people.test.tsx` for list columns, search, follow-up sort, and the four tabs

### Implementation for User Story 3

- [X] T019 [US3] Return derived list values, search, tab filters, and follow-up sort from `GET /api/people` in `backend/app/api/people.py`, using `List values.last contacted`, `List values.how`, `List values.result`, and `List values.next follow-up` from `data-model.md`
- [X] T020 [US3] Add list query parameters to the People client in `frontend/src/api.ts`
- [X] T021 [US3] Build the People list, search, sort, and tabs in `frontend/src/components/People.tsx`
- [X] T022 [US3] Style the People list so it stays usable at 375px and 1440px in `frontend/src/styles.css`

**Checkpoint**: User Stories 1 through 3 should work together for the main list

---

## Phase 6: User Story 4 - Keep one open follow-up and see it on the calendar (Priority: P1)

**Goal**: Each person has only one open follow-up. Open follow-ups appear on Calendar, use its email reminders, and stay in sync when the user marks them done, moves them, or edits or deletes them on Calendar.

**Independent Test**: Log a contact with a follow-up, confirm it appears on Calendar, log another contact for the same person, and confirm the earlier follow-up is closed and only one open follow-up remains. Mark a follow-up done and confirm it leaves the Calendar.

### Tests for User Story 4

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T023 [P] [US4] Add pytest coverage in `backend/tests/test_people.py` for one open follow-up, closing the previous follow-up when a new contact is logged, marking a follow-up done, moving a follow-up date, creating the Calendar reminder event, changing reminder times, rejecting a Calendar date before today, and closing a follow-up when its Calendar event is deleted, using `Follow-up.person_id`, `Follow-up.contact_id`, `Follow-up.follow_up_on`, `Follow-up.status`, `Follow-up.event_id`, `Calendar Follow-up.event id`, `Calendar Follow-up.event type`, `Calendar Follow-up.title`, `Calendar Follow-up.date`, `Calendar Follow-up.time`, `Calendar Follow-up.time zone`, and `Calendar Follow-up.reminders` from `data-model.md`
- [X] T024 [P] [US4] Add Vitest coverage in `frontend/tests/people.test.tsx` and `frontend/tests/calendar.test.tsx` for follow-up done, move date, Calendar display, reminder changes, and Calendar delete confirmation

### Implementation for User Story 4

- [X] T025 [US4] Create, close, complete, and move follow-ups in `backend/app/db.py` and `backend/app/api/people.py`, using `Follow-up.id`, `Follow-up.person_id`, `Follow-up.contact_id`, `Follow-up.follow_up_on`, `Follow-up.status`, `Follow-up.event_id`, `Follow-up.created_at`, and `Follow-up.updated_at` from `data-model.md`
- [X] T026 [US4] Create and update the linked Calendar reminder event and its reminders from People follow-up changes, using `Calendar Follow-up.event id`, `Calendar Follow-up.event type`, `Calendar Follow-up.title`, `Calendar Follow-up.date`, `Calendar Follow-up.time`, `Calendar Follow-up.time zone`, and `Calendar Follow-up.reminders` from `data-model.md`, in `backend/app/db.py` and `backend/app/api/people.py`
- [X] T027 [US4] Update `backend/app/api/events.py` so editing or deleting a linked follow-up event updates or closes the People follow-up, and rejects a follow-up date before today
- [X] T028 [US4] Add follow-up API client functions in `frontend/src/api.ts`
- [X] T029 [US4] Build mark done and move date in `frontend/src/components/People.tsx`, and keep follow-up events editable on `frontend/src/components/Calendar.tsx`

**Checkpoint**: User Stories 1 through 4 should keep follow-ups and Calendar in sync

---

## Phase 7: User Story 5 - See clear empty, loading, and error states (Priority: P2)

**Goal**: People shows empty, loading, and error states and stays usable at 375px and 1440px.

**Independent Test**: Open People with no people saved, search for a name that is not saved, and confirm each empty message. Confirm a loading message appears before the list, and that a failed load or save shows an error.

### Tests for User Story 5

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T030 [P] [US5] Add Vitest coverage in `frontend/tests/people.test.tsx` for the empty People list, an empty search or tab, the loading state, and a load or save error

### Implementation for User Story 5

- [X] T031 [US5] Show empty, loading, and error states in `frontend/src/components/People.tsx` with `frontend/src/components/shared/StatusMessage.tsx`
- [X] T032 [US5] Confirm People layout and states stay usable at 375px and 1440px in `frontend/src/styles.css`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Confirm the feature against the quickstart, tests, design rules, and secret rules

- [X] T033 Run pytest for `backend/tests/test_people.py` and Vitest for `frontend/tests/people.test.tsx` and `frontend/tests/navigation.test.tsx`
- [X] T034 Run the validation steps in `specs/012-people-network/quickstart.md`
- [X] T035 Confirm People follows `docs/design/DESIGN.md`, meets WCAG AA contrast, reuses shared components, and adds no secrets to code or git

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Depends on User Story 1, because a contact belongs to a saved person
- **User Story 3 (P1)**: Depends on User Story 1 for the list. Follow up today and Overdue need User Story 4 follow-ups, and last contacted needs User Story 2 contacts
- **User Story 4 (P1)**: Depends on User Story 2, because a follow-up is created from a logged contact
- **User Story 5 (P2)**: Depends on User Story 1 for the People page, and on User Story 3 for empty search and tab messages

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Storage and models before endpoints
- Endpoints before the page
- Story complete before moving to the next dependent story

### Parallel Opportunities

- T006 and T007 can run in parallel
- T012 and T013 can run in parallel
- T017 and T018 can run in parallel
- T023 and T024 can run in parallel
- After User Story 2, User Story 4 backend work can proceed while User Story 3 list display is built from saved people

---

## Parallel Example: User Story 1

```bash
# Launch both User Story 1 test tasks together:
Task: "Add pytest coverage in backend/tests/test_people.py"
Task: "Add Vitest coverage in frontend/tests/people.test.tsx and frontend/tests/navigation.test.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Demo the People network list if ready

### Incremental Delivery

1. Complete Setup + Foundational
2. Add User Story 1 → Test independently → MVP
3. Add User Story 2 → Test contact history independently
4. Add User Story 4 → Test follow-ups and Calendar
5. Add User Story 3 → Test search, sort, and tabs against saved contacts and follow-ups
6. Add User Story 5 → Test empty, loading, and error states
7. Finish polish and quickstart validation

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Constrained fields are cited from `specs/012-people-network/data-model.md`
