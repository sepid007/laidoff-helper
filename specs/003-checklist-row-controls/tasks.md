# Tasks: Checklist Row Controls

**Input**: Design documents from `/specs/003-checklist-row-controls/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Included because the constitution requires automated tests for every feature. Write each story's tests before its implementation and confirm they fail first.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/app/` and `backend/tests/`
- **Frontend**: `frontend/src/` and `frontend/tests/`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the existing local project is ready. No new project or dependency is created.

- [X] T001 Confirm the existing Python 3.12 environment and frontend dependencies are installed, and that `backend/requirements.txt` and `frontend/package.json` need no new packages
- [X] T002 [P] Run the current backend tests with `pytest backend/tests` and the current frontend tests with `npx vitest run` from `frontend/` so later checklist changes have a known baseline

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared checklist task payload and notes storage used by the row-control stories

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Add backend tests in `backend/tests/test_checklist.py` that checklist responses include `updated_at` and an empty `notes` list for existing and newly created tasks
- [X] T004 Add `updated_at` and `notes` to `TaskOut` in `backend/app/models.py`, using Checklist Task.updated_at and Task Note.id, Task Note.body, and Task Note.created_at from `data-model.md`
- [X] T005 Create `checklist_task_notes` in `backend/app/db.py` during `init_db` and return Checklist Task.updated_at with notes attached through Task Note.task_id from `data-model.md`
- [X] T006 [P] Extend `ChecklistTask` in `frontend/src/api.ts` with `updated_at` and `notes` matching Checklist Task.updated_at and Task Note.body from `data-model.md`
- [X] T007 Update checklist test fixtures in `frontend/tests/checklist.test.tsx` so mocked tasks include `updated_at` and `notes`

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Remove a newly added row (Priority: P1) 🎯 MVP

**Goal**: Every newly added custom row has a red Remove button. Default rows still have none.

**Independent Test**: Add a task to the datatable and confirm that row shows a red Remove button, then use it on a task that is not done and confirm the row disappears.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T008 [P] [US1] Add a frontend test in `frontend/tests/checklist.test.tsx` that a newly added custom row has a Remove button with the danger style and default rows have no Remove button
- [X] T009 [P] [US1] Keep backend coverage in `backend/tests/test_checklist.py` that a custom task can be removed and a default task cannot

### Implementation for User Story 1

- [X] T010 [US1] Mark the custom-row Remove button in `frontend/src/components/Checklist.tsx` with a danger class, using Checklist Task.origin from `data-model.md` to decide which rows show it
- [X] T011 [P] [US1] Style the danger Remove button red with white text in `frontend/src/styles.css`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Protect a done task (Priority: P1)

**Goal**: A done task cannot be changed to in progress or removed. The restriction message appears above the datatable in a visible color.

**Independent Test**: Mark a newly added task done, try to set it to in progress, and try to remove it. Confirm the task stays done, remains in the datatable, and a visible message appears at the top of the checklist.

### Tests for User Story 2

- [X] T012 [P] [US2] Add backend tests in `backend/tests/test_checklist.py` that reject done-to-in-progress and removal of a done custom task, allow done-to-not-started, and leave `updated_at` unchanged after a refusal
- [X] T013 [P] [US2] Add frontend tests in `frontend/tests/checklist.test.tsx` that blocked attempts show a restriction message above the datatable and keep the done row unchanged

### Implementation for User Story 2

- [X] T014 [US2] Refuse done-to-in-progress in `update_task_status` and removal of a done custom task in `delete_task` in `backend/app/db.py`, following Checklist Task.status, Checklist Task.origin, Checklist Task.title, and Checklist Task.updated_at from `data-model.md`
- [X] T015 [US2] Return the restriction errors from `PATCH /api/checklist/tasks/{id}` and `DELETE /api/checklist/tasks/{id}` in `backend/app/api/checklist.py` as described in `contracts/api.md`
- [X] T016 [US2] Move checklist feedback above the datatable in `frontend/src/components/Checklist.tsx` and block done-to-in-progress and removal of a done task while leaving those controls clickable
- [X] T017 [P] [US2] Add a high-contrast restriction message style in `frontend/src/styles.css` with dark red text, a pale amber background, and a visible border

**Checkpoint**: At this point, User Stories 1 and 2 should both work

---

## Phase 5: User Story 3 - See when a row last changed (Priority: P2)

**Goal**: Show the date each task row was last changed.

**Independent Test**: Add a task, change its status, and confirm the row shows the date of that latest saved change.

### Tests for User Story 3

- [X] T018 [P] [US3] Add a backend test in `backend/tests/test_checklist.py` that creating a task and changing its status set `updated_at`
- [X] T019 [P] [US3] Add a frontend test in `frontend/tests/checklist.test.tsx` for the Last changed column and its local calendar date

### Implementation for User Story 3

- [X] T020 [US3] Ensure create and status updates in `backend/app/db.py` write Checklist Task.updated_at from `data-model.md`
- [X] T021 [US3] Add the Last changed column to the datatable in `frontend/src/components/Checklist.tsx`, displaying the local calendar date of Checklist Task.updated_at from `data-model.md`
- [X] T022 [P] [US3] Keep the Last changed column readable in `frontend/src/styles.css`

