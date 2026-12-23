# Tasks: Voice Dictation

**Input**: Design documents from `/specs/008-voice-dictation/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Automated tests are required by the constitution. Write the tests first and confirm they fail before implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (for example, US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the existing project is ready for this feature

- [X] T001 Confirm the existing frontend still runs locally and that no speech library is added to `frontend/package.json`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared speech-recognition support that every user story depends on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Add browser speech-recognition detection, including the `webkitSpeechRecognition` fallback, in `frontend/src/components/shared/Dictation.tsx`
- [X] T003 Create the reusable dictation control shell, using `Dictation Session.language` from `data-model.md`, in `frontend/src/components/shared/Dictation.tsx`

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Dictate into a journal (Priority: P1) 🎯 MVP

**Goal**: The user can dictate English (US) into the journal text box. Spoken words appear at the cursor and do not replace existing text.

**Independent Test**: Open Journals, dictate a short sentence into a journal that already has text, stop dictation, edit the result, and save. The earlier text is still there, the spoken words were added at the cursor, and the saved entry matches the edited text.

### Tests for User Story 1

- [X] T004 [US1] Add frontend tests for starting and stopping dictation, cursor insertion, preserved existing text, and continued listening through a short pause in `frontend/tests/dictation.test.tsx`

### Implementation for User Story 1

- [X] T005 [US1] Start and stop dictation from the microphone button, and keep listening through short pauses, using `Dictation Session.listening` from `data-model.md`, in `frontend/src/components/shared/Dictation.tsx`
- [X] T006 [US1] Insert spoken words at the cursor without replacing existing text, using `Dictation Session.insertion_point` and `Dictation Session.existing_text` from `data-model.md`, in `frontend/src/components/shared/Dictation.tsx`
- [X] T007 [US1] Use on-device recognition when English (US) is available, and ask before online fallback, using `Dictation Session.recognition_mode` from `data-model.md`, in `frontend/src/components/shared/Dictation.tsx`
- [X] T008 [US1] Place the microphone button inside the journal text box and keep Save journal as the save action in `frontend/src/components/Journals.tsx`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - See when listening is happening (Priority: P1)

**Goal**: The user can tell when dictation is listening, and the control follows the design document.

**Independent Test**: Start dictation and confirm the listening state is visible. Stop dictation and confirm the listening state ends.

### Tests for User Story 2

- [X] T009 [US2] Add frontend tests for the visible listening state in `frontend/tests/dictation.test.tsx`

### Implementation for User Story 2

- [X] T010 [US2] Show the listening state clearly while `Dictation Session.listening` from `data-model.md` is true, in `frontend/src/components/shared/Dictation.tsx`
- [X] T011 [US2] Style the microphone button and listening state for 375px and 1440px in `frontend/src/styles.css`

**Checkpoint**: At this point, User Stories 1 and 2 should both be functional

---

## Phase 5: User Story 3 - Stop safely and handle problems (Priority: P1)

**Goal**: Dictation stops when the user leaves, unsupported browsers hide the button, failures show clear messages, and audio is not stored.

**Independent Test**: Start dictation, switch to another section, and confirm listening has stopped. Try each failure message. Confirm the first-use notice appears before the first dictation.

### Tests for User Story 3

- [X] T012 [US3] Add frontend tests for stopping on section change, hiding the button when speech recognition is missing, failure messages, the first-use notice, and online-fallback consent in `frontend/tests/dictation.test.tsx`

### Implementation for User Story 3

- [X] T013 [US3] Stop dictation when the Journals section is left or the page is left, using `Dictation Session.listening` from `data-model.md`, in `frontend/src/components/shared/Dictation.tsx` and `frontend/src/components/Journals.tsx`
- [X] T014 [US3] Hide the microphone button when speech recognition is unsupported, in `frontend/src/components/shared/Dictation.tsx`
- [X] T015 [US3] Show clear messages for denied microphone access, a failed connection, and no speech heard, in `frontend/src/components/shared/Dictation.tsx`
- [X] T016 [US3] Show the first-use notice and ask before online fallback, without recording or storing audio, in `frontend/src/components/shared/Dictation.tsx`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T017 Keep existing journal save, password, and word-limit behavior in `frontend/tests/journals.test.tsx`
- [X] T018 Confirm each nav link shows only its own section in `frontend/tests/navigation.test.tsx`
- [X] T019 Run the frontend tests and follow `specs/008-voice-dictation/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup
- **User Stories (Phase 3+)**: Depend on Foundational
- **Polish (Final Phase)**: Depends on the user stories

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational
- **User Story 2 (P1)**: Can start after User Story 1, because the listening state depends on dictation
- **User Story 3 (P1)**: Can start after User Story 1, because stopping and messages depend on dictation

### Within Each User Story

- Tests are written before implementation
- The reusable dictation control is updated before Journals wiring

### Parallel Opportunities

- T010 and T011 use different files, but T011 follows the listening-state markup from T010
- T017 and T018 use different test files and can run after the user stories

---

## Parallel Example: User Story 1

```bash
Task: "Add frontend tests for starting and stopping dictation, cursor insertion, preserved existing text, and continued listening through a short pause in frontend/tests/dictation.test.tsx"
```

## Parallel Example: Polish

```bash
Task: "Keep existing journal save, password, and word-limit behavior in frontend/tests/journals.test.tsx"
Task: "Confirm each nav link shows only its own section in frontend/tests/navigation.test.tsx"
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
- Use the browser speech API only. Do not add a speech library or a paid service
- Do not record or store audio in the app
