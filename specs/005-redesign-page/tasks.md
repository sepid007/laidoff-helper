# Tasks: Redesign Page

**Input**: Design documents from `/specs/005-redesign-page/`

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
- [X] T002 [P] Run the current backend tests in `backend/tests/` with `pytest backend/tests` and the current frontend tests in `frontend/tests/` with `npx vitest run` so later redesign changes have a known baseline
- [X] T003 [P] Review the reference images in `docs/design/` and record the light page, white panels, subtle borders, and sans-serif direction used by `docs/design/DESIGN.md` in `specs/005-redesign-page/research.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared UI components used by every story

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Add frontend tests in `frontend/tests/shared.test.tsx` for the shared panel, button, field, and status message, including Page State.kind and Page State.message from `data-model.md`
- [X] T005 Create shared Panel, Button, Field, and StatusMessage components in `frontend/src/components/shared/`, using Page State.kind and Page State.message from `data-model.md`
- [X] T006 Restyle `frontend/src/styles.css` with a light gray page, white bordered panels, sans-serif text, dark text `#111827`, muted text `#4b5563`, and primary blue `#1d4ed8`, while keeping the red Remove button and the white note entry with a green border

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - See a redesigned page (Priority: P1) 🎯 MVP

**Goal**: The LaidOff Helper page is redesigned and keeps all current behavior.

**Independent Test**: Open the page at 375px and 1440px, use the profile, files, and checklist, and confirm the redesigned page still performs the same actions as before.

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T007 [US1] Add frontend tests in `frontend/tests/profile.test.tsx` that the redesigned profile section reuses the shared panel, button, and field and still saves a profile
- [X] T008 [P] [US1] Add frontend tests in `frontend/tests/files.test.tsx` that the redesigned files section reuses the shared controls and still uploads, opens, and deletes a file
- [X] T009 [P] [US1] Add frontend tests in `frontend/tests/checklist.test.tsx` that the redesigned checklist keeps Enter to add a task, Enter to save a note, and the red Remove button on newly added rows
- [X] T010 [P] [US1] Add a layout test in `frontend/tests/layout.test.tsx` that `frontend/src/styles.css` stacks the page at 375px and places profile beside files and checklist at 1440px

### Implementation for User Story 1

- [X] T011 [US1] Arrange the profile, files, and checklist in `frontend/src/App.tsx` so the profile is beside files and checklist at 1440px and the sections stack at 375px
- [X] T012 [P] [US1] Reuse the shared panel, button, and field in `frontend/src/components/ProfileForm.tsx` without changing profile save behavior
- [X] T013 [P] [US1] Reuse the shared panel, button, and field in `frontend/src/components/FileUpload.tsx` without changing file upload, open, or delete behavior
- [X] T014 [P] [US1] Reuse the shared panel, button, and field in `frontend/src/components/Checklist.tsx` without changing checklist task, status, note, or Remove behavior
- [X] T015 [US1] Keep the checklist table reachable at 375px and 1440px in `frontend/src/styles.css`, and keep WCAG AA contrast for text and controls

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Know when the page is loading (Priority: P1)

**Goal**: The user sees a loading state while saved information is being retrieved or an action is in progress.

**Independent Test**: Open the page while its saved information is still being retrieved and confirm a loading state is shown until that information is ready.

### Tests for User Story 2 ⚠️

- [X] T016 [US2] Add frontend tests in `frontend/tests/profile.test.tsx` that the page shows a loading state before the profile is known and an in-progress state while a profile save is underway
- [X] T017 [P] [US2] Add frontend tests in `frontend/tests/files.test.tsx` that files shows a loading state while files are retrieved and an in-progress state while an upload or delete is underway
- [X] T018 [P] [US2] Add frontend tests in `frontend/tests/checklist.test.tsx` that the checklist shows a loading state while tasks are retrieved and an in-progress state while a checklist action is underway

### Implementation for User Story 2

- [X] T019 [US2] Show the shared loading state in `frontend/src/App.tsx` and `frontend/src/components/ProfileForm.tsx` using Page State.kind and Page State.message from `data-model.md`
- [X] T020 [P] [US2] Show the shared loading state in `frontend/src/components/FileUpload.tsx` using Page State.kind and Page State.message from `data-model.md`
- [X] T021 [P] [US2] Show the shared loading state in `frontend/src/components/Checklist.tsx` using Page State.kind and Page State.message from `data-model.md`

**Checkpoint**: At this point, User Stories 1 and 2 should be fully functional and testable independently

---

## Phase 5: User Story 3 - Understand an empty section (Priority: P2)

**Goal**: An empty section says what is missing and what the user can do next.

