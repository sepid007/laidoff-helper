# Tasks: Daily Journal Entries

**Input**: Design documents from `/specs/007-daily-journal-entries/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Automated tests are required by the constitution. Write the tests first and confirm they fail before implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (for example, US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the existing project is ready for this feature

- [X] T001 Confirm the existing backend and frontend still run locally, using `backend/app/api/journals.py` and `frontend/src/components/Journals.tsx`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core journal storage that every user story depends on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Confirm existing journal records keep `Journal Entry.entry_date` from `data-model.md` in `backend/app/db.py`
- [X] T003 Add the delete operation for one journal entry in `backend/app/db.py`

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Write one entry for each day (Priority: P1) 🎯 MVP

**Goal**: Each local calendar day has its own entry, and writing saves automatically.

**Independent Test**: Write an entry today, leave and return on the same day, then open Journals on the next local day. Today's entry is kept, and the next day starts blank.

### Tests for User Story 1

- [X] T004 [P] [US1] Add backend tests for saving one entry per local date and keeping earlier entries in `backend/tests/test_journals.py`
- [X] T005 [P] [US1] Add frontend tests for today's blank entry, same-day return, automatic saving, and the midnight rule in `frontend/tests/journals.test.tsx`

### Implementation for User Story 1

- [X] T006 [US1] Accept the user's local today on save and keep `Journal Entry.entry_date`, `Journal Entry.body`, `Journal Entry.word_count`, and `Journal Entry.updated_at` from `data-model.md` in `backend/app/api/journals.py` and `backend/app/models.py`
- [X] T007 [US1] Send the user's local today with a save, and allow a keepalive save when the page closes, in `frontend/src/api.ts`
- [X] T008 [US1] Show today's local entry and save writing automatically, including when switching sections, refreshing, or closing the page, in `frontend/src/components/Journals.tsx`
- [X] T009 [US1] Keep the open entry on the day it was started if midnight passes, and show the new day's entry the next time Journals is opened, in `frontend/src/components/Journals.tsx`
- [X] T010 [US1] Tell Journals when that section is opened again so the new day's entry can be shown, in `frontend/src/App.tsx`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Revisit, update, and delete earlier entries (Priority: P1)

**Goal**: Earlier entries can be opened, updated, and deleted. Previous days can receive a new entry. Future dates cannot be used.

**Independent Test**: Open a past date from the list, change its text, confirm the change is kept, then delete that entry and confirm it is gone while other days remain.

### Tests for User Story 2

- [X] T011 [P] [US2] Add backend tests for updating, deleting, blank-text deletion, and refusing future dates in `backend/tests/test_journals.py`
- [X] T012 [P] [US2] Add frontend tests for the past-dates list, confirmed deletion, clearing all text, and refused future dates in `frontend/tests/journals.test.tsx`

### Implementation for User Story 2

- [X] T013 [US2] Delete one entry and treat blank text as deletion, using `Journal Entry.body` from `data-model.md`, in `backend/app/api/journals.py`
- [X] T014 [US2] Refuse a new or updated entry dated after the user's local today, using `Journal Entry.entry_date` from `data-model.md`, in `backend/app/api/journals.py`
- [X] T015 [US2] Add the delete request to the frontend client in `frontend/src/api.ts`
- [X] T016 [US2] Let the user open past dates, add an entry for a previous day, delete an entry after confirmation, and clear all text to delete that day, in `frontend/src/components/Journals.tsx`
- [X] T017 [US2] Keep the past-dates list and delete control usable at 375px and 1440px in `frontend/src/styles.css`

**Checkpoint**: At this point, User Stories 1 and 2 should both be functional and independently testable

---

## Phase 5: User Story 3 - Keep existing journal text (Priority: P1)

**Goal**: Existing journal text is kept and assigned to a calendar date.

**Independent Test**: Have existing journal text before this change, open Journals afterward, and confirm that text is still present under its assigned date.

### Tests for User Story 3

- [X] T018 [P] [US3] Add backend tests that existing journal text stays under its stored date in `backend/tests/test_journals.py`
- [X] T019 [P] [US3] Add frontend tests that existing journal text remains visible on its assigned date in `frontend/tests/journals.test.tsx`

### Implementation for User Story 3

- [X] T020 [US3] Keep existing entries and assign any missing or invalid date from the last save, using `Journal Entry.entry_date` and `Journal Entry.updated_at` from `data-model.md`, in `backend/app/db.py` and `backend/app/api/journals.py`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T021 [P] Keep loading, empty, and error states in the Journals section in `frontend/src/components/Journals.tsx`
- [X] T022 Confirm each nav link shows only its own section in `frontend/tests/navigation.test.tsx`
- [X] T023 Run the backend and frontend tests and follow `specs/007-daily-journal-entries/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup
- **User Stories (Phase 3+)**: Depend on Foundational
- **Polish (Final Phase)**: Depends on the user stories

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational
- **User Story 2 (P1)**: Can start after Foundational and uses the daily-entry behavior from User Story 1
- **User Story 3 (P1)**: Can start after Foundational

### Within Each User Story

- Tests are written before implementation
- Backend changes come before the matching frontend behavior

### Parallel Opportunities

- T004 and T005 can run in parallel
- T011 and T012 can run in parallel
- T018 and T019 can run in parallel

---

## Parallel Example: User Story 1

```bash
Task: "Add backend tests for saving one entry per local date and keeping earlier entries in backend/tests/test_journals.py"
Task: "Add frontend tests for today's blank entry, same-day return, automatic saving, and the midnight rule in frontend/tests/journals.test.tsx"
```

## Parallel Example: User Story 2

```bash
Task: "Add backend tests for updating, deleting, blank-text deletion, and refusing future dates in backend/tests/test_journals.py"
Task: "Add frontend tests for the past-dates list, confirmed deletion, clearing all text, and refused future dates in frontend/tests/journals.test.tsx"
```

## Parallel Example: User Story 3

```bash
Task: "Add backend tests that existing journal text stays under its stored date in backend/tests/test_journals.py"
Task: "Add frontend tests that existing journal text remains visible on its assigned date in frontend/tests/journals.test.tsx"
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
2. Add User Story 1 and validate it
3. Add User Story 2 and validate it
4. Add User Story 3 and validate it

---

## Notes

- [P] tasks use different files and have no unfinished dependencies
- [Story] label maps a task to its user story
- Keep the existing journal password protection and the 1,000-word limit