**Checkpoint**: At this point, User Stories 1 through 3 should work

---

## Phase 6: User Story 4 - Append notes to a task (Priority: P2)

**Goal**: Add a notes column where each new note is appended after earlier notes.

**Independent Test**: Add one note to a task, add a second note, and confirm both notes remain on that row in the order they were added.

### Tests for User Story 4

- [X] T023 [P] [US4] Add backend tests in `backend/tests/test_checklist.py` for appending notes in order, rejecting a blank note, refreshing `updated_at`, allowing notes on a done task, and deleting notes with a removed custom task
- [X] T024 [P] [US4] Add frontend tests in `frontend/tests/checklist.test.tsx` for the Notes column, appending with Enter and Add note, clearing the input after success, rejecting a blank note, and keeping the typed note after a failure

### Implementation for User Story 4

- [X] T025 [US4] Add `NoteCreate` in `backend/app/models.py` for Task Note.body from `data-model.md`
- [X] T026 [US4] Implement note append and note cleanup on task delete in `backend/app/db.py`, using Task Note.id, Task Note.task_id, Task Note.body, Task Note.created_at, Checklist Task.id, and Checklist Task.updated_at from `data-model.md`
- [X] T027 [US4] Add `POST /api/checklist/tasks/{id}/notes` in `backend/app/api/checklist.py` as described in `contracts/api.md`
- [X] T028 [P] [US4] Add `appendNote` in `frontend/src/api.ts` for the notes endpoint in `contracts/api.md`
- [X] T029 [US4] Add the Notes column to `frontend/src/components/Checklist.tsx`, listing saved notes oldest first and appending a new note with Enter or Add note
- [X] T030 [P] [US4] Style the notes list and note entry in `frontend/src/styles.css`

**Checkpoint**: All user stories should now be functional

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Confirm the whole feature and that profile and file behavior still work

- [X] T031 Run `pytest backend/tests` and `npx vitest run` from `frontend/`, and fix any remaining checklist, profile, or file test failures in `backend/tests/` and `frontend/tests/`
- [X] T032 Restart the backend so the notes table in `backend/app/db.py` is created, then validate the scenarios in `specs/003-checklist-row-controls/quickstart.md` at `http://127.0.0.1:5173`
- [X] T033 [P] Confirm no new dependency, secret, or tracked local data was introduced by checking `backend/requirements.txt`, `frontend/package.json`, and `.gitignore`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2).
- **User Story 2 (P1)**: Depends on User Story 1 because the done-task removal rule applies to the Remove button.
- **User Story 3 (P2)**: Can start after Foundational (Phase 2).
- **User Story 4 (P2)**: Can start after Foundational (Phase 2). Column order should match User Story 3 if both are present.

```text
Foundational -> US1 -> US2
             -> US3
             -> US4
US2 + US3 + US4 -> Polish
```

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Models before storage, storage before endpoints, endpoints before frontend use
- Story complete before moving to the next story that depends on it

### Parallel Opportunities

- T006 can run in parallel with backend foundational work
- Backend and frontend tests inside one story can run in parallel
- Style tasks can run in parallel with component work in the same story
- User Story 3 and User Story 4 backend work can proceed alongside User Story 1, but changes to `frontend/src/components/Checklist.tsx` stay sequential

---

## Parallel Example: User Story 1

```bash
Task: "T008 Add a frontend test in frontend/tests/checklist.test.tsx"
Task: "T009 Keep backend coverage in backend/tests/test_checklist.py"
Task: "T010 Mark the custom-row Remove button in frontend/src/components/Checklist.tsx"
Task: "T011 Style the danger Remove button in frontend/src/styles.css"
```

## Parallel Example: User Story 2

```bash
Task: "T012 Add backend tests in backend/tests/test_checklist.py"
Task: "T013 Add frontend tests in frontend/tests/checklist.test.tsx"
Task: "T016 Move checklist feedback in frontend/src/components/Checklist.tsx"
Task: "T017 Add a high-contrast restriction message style in frontend/src/styles.css"
```

## Parallel Example: User Story 3

```bash
Task: "T018 Add a backend test in backend/tests/test_checklist.py"
Task: "T019 Add a frontend test in frontend/tests/checklist.test.tsx"
Task: "T021 Add the Last changed column in frontend/src/components/Checklist.tsx"
Task: "T022 Keep the Last changed column readable in frontend/src/styles.css"
```

## Parallel Example: User Story 4

```bash
Task: "T023 Add backend tests in backend/tests/test_checklist.py"
Task: "T024 Add frontend tests in frontend/tests/checklist.test.tsx"
Task: "T028 Add appendNote in frontend/src/api.ts"
Task: "T030 Style the notes list in frontend/src/styles.css"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Continue to User Story 2, which is also P1

### Incremental Delivery

1. Complete Setup + Foundational → shared task payload and notes storage ready
2. Add User Story 1 → red Remove button (MVP)
3. Add User Story 2 → done-task restrictions
4. Add User Story 3 → last-changed column
5. Add User Story 4 → appended notes
6. Polish → full test run and quickstart validation

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. After that, backend work for independent stories can split
3. Frontend changes to `Checklist.tsx` stay sequential

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Verify tests fail before implementing
- Do not add a new library
- Default tasks do not get a Remove button