**Independent Test**: Open the page before a profile is saved, and again after a profile is saved with no files, and confirm each empty section explains that it has no saved items.

### Tests for User Story 3 ⚠️

- [X] T022 [US3] Add frontend tests in `frontend/tests/profile.test.tsx` that an unsaved profile shows `Save a profile with your name first.`
- [X] T023 [P] [US3] Add frontend tests in `frontend/tests/files.test.tsx` that no uploaded files shows `No files uploaded yet.`
- [X] T024 [P] [US3] Add frontend tests in `frontend/tests/checklist.test.tsx` that an empty checklist shows `No tasks yet.` and a task with no notes shows `No notes yet.`

### Implementation for User Story 3

- [X] T025 [US3] Show the shared empty state in `frontend/src/App.tsx` using Page State.kind and Page State.message from `data-model.md`
- [X] T026 [P] [US3] Show the shared empty state in `frontend/src/components/FileUpload.tsx` using Page State.kind and Page State.message from `data-model.md`
- [X] T027 [P] [US3] Show the shared empty state in `frontend/src/components/Checklist.tsx` using Page State.kind and Page State.message from `data-model.md`

**Checkpoint**: At this point, User Stories 1 through 3 should be fully functional and testable independently

---

## Phase 6: User Story 4 - Recover from an error (Priority: P2)

**Goal**: A failed load or save shows an error state and leaves the last saved information in place.

**Independent Test**: Cause a load or save to fail and confirm an error state is shown and previously saved information remains.

### Tests for User Story 4 ⚠️

- [X] T028 [US4] Add frontend tests in `frontend/tests/profile.test.tsx` that a failed profile load or save shows an error state and keeps the last saved profile
- [X] T029 [P] [US4] Add frontend tests in `frontend/tests/files.test.tsx` that a failed file load, upload, or delete shows an error state and keeps the last saved files
- [X] T030 [P] [US4] Add frontend tests in `frontend/tests/checklist.test.tsx` that a failed checklist load or save shows an error state and keeps the last saved tasks

### Implementation for User Story 4

- [X] T031 [US4] Show the shared error state and a retry for a failed load in `frontend/src/App.tsx` and `frontend/src/components/ProfileForm.tsx` using Page State.kind and Page State.message from `data-model.md`
- [X] T032 [P] [US4] Show the shared error state and a retry for a failed load in `frontend/src/components/FileUpload.tsx` using Page State.kind and Page State.message from `data-model.md`
- [X] T033 [P] [US4] Show the shared error state and a retry for a failed load in `frontend/src/components/Checklist.tsx` using Page State.kind and Page State.message from `data-model.md`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Confirm the redesign and existing behavior together

- [X] T034 Run the backend tests in `backend/tests/` with `pytest backend/tests`, and run the frontend tests in `frontend/tests/` with `npx vitest run` and the TypeScript check for `frontend/src/`
- [X] T035 Validate the scenarios in `specs/005-redesign-page/quickstart.md` against the running page at 375px and 1440px

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after User Story 1 because both update the same page sections
- **User Story 3 (P2)**: Can start after User Story 2 because both update the same page sections
- **User Story 4 (P2)**: Can start after User Story 3 because both update the same page sections

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Shared components before the sections that reuse them
- Core implementation before integration

### Parallel Opportunities

- T002 and T003 can run alongside T001
- Tests for different sections in the same story can run together
- Implementation of profile, files, and checklist in the same story can run together

---

## Parallel Example: User Story 1

```bash
Task: "Reuse shared controls in frontend/src/components/ProfileForm.tsx"
Task: "Reuse shared controls in frontend/src/components/FileUpload.tsx"
Task: "Reuse shared controls in frontend/src/components/Checklist.tsx"
```

## Parallel Example: User Story 2

```bash
Task: "Show the files loading state in frontend/src/components/FileUpload.tsx"
Task: "Show the checklist loading state in frontend/src/components/Checklist.tsx"
```

## Parallel Example: User Story 3

```bash
Task: "Show the files empty state in frontend/src/components/FileUpload.tsx"
Task: "Show the checklist empty state in frontend/src/components/Checklist.tsx"
```

## Parallel Example: User Story 4

```bash
Task: "Show the files error state in frontend/src/components/FileUpload.tsx"
Task: "Show the checklist error state in frontend/src/components/Checklist.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Continue with the loading, empty, and error stories

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Demo (MVP)
3. Add User Story 2 → Test independently
4. Add User Story 3 → Test independently
5. Add User Story 4 → Test independently

## Notes

- Existing profile, file, and checklist behavior stays the same.
- No backend or storage change is planned.
- Verify tests fail before implementing.
