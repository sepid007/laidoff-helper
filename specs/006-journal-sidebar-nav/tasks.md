# Tasks: Journal Sidebar Navigation

**Input**: Design documents from `/specs/006-journal-sidebar-nav/`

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
- [X] T002 [P] Run the current backend tests in `backend/tests/` with `pytest backend/tests` and the current frontend tests in `frontend/tests/` with `npx vitest run` so later changes have a known baseline

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Section anchors and journal storage

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Add backend tests in `backend/tests/test_journals.py` for journal setup, unlock, save, and reset, covering Journal.entry_date, Journal.ciphertext, Journal.nonce, Journal.tag, Journal.word_count, Journal.updated_at, Journal Lock.salt, Journal Lock.verifier, and Journal Lock.updated_at from `data-model.md`
- [X] T004 Create the journal tables in `backend/app/db.py` using Journal.entry_date, Journal.ciphertext, Journal.nonce, Journal.tag, Journal.word_count, Journal.updated_at, Journal Lock.salt, Journal Lock.verifier, and Journal Lock.updated_at from `data-model.md`
- [X] T005 [P] Give Profile, Termination files, First-week checklist, and Journals stable section anchors in `frontend/src/App.tsx`

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Move around a clean page (Priority: P1) 🎯 MVP

**Goal**: A clean page has a navigation bar, a profile sidebar the user can hide, and a smaller termination-files section.

**Independent Test**: Open the page, use the navigation bar to reach each section, hide and show the profile sidebar, and confirm termination files take less space than before.

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T006 [US1] Add frontend tests in `frontend/tests/navigation.test.tsx` that the navigation bar reaches Profile, Termination files, First-week checklist, and Journals
- [X] T007 [P] [US1] Add frontend tests in `frontend/tests/profile.test.tsx` that the profile sidebar can be hidden and shown again
- [X] T008 [P] [US1] Add frontend tests in `frontend/tests/files.test.tsx` that termination files remain usable in a compact section

### Implementation for User Story 1

- [X] T009 [US1] Add the navigation bar in `frontend/src/components/NavBar.tsx` and place it in `frontend/src/App.tsx`
- [X] T010 [US1] Make the profile a sidebar that can be hidden and shown in `frontend/src/App.tsx` and `frontend/src/components/ProfileForm.tsx`
- [X] T011 [P] [US1] Compact termination files in `frontend/src/components/FileUpload.tsx` and `frontend/src/styles.css`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Keep the first-week checklist available (Priority: P1)

**Goal**: The first-week checklist remains on the page and can still be changed after the first week.

**Independent Test**: Open the checklist after the first week and change a task.

### Tests for User Story 2 ⚠️

- [X] T012 [US2] Add frontend tests in `frontend/tests/checklist.test.tsx` that the checklist remains on the page and existing checklist actions still work

### Implementation for User Story 2

- [X] T013 [US2] Keep the first-week checklist on the page in `frontend/src/components/Checklist.tsx` and keep its existing behavior

**Checkpoint**: At this point, User Stories 1 and 2 should be fully functional and testable independently

---

## Phase 5: User Story 3 - Write a private daily journal (Priority: P1)

**Goal**: The user can write a password-protected journal of up to 1,000 words for a day.

**Independent Test**: Unlock journals with the password, write a journal for today, lock journals, and confirm the journal cannot be read until the password is entered again.

### Tests for User Story 3 ⚠️

- [X] T014 [US3] Add frontend tests in `frontend/tests/journals.test.tsx` for setting a journal password, unlocking, saving a journal, locking journals, and the 1,000-word daily limit
- [X] T015 [P] [US3] Confirm `backend/tests/test_journals.py` covers Journal.entry_date, Journal.ciphertext, Journal.nonce, Journal.tag, Journal.word_count, Journal.updated_at, Journal Lock.salt, Journal Lock.verifier, and Journal Lock.updated_at from `data-model.md`

### Implementation for User Story 3

- [X] T016 [US3] Add journal setup, unlock, list, save, and reset in `backend/app/api/journals.py` and `backend/app/models.py`, using Journal.entry_date, Journal.ciphertext, Journal.nonce, Journal.tag, Journal.word_count, Journal.updated_at, Journal Lock.salt, Journal Lock.verifier, and Journal Lock.updated_at from `data-model.md`
- [X] T017 [US3] Register the journal routes in `backend/app/main.py`
- [X] T018 [P] [US3] Add journal API calls in `frontend/src/api.ts`
- [X] T019 [US3] Add the journals section in `frontend/src/components/Journals.tsx` and show it from `frontend/src/App.tsx`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Confirm navigation, the sidebar, and journals together

- [X] T020 Run the backend tests in `backend/tests/` with `pytest backend/tests`, and run the frontend tests in `frontend/tests/` with `npx vitest run` and the TypeScript check for `frontend/src/`
- [X] T021 Validate the scenarios in `specs/006-journal-sidebar-nav/quickstart.md` against the running page at 375px and 1440px

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
- **Polish (Phase 6)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after User Story 1
- **User Story 3 (P1)**: Can start after User Story 2

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Storage before the section that uses it

### Parallel Opportunities

- T002 can run alongside T001
- T005 can run alongside T004
- T007 and T008 can run alongside T006
- T011 can run alongside T010
- T015 can run alongside T014
- T018 can run alongside T017

---

## Parallel Example: User Story 1

```bash
Task: "Test the navigation bar in frontend/tests/navigation.test.tsx"
Task: "Test the profile sidebar in frontend/tests/profile.test.tsx"
Task: "Test compact termination files in frontend/tests/files.test.tsx"
```

## Parallel Example: User Story 3

```bash
Task: "Test journals in frontend/tests/journals.test.tsx"
Task: "Test journals in backend/tests/test_journals.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Continue with the checklist and journals

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Demo (MVP)
3. Add User Story 2 → Test independently
4. Add User Story 3 → Test independently

## Notes

- Existing profile, file, and checklist behavior stays the same.
- The journal password is not stored as readable text.
- Verify tests fail before implementing.
