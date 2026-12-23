# Tasks: Layoff First Week

**Input**: Design documents from `/specs/001-layoff-first-week/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Included because the constitution requires automated tests for every feature, using pytest and Vitest.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/`, `frontend/`
- Paths follow the structure in `specs/001-layoff-first-week/plan.md`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create `backend/app/`, `backend/app/api/`, `backend/tests/`, `frontend/src/components/`, `frontend/tests/`, and `data/uploads/` per `specs/001-layoff-first-week/plan.md`
- [X] T002 Update `.gitignore` so `data/`, `.venv/`, `frontend/node_modules/`, and `frontend/dist/` stay untracked
- [X] T003 Create `backend/requirements.txt` with FastAPI, uvicorn, python-multipart, pytest, and httpx for Python 3.12
- [X] T004 [P] Create `frontend/package.json`, `frontend/tsconfig.json`, and `frontend/vite.config.ts` for React, TypeScript, Vite, Vitest, and jsdom on Node.js 22.12+
- [X] T005 Create local setup commands in `specs/001-layoff-first-week/quickstart.md` that use `python3.12`, a venv, and no Docker

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T006 Implement SQLite connection, schema creation, and local data paths in `backend/app/db.py`, citing `data-model.md` `Profile.id` and `Checklist.id` and `Checklist.created_at`
- [X] T007 [P] Create shared Pydantic request and response models in `backend/app/models.py` for profile, file, and checklist payloads
- [X] T008 Create the FastAPI app, localhost-only startup, and router includes in `backend/app/main.py`
- [X] T009 [P] Create the one-page shell in `frontend/src/App.tsx`, API helpers in `frontend/src/api.ts`, and base layout styles in `frontend/src/styles.css`, with a Vite `/api` proxy in `frontend/vite.config.ts`
- [X] T010 Create pytest fixtures for a temporary SQLite database and uploads directory in `backend/tests/conftest.py`
- [X] T011 [P] Add Vitest jsdom setup in `frontend/vite.config.ts` and a test helper in `frontend/tests/setup.ts`

**Checkpoint**: Foundation ready - user story implementation can now begin. US2 and US3 still require a saved profile from US1.

---

## Phase 3: User Story 1 - Save a personal profile (Priority: P1) 🎯 MVP

**Goal**: The user can create, view, update, and persist a personal profile with a required name.

**Independent Test**: Create a profile, leave the helper, return, and confirm the same profile details are shown.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T012 [P] [US1] Add backend profile API tests for save, update, blank name rejection, and persistence in `backend/tests/test_profile.py`
- [X] T013 [P] [US1] Add frontend profile form tests for save, update, blank name error, and reload in `frontend/tests/profile.test.tsx`

### Implementation for User Story 1

- [X] T014 [US1] Persist and load the single profile in `backend/app/db.py`, enforcing `data-model.md` `Profile.name`, `Profile.last_employer`, `Profile.last_day_of_work`, `Profile.contact_information`, `Profile.notes`, and `Profile.updated_at`
- [X] T015 [US1] Implement `GET /api/profile` and `PUT /api/profile` in `backend/app/api/profile.py` per `specs/001-layoff-first-week/contracts/api.md`
- [X] T016 [US1] Build the profile form in `frontend/src/components/ProfileForm.tsx` and mount it from `frontend/src/App.tsx`
- [X] T017 [US1] Show a clear blank-name error and redisplay saved values after reload in `frontend/src/components/ProfileForm.tsx`

**Checkpoint**: User Story 1 is fully functional and testable independently

---

## Phase 4: User Story 2 - Upload termination paperwork (Priority: P2)

**Goal**: After a profile is saved, the user can upload, list, retrieve, and delete termination files.

**Independent Test**: After a profile with a name is saved, upload a termination document, confirm it appears in the file list, retrieve the same file after reopening the helper, then delete it.

### Tests for User Story 2

- [X] T018 [P] [US2] Add backend file tests for upload, list, retrieve, duplicate names, rejection, delete, persistence, and the profile gate in `backend/tests/test_files.py`
- [X] T019 [P] [US2] Add frontend file tests for upload, list, open, reject, delete, and the profile gate in `frontend/tests/files.test.tsx`

### Implementation for User Story 2

- [X] T020 [US2] Persist file metadata and on-disk bytes in `backend/app/db.py` and `data/uploads/`, enforcing `data-model.md` `Termination File.id`, `Termination File.original_name`, `Termination File.stored_name`, `Termination File.content_type`, `Termination File.size_bytes`, and `Termination File.uploaded_at`
- [X] T021 [US2] Implement `GET /api/files`, `POST /api/files`, `GET /api/files/{id}`, and `DELETE /api/files/{id}` in `backend/app/api/files.py`, blocking access until a profile exists
- [X] T022 [US2] Build upload, list, open, and delete controls in `frontend/src/components/FileUpload.tsx` and mount them from `frontend/src/App.tsx`
- [X] T023 [US2] Block file actions until a named profile is saved and show the profile-required message in `frontend/src/App.tsx`

