# Tasks: Checklist Datagrid

**Input**: Design documents from `/specs/002-checklist-datagrid/`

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

**Purpose**: Shared status values and migration that every checklist story depends on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Add backend tests in `backend/tests/test_checklist.py` for migrating stored `not_done` to `not_started`, keeping `done`, and seeding new default tasks as `not_started`
- [X] T004 Update `TaskPatch.status` in `backend/app/models.py` to accept only the values defined for Checklist Task.status in `data-model.md`
- [X] T005 Migrate existing rows in `backend/app/db.py` during `init_db` and seed default tasks using Checklist Task.status from `data-model.md`, preserving Checklist Task.id, Checklist Task.origin, Checklist Task.created_at, and Checklist Task.updated_at from `data-model.md`
- [X] T006 [P] Update the `ChecklistTask` status union and `patchTask` status argument in `frontend/src/api.ts` to the values defined for Checklist Task.status in `data-model.md`

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - See the first-week checklist as a datagrid (Priority: P1) 🎯 MVP

**Goal**: Show the first-week checklist as a datagrid whose task rows display the task name and one of Not started, In progress, or Done.

**Independent Test**: After a profile with a name is saved, open the checklist and confirm every existing task appears as a datagrid row with one of the three statuses.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T007 [P] [US1] Update backend checklist tests in `backend/tests/test_checklist.py` so `GET /api/checklist` returns the three default tasks with `not_started`, keeps custom-task deletion, and still rejects default-task deletion
- [X] T008 [P] [US1] Rewrite the frontend checklist tests in `frontend/tests/checklist.test.tsx` to expect a table with Task, Status, and Actions headings, one row per task, readable status labels, a non-editable title, and Remove only on custom tasks

### Implementation for User Story 1

- [X] T009 [US1] Keep `GET /api/checklist` and `DELETE /api/checklist/tasks/{id}` in `backend/app/api/checklist.py` aligned with `contracts/api.md`, including the profile gate and the Checklist Task.origin deletion rule from `data-model.md`
- [X] T010 [US1] Replace the checklist list in `frontend/src/components/Checklist.tsx` with an HTML table that has Task, Status, and Actions columns, shows each title as plain text, shows the status labels from `data-model.md`, and keeps Remove on custom rows only
- [X] T011 [P] [US1] Add datagrid table styles in `frontend/src/styles.css` and keep a done task visually distinct and readable
- [X] T012 [US1] Confirm `frontend/src/App.tsx` still hides the checklist until a profile with a name is saved

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Add a task from the builtin textbox (Priority: P1)

**Goal**: Add a task by typing in the entry-row textbox at the top of the datagrid and pressing Enter. The new task becomes the first task row.

**Independent Test**: Type a new task name into the datagrid's builtin textbox, press Enter, and confirm a new row appears directly below the entry row with status Not started.

### Tests for User Story 2

- [X] T013 [P] [US2] Add backend tests in `backend/tests/test_checklist.py` for creating a task as `not_started`, placing the newest task first, trimming the title, rejecting a blank title, and allowing duplicate titles
- [X] T014 [P] [US2] Add frontend tests in `frontend/tests/checklist.test.tsx` for the top entry row, Enter-to-add, clearing and refocusing the input, blank-name rejection, ignoring a second Enter while an add is in flight, and keeping the typed name after a failed add

### Implementation for User Story 2

- [X] T015 [US2] Change `add_task` in `backend/app/db.py` so a new custom task uses Checklist Task.title, Checklist Task.status, Checklist Task.origin, Checklist Task.sort_order, Checklist Task.created_at, and Checklist Task.updated_at from `data-model.md`, and keep `list_tasks` ordered by ascending sort_order
- [X] T016 [US2] Keep `POST /api/checklist/tasks` in `backend/app/api/checklist.py` returning the created task described in `contracts/api.md`
- [X] T017 [US2] Remove the outside add-task form from `frontend/src/components/Checklist.tsx` and add the entry row as the first body row, with a text input that adds on Enter, an in-flight guard, and failure handling that preserves the typed name
- [X] T018 [P] [US2] Style the entry row in `frontend/src/styles.css` so its text input fits inside the Task cell

**Checkpoint**: At this point, User Stories 1 and 2 should both work

---

## Phase 5: User Story 3 - Change a task's status (Priority: P2)

**Goal**: Let the user open a row's status and pick Not started, In progress, or Done.

**Independent Test**: Change one task from Not started to In progress, then to Done, then back to Not started, and confirm each choice is shown and kept after reopening.

