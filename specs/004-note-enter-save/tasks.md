# Tasks: Note Enter Save

**Input**: Design documents from `/specs/004-note-enter-save/`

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
- [X] T002 [P] Run the current backend tests in `backend/tests/` with `pytest backend/tests` and the current frontend tests in `frontend/tests/` with `npx vitest run` so later note-entry changes have a known baseline

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Confirm the existing note-append path remains the save path for Enter

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Confirm `POST /api/checklist/tasks/{id}/notes` in `backend/app/api/checklist.py` and `appendNote` in `frontend/src/api.ts` still append a note using Task Note.body and Task Note.task_id from `data-model.md`, and that no backend change is required

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Save a note with Enter (Priority: P1) 🎯 MVP

**Goal**: The user saves a checklist note by pressing Enter. The Add note button is gone, and the remaining note entry has a white background and a green border.

**Independent Test**: Open the checklist, confirm no Add note button is shown and the note entry has a white background, type a note on a row, press Enter, and confirm the note is appended to that row.

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T004 [US1] Update `frontend/tests/checklist.test.tsx` so a second note is saved with Enter instead of the Add note button, assert every task row has no Add note button, and assert the note input placeholder is `Add a note and press Enter`. Keep coverage that Enter appends notes in order, clears the entry after success, rejects a blank note, and keeps the typed note when saving fails
- [X] T005 [US1] Add a test in `frontend/tests/checklist.test.tsx` that reads `frontend/src/styles.css` and confirms `.note-input` uses background `#ffffff`, border `#1f7a3a`, text color `#1d2433`, and placeholder color `#1f7a3a`
- [X] T006 [P] [US1] Confirm `backend/tests/test_checklist.py` still covers appending Task Note.body, rejecting a blank Task Note.body, and returning notes in Task Note.id order from `data-model.md`

### Implementation for User Story 1

- [X] T007 [US1] Remove the Add note button from the notes cell in `frontend/src/components/Checklist.tsx`, keep Enter on `.note-input` calling the existing note-save handler, and set the placeholder to `Add a note and press Enter`, preserving the Task Note.body rules in `data-model.md`
- [X] T008 [P] [US1] Style `.note-input` in `frontend/src/styles.css` with background `#ffffff`, border `#1f7a3a`, text color `#1d2433`, and `.note-input::placeholder` color `#1f7a3a`, leaving saved `.note-list` notes unchanged
- [X] T009 [US1] Confirm the Actions column in `frontend/src/components/Checklist.tsx` still shows the red Remove button only on custom rows and does not show an Undo button

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: Polish & Cross-Cutting Concerns

**Purpose**: Confirm the note-entry change and existing checklist behavior together

- [X] T010 Run `pytest backend/tests` and, from `frontend/`, `npx vitest run` and the TypeScript check for `frontend/src/components/Checklist.tsx`
- [X] T011 Validate the scenarios in `specs/004-note-enter-save/quickstart.md` against the running checklist

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational phase completion
- **Polish (Phase 4)**: Depends on User Story 1 completion

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- T004 and T005 both edit `frontend/tests/checklist.test.tsx`, so T005 follows T004
- T007 and T008 edit different files and can run together after the tests
- T009 follows T007 because both edit `frontend/src/components/Checklist.tsx`

### Parallel Opportunities

- T002 can run alongside T001
- T006 can run alongside T004 and T005
- T008 can run alongside T007

---

## Parallel Example: User Story 1

```bash
# After the frontend tests are written:
Task: "Remove the Add note button in frontend/src/components/Checklist.tsx"
Task: "Style the note input green in frontend/src/styles.css"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Complete Phase 4: Polish

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Demo (MVP)

## Notes

- No Undo button is added.
- No backend or storage change is planned.
- Verify tests fail before implementing.