**Checkpoint**: User Stories 1 and 2 both work; US2 depends on a saved profile

---

## Phase 5: User Story 3 - Work the first-week checklist (Priority: P3)

**Goal**: After a profile is saved, the user sees default first-week tasks, can add custom tasks, mark tasks done, undo completion, and remove custom tasks.

**Independent Test**: After a profile with a name is saved, open a new first-week list, confirm the three default tasks, add a custom task, mark a task done, and confirm those states persist.

### Tests for User Story 3

- [X] T024 [P] [US3] Add backend checklist tests for defaults, add, blank title, mark done, undo, delete custom, protect default, persistence, and the profile gate in `backend/tests/test_checklist.py`
- [X] T025 [P] [US3] Add frontend checklist tests for defaults, add, done styling, undo, custom delete, blank name, and the profile gate in `frontend/tests/checklist.test.tsx`

### Implementation for User Story 3

- [X] T026 [US3] Persist checklist and tasks in `backend/app/db.py`, enforcing `data-model.md` `Checklist Task.id`, `Checklist Task.title`, `Checklist Task.status`, `Checklist Task.origin`, `Checklist Task.sort_order`, `Checklist Task.created_at`, and `Checklist Task.updated_at`
- [X] T027 [US3] Seed the three default tasks on first checklist access in `backend/app/api/checklist.py`: create an EDD account, sign the paperwork, and start creating a new resume
- [X] T028 [US3] Implement `GET /api/checklist`, `POST /api/checklist/tasks`, `PATCH /api/checklist/tasks/{id}`, and `DELETE /api/checklist/tasks/{id}` in `backend/app/api/checklist.py`, blocking access until a profile exists
- [X] T029 [US3] Keep a selected done task done unless the user chooses undo, matching `data-model.md` Checklist Task state transitions, in `backend/app/api/checklist.py` and `frontend/src/components/Checklist.tsx`
- [X] T030 [US3] Build the checklist UI in `frontend/src/components/Checklist.tsx` and mount it from `frontend/src/App.tsx`
- [X] T031 [US3] Block checklist use until a named profile is saved and show the profile-required message in `frontend/src/App.tsx`

**Checkpoint**: All user stories are functional; US2 and US3 depend on US1

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T032 Confirm `backend/app/main.py` binds to `127.0.0.1` and that `data/` remains untracked in `.gitignore`
- [X] T033 [P] Align `specs/001-layoff-first-week/contracts/api.md` and `specs/001-layoff-first-week/contracts/ui.md` with file deletion and the profile gate from `specs/001-layoff-first-week/spec.md`
- [X] T034 Run backend tests with `pytest backend/tests` and frontend tests with `npx vitest run` in `frontend/`
- [X] T035 Run the validation scenarios in `specs/001-layoff-first-week/quickstart.md` on macOS 12.5 without Docker

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - US1 can start immediately after Phase 2
  - US2 and US3 depend on US1 because a saved profile is required
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Depends on User Story 1 because files require a saved profile
- **User Story 3 (P3)**: Depends on User Story 1 because the checklist requires a saved profile
- **User Story 2 and User Story 3**: Can proceed in parallel after US1

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Persistence before endpoints
- Endpoints before UI integration
- Story complete before moving to the next dependent story

### Parallel Opportunities

- T004 can run in parallel with T003
- T007, T009, and T011 can run in parallel after T006 starts
- T012 and T013 can run in parallel
- T018 and T019 can run in parallel
- T024 and T025 can run in parallel
- After US1, US2 and US3 can be implemented in parallel

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together:
Task: "Add backend profile API tests in backend/tests/test_profile.py"
Task: "Add frontend profile form tests in frontend/tests/profile.test.tsx"
```

## Parallel Example: User Story 2

```bash
# After US1 is complete, launch US2 tests together:
Task: "Add backend file tests in backend/tests/test_files.py"
Task: "Add frontend file tests in frontend/tests/files.test.tsx"
```

## Parallel Example: User Story 3

```bash
# After US1 is complete, launch US3 tests together:
Task: "Add backend checklist tests in backend/tests/test_checklist.py"
Task: "Add frontend checklist tests in frontend/tests/checklist.test.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Demo the profile save/reload flow if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Demo MVP
3. Add User Story 2 → Test with a saved profile → Demo
4. Add User Story 3 → Test with a saved profile → Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. One developer completes User Story 1
3. After US1:
   - Developer A: User Story 2
   - Developer B: User Story 3
4. Stories integrate on the single page in `frontend/src/App.tsx`

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- US1 is independently testable; US2 and US3 need a saved profile
- Verify tests fail before implementing
- The unanswered clarify question about clicking a done task is resolved here by the current spec and `data-model.md`: selecting an already done task leaves it done, and undo is a separate action
- Plan and contracts still omit file deletion and the profile gate; T033 updates those docs during polish