### Tests for User Story 3

- [X] T019 [P] [US3] Add backend tests in `backend/tests/test_checklist.py` for patching among all three statuses, rejecting `not_done` and other invalid statuses, and leaving the title unchanged
- [X] T020 [P] [US3] Add frontend tests in `frontend/tests/checklist.test.tsx` for a status select on each task row, saving the chosen status, restoring the last saved status after a failed update, and not changing status when the title is clicked

### Implementation for User Story 3

- [X] T021 [US3] Update `update_task_status` in `backend/app/db.py` to store any Checklist Task.status value from `data-model.md` and refresh Checklist Task.updated_at from `data-model.md` without changing Checklist Task.title from `data-model.md`
- [X] T022 [US3] Keep `PATCH /api/checklist/tasks/{id}` in `backend/app/api/checklist.py` returning the updated task and rejecting invalid statuses as described in `contracts/api.md`
- [X] T023 [US3] Replace the displayed status in `frontend/src/components/Checklist.tsx` with a native select offering Not started, In progress, and Done, and remove the old click-to-done and Undo controls
- [X] T024 [P] [US3] Style the status select in `frontend/src/styles.css` so it fits the Status cell

**Checkpoint**: All user stories should now be functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Confirm the whole feature and that profile and file behavior still work

- [X] T025 Run `pytest backend/tests` and `npx vitest run` from `frontend/`, and fix any remaining checklist, profile, or file test failures in `backend/tests/` and `frontend/tests/`
- [X] T026 Restart the backend so the status migration in `backend/app/db.py` runs against the local database, then validate the scenarios in `specs/002-checklist-datagrid/quickstart.md` at `http://127.0.0.1:5173`
- [X] T027 [P] Confirm no new dependency, secret, or tracked local data was introduced by checking `backend/requirements.txt`, `frontend/package.json`, and `.gitignore`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2). Builds the datagrid table.
- **User Story 2 (P1)**: Depends on User Story 1 because the entry row lives inside that table.
- **User Story 3 (P2)**: Depends on User Story 1 because the status select lives in each task row. Independent of User Story 2.

```text
Foundational -> US1 -> US2
                 \--> US3
US2 + US3 -> Polish
```

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Backend storage before frontend behavior that relies on it
- Story complete before moving to the next story that depends on it

### Parallel Opportunities

- T002 can run alongside the end of setup
- T006 can run in parallel with T004 and T005
- Backend and frontend tests inside one story can run in parallel
- Style tasks can run in parallel with component work in the same story when they touch different files
- User Story 2 and User Story 3 can proceed in parallel after User Story 1 only if they do not edit `frontend/src/components/Checklist.tsx` at the same time

---

## Parallel Example: User Story 1

```bash
# Backend and frontend tests:
Task: "T007 Update backend checklist tests in backend/tests/test_checklist.py"
Task: "T008 Rewrite the frontend checklist tests in frontend/tests/checklist.test.tsx"

# Table behavior and table styles:
Task: "T010 Replace the checklist list in frontend/src/components/Checklist.tsx"
Task: "T011 Add datagrid table styles in frontend/src/styles.css"
```

## Parallel Example: User Story 2

```bash
Task: "T013 Add backend tests in backend/tests/test_checklist.py"
Task: "T014 Add frontend tests in frontend/tests/checklist.test.tsx"
Task: "T017 Add the entry row in frontend/src/components/Checklist.tsx"
Task: "T018 Style the entry row in frontend/src/styles.css"
```

## Parallel Example: User Story 3

```bash
Task: "T019 Add backend tests in backend/tests/test_checklist.py"
Task: "T020 Add frontend tests in frontend/tests/checklist.test.tsx"
Task: "T023 Add the status select in frontend/src/components/Checklist.tsx"
Task: "T024 Style the status select in frontend/src/styles.css"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Continue to User Story 2, which is also P1 and delivers Enter-to-add

### Incremental Delivery

1. Complete Setup + Foundational → status values and migration ready
2. Add User Story 1 → datagrid is visible (MVP)
3. Add User Story 2 → Enter adds a task from the entry row
4. Add User Story 3 → status can be chosen from the row
5. Polish → full test run and quickstart validation

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. One developer completes User Story 1
3. After User Story 1, backend work for User Story 2 and User Story 3 can split, while frontend changes to `Checklist.tsx` stay sequential

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Verify tests fail before implementing
- Do not add a datagrid library
- Existing task titles cannot be renamed
