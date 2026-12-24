# Tasks: Calendar Holidays

**Input**: Design documents from `/specs/010-calendar-holidays/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Automated tests are required by the constitution. Write the tests first and confirm they fail before implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (for example, US1, US2)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the existing Calendar is ready for holiday display

- [X] T001 Confirm Calendar still loads month, week, and list views from `frontend/src/components/Calendar.tsx`, and confirm no new package is added to `frontend/package.json`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared holiday display data that User Story 1 depends on

**⚠️ CRITICAL**: User Story 1 cannot begin until this phase is complete

- [X] T002 Create the holiday display module in `frontend/src/holidays.ts`, using `Federal Holiday.name`, `Federal Holiday.date`, and `Federal Holiday.kind` from `data-model.md`

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - See federal holidays on the calendar (Priority: P1) 🎯 MVP

**Goal**: The user opens Calendar and sees the 11 United States federal holidays by name, in light pink, in month, week, and list views. Holidays stay display-only.

**Independent Test**: Open Calendar, move to a month that contains a federal holiday, and confirm the holiday name is shown in light pink. Confirm a day with no holiday is not shown in light pink, and clicking a holiday does not open the event form.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T003 [P] [US1] Add tests for the 11 federal holiday dates, weekday holidays with no observed day, Saturday and Sunday observed days, and a New Year's observed day on December 31, in `frontend/tests/holidays.test.ts`, checking `Federal Holiday.name`, `Federal Holiday.date`, and `Federal Holiday.kind` from `data-model.md`
- [X] T004 [P] [US1] Add Calendar tests that holidays appear by name in month, week, and list views, holiday days use light pink, a non-holiday day does not, a holiday click does not open the event form, and a user event on a holiday stays visible, in `frontend/tests/calendar.test.tsx`

### Implementation for User Story 1

- [X] T005 [US1] Calculate official and observed federal holidays in `frontend/src/holidays.ts`, using `Federal Holiday.name`, `Federal Holiday.date`, and `Federal Holiday.kind` from `data-model.md`
- [X] T006 [US1] Show holiday names as display-only all-day items in month, week, and list views in `frontend/src/components/Calendar.tsx`, using `Federal Holiday.name`, `Federal Holiday.date`, and `Federal Holiday.kind` from `data-model.md`
- [X] T007 [US1] Ignore holiday clicks so the event form does not open, and keep user-event editing unchanged, in `frontend/src/components/Calendar.tsx`
- [X] T008 [US1] Color holiday days and holiday names light pink with near-black text in `frontend/src/styles.css`
- [X] T009 [US1] Keep holidays out of saved events and email reminders by leaving `frontend/src/api.ts` and the event save flow in `frontend/src/components/Calendar.tsx` unchanged for holiday items

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - See weekend headers in light green (Priority: P1)

**Goal**: Saturday and Sunday headers in month view and week view are light green. Weekday headers stay as they are.

**Independent Test**: Open Calendar in month view and in week view. Confirm the Saturday and Sunday headers are light green, and the Monday through Friday headers are not.

### Tests for User Story 2

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T010 [US2] Add Calendar tests that Saturday and Sunday headers are light green in month and week views, and Monday through Friday headers are not, in `frontend/tests/calendar.test.tsx`

### Implementation for User Story 2

- [X] T011 [US2] Mark Saturday and Sunday headers in month and week views in `frontend/src/components/Calendar.tsx`
- [X] T012 [US2] Color those Saturday and Sunday headers light green with near-black text, and leave Monday through Friday headers unchanged, in `frontend/src/styles.css`

**Checkpoint**: User Stories 1 and 2 should both work independently

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Confirm holidays, weekend headers, and existing Calendar behavior together

- [X] T013 Run the frontend tests in `frontend/tests/holidays.test.ts` and `frontend/tests/calendar.test.tsx`
- [X] T014 Confirm holiday names and weekend headers stay readable at 375px and 1440px in `frontend/src/components/Calendar.tsx` and `frontend/src/styles.css`
- [X] T015 Run the validation steps in `specs/010-calendar-holidays/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - blocks User Story 1
- **User Story 1 (Phase 3)**: Depends on Foundational completion
- **User Story 2 (Phase 4)**: Depends on Setup completion. It can start after Phase 1 because weekend headers do not need the holiday calculator
- **Polish (Final Phase)**: Depends on User Story 1 and User Story 2

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2)
- **User Story 2 (P1)**: Can start after Setup (Phase 1). It does not depend on holiday calculation

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Holiday calculation before Calendar display
- Calendar markup before holiday and header styles
- Story complete before moving to the next story when working alone

### Parallel Opportunities

- T003 and T004 can run in parallel because they are in different test files
- After Phase 1, User Story 2 can proceed in parallel with Phase 2 and User Story 1 if two people are working, as long as they do not edit `frontend/src/components/Calendar.tsx` or `frontend/src/styles.css` at the same time
- T013, T014, and T015 run after both stories

---

## Parallel Example: User Story 1

```bash
# Launch both User Story 1 test tasks together:
Task: "Add tests for the 11 federal holiday dates in frontend/tests/holidays.test.ts"
Task: "Add Calendar tests for light pink holidays in frontend/tests/calendar.test.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Demo federal holidays in light pink if ready

### Incremental Delivery

1. Complete Setup + Foundational
2. Add User Story 1 → Test independently → Demo holidays
3. Add User Story 2 → Test independently → Demo weekend headers
4. Finish polish and quickstart validation

### Parallel Team Strategy

With two developers:

1. Both complete Setup
2. Developer A completes Foundational and User Story 1
3. Developer B completes User Story 2 after Setup, coordinating edits to `frontend/src/components/Calendar.tsx` and `frontend/src/styles.css`
4. Both finish polish together

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Do not save holidays or send reminders for them
- Holiday field constraints stay in `data-model.md`; tasks cite `Federal Holiday.name`, `Federal Holiday.date`, and `Federal Holiday.kind` instead of restating those rules
