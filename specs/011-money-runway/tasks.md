# Tasks: Money Runway

**Input**: Design documents from `/specs/011-money-runway/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Automated tests are required by the constitution and by the known-answer checks in the spec. Write the tests first and confirm they fail before implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (for example, US1, US2)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Add the Money dependencies and the empty local key placeholder

- [X] T001 [P] Add `pypdf` and `python-docx` to `backend/requirements.txt`
- [X] T002 [P] Add an empty `OPENAI_API_KEY=` placeholder to `.env.example`, with no secret value

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared Money storage, models, profile gate, and exclusive navigation that every story depends on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Create Money SQLite tables and the profile-gated read helpers in `backend/app/db.py`, using `Money Settings.savings_cents`, `Money Settings.week_count`, `Severance Payment.amount_cents`, `Severance Payment.pay_date`, `Unemployment Benefit.weekly_amount_cents`, `Unemployment Benefit.start_date`, `Unemployment Benefit.end_date`, `Other Income.amount_cents`, `Other Income.arrives_on`, `Bill.amount_cents`, `Bill.due_date`, `Bill.frequency`, `Bill.lender`, `Bill.priority`, `Spending.category`, `Spending.name`, `Spending.amount_cents`, `Spending.frequency`, `Spending.paid_on`, `Spending.can_cut`, `Spending.counts_in_runway`, `Spending.cut_confirmed`, `Money Document.original_name`, `Money Document.stored_name`, `Money Document.content_type`, `Money Document.size_bytes`, `Money Document.uploaded_at`, `Hardship Draft.bill_id`, `Hardship Draft.reason`, `Hardship Draft.request_kind`, `Hardship Draft.duration`, `Hardship Draft.body`, and `Hardship Draft.updated_at` from `data-model.md`
- [X] T004 Add Money request and response models in `backend/app/models.py`, using the same `data-model.md` fields cited in T003, plus `Amount Suggestion.target`, `Amount Suggestion.amount_cents`, `Amount Suggestion.source_line`, `Amount Suggestion.document_name`, `Runway Result.includes_unemployment`, `Runway Result.week_count`, `Runway Result.weeks_covered`, `Runway Result.runs_out_on`, `Runway Result.short_weeks`, `Runway Result.message`, `What-if Change.bill_id`, `What-if Change.action`, `What-if Change.amount_cents`, `What-if Change.due_date`, `What-if Change.frequency`, `What-if Change.lender`, `What-if Change.priority`, `Monthly Savings.spending_id`, `Monthly Savings.monthly_cents`, and `Monthly Savings.cut_confirmed` from `data-model.md`
- [X] T005 Add the profile-gated `GET /api/money` route in `backend/app/api/money.py` and register that router in `backend/app/main.py`
- [X] T006 Add the Money link in `frontend/src/components/NavBar.tsx` and show only the Money section for `#money` in `frontend/src/App.tsx`

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - See how long the money lasts (Priority: P1) 🎯 MVP

**Goal**: The user opens Money, saves savings, week count, severance, unemployment, other income, and bills, and sees weeks covered, the run-out date, and short weeks, both with unemployment and without it.

**Independent Test**: Enter a known set of savings, income, and bills, and confirm the weeks covered, run-out date, and short weeks match the known answers, both with and without unemployment. Confirm a can-wait bill does not change that result.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T007 [P] [US1] Add pytest coverage in `backend/tests/test_money.py` for saving Money details, known runway answers including zero income, unemployment ending, and late severance, a can-wait bill that does not change the runway, the same result on a second calculation, a missing or invalid week count, both unemployment results, and the disclaimer, using `Money Settings.savings_cents`, `Money Settings.week_count`, `Severance Payment.amount_cents`, `Severance Payment.pay_date`, `Unemployment Benefit.weekly_amount_cents`, `Unemployment Benefit.start_date`, `Unemployment Benefit.end_date`, `Other Income.amount_cents`, `Other Income.arrives_on`, `Bill.amount_cents`, `Bill.due_date`, `Bill.frequency`, `Bill.lender`, `Bill.priority`, `Runway Result.includes_unemployment`, `Runway Result.week_count`, `Runway Result.weeks_covered`, `Runway Result.runs_out_on`, `Runway Result.short_weeks`, and `Runway Result.message` from `data-model.md`
- [X] T008 [P] [US1] Add Vitest coverage in `frontend/tests/money.test.tsx` for exclusive Money navigation, saved Money details shown again, both runway results, a visible can-wait bill, and `Estimate only, not financial advice.`

### Implementation for User Story 1

- [X] T009 [US1] Implement the week-by-week runway calculator in `backend/app/money_calc.py`, using `Runway Result.includes_unemployment`, `Runway Result.week_count`, `Runway Result.weeks_covered`, `Runway Result.runs_out_on`, `Runway Result.short_weeks`, and `Runway Result.message` from `data-model.md`, and the week rules in `specs/011-money-runway/research.md`
- [X] T010 [US1] Save and return settings, severance payments, unemployment, other income, and bills in `backend/app/db.py` and `backend/app/api/money.py`, using `Money Settings.savings_cents`, `Money Settings.week_count`, `Severance Payment.amount_cents`, `Severance Payment.pay_date`, `Unemployment Benefit.weekly_amount_cents`, `Unemployment Benefit.start_date`, `Unemployment Benefit.end_date`, `Other Income.amount_cents`, `Other Income.arrives_on`, `Bill.amount_cents`, `Bill.due_date`, `Bill.frequency`, `Bill.lender`, and `Bill.priority` from `data-model.md`
- [X] T011 [US1] Implement `POST /api/money/runway` in `backend/app/api/money.py` so it calculates only the chosen weeks, leaves can-wait bills out, returns both unemployment results, and includes `Estimate only, not financial advice.`, using `Runway Result.includes_unemployment`, `Runway Result.week_count`, `Runway Result.weeks_covered`, `Runway Result.runs_out_on`, `Runway Result.short_weeks`, and `Runway Result.message` from `data-model.md`
- [X] T012 [US1] Add Money API client functions for settings, income, bills, and runway in `frontend/src/api.ts`
- [X] T013 [US1] Build the Money runway forms and results in `frontend/src/components/Money.tsx`, reusing `frontend/src/components/shared/Panel.tsx`, `frontend/src/components/shared/Field.tsx`, `frontend/src/components/shared/Button.tsx`, and `frontend/src/components/shared/StatusMessage.tsx`
- [X] T014 [US1] Style the Money section so it stays usable at 375px and 1440px in `frontend/src/styles.css`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Try a bill change without saving it (Priority: P1)

**Goal**: The user changes, pauses, or removes a bill as a what-if and sees the new runway. Saved bills stay unchanged.

**Independent Test**: Pause one must-pay bill, confirm the runway changes, then leave the what-if and confirm the saved bill is unchanged.

### Tests for User Story 2

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T015 [P] [US2] Add pytest coverage in `backend/tests/test_money.py` for a what-if change, pause, and removal that update the runway and leave saved bills unchanged, using `What-if Change.bill_id`, `What-if Change.action`, `What-if Change.amount_cents`, `What-if Change.due_date`, `What-if Change.frequency`, `What-if Change.lender`, and `What-if Change.priority` from `data-model.md`
- [X] T016 [P] [US2] Add Vitest coverage in `frontend/tests/money.test.tsx` for a what-if bill change, the updated runway, and clearing the what-if

### Implementation for User Story 2

- [X] T017 [US2] Apply request-only what-if changes in `backend/app/money_calc.py` and `backend/app/api/money.py` without writing saved bills, using `What-if Change.bill_id`, `What-if Change.action`, `What-if Change.amount_cents`, `What-if Change.due_date`, `What-if Change.frequency`, `What-if Change.lender`, and `What-if Change.priority` from `data-model.md`
- [X] T018 [US2] Add what-if change, pause, remove, and clear controls in `frontend/src/components/Money.tsx` and the what-if request in `frontend/src/api.ts`

**Checkpoint**: User Stories 1 and 2 should both work independently

---

## Phase 5: User Story 3 - Find spending that can be cut (Priority: P1)

**Goal**: The user answers spending questions, sees monthly savings from can-cut items, and confirms a cut. A confirmed cut changes the runway only when that spending was counted there.

**Independent Test**: Answer the spending questions, mark one subscription as can-cut, count it in the runway, and confirm Money shows that item and the savings from cutting it. Confirm the saved runway does not change until the user confirms the cut, and that confirming the cut then removes that spending from the runway.

### Tests for User Story 3

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T019 [P] [US3] Add pytest coverage in `backend/tests/test_money.py` for saved spendings, a known monthly cut amount, an unconfirmed cut that leaves the runway unchanged, a confirmed counted cut that leaves the runway, and a confirmed uncounted cut that leaves the runway unchanged, using `Spending.category`, `Spending.name`, `Spending.amount_cents`, `Spending.frequency`, `Spending.paid_on`, `Spending.can_cut`, `Spending.counts_in_runway`, `Spending.cut_confirmed`, `Monthly Savings.spending_id`, `Monthly Savings.monthly_cents`, and `Monthly Savings.cut_confirmed` from `data-model.md`
- [X] T020 [P] [US3] Add Vitest coverage in `frontend/tests/money.test.tsx` for the six spending questions, a skipped question that saves nothing, can-cut monthly savings, and cut confirmation

### Implementation for User Story 3

- [X] T021 [US3] Save spendings, confirm cuts, and return monthly savings in `backend/app/db.py` and `backend/app/api/money.py`, using `Spending.category`, `Spending.name`, `Spending.amount_cents`, `Spending.frequency`, `Spending.paid_on`, `Spending.can_cut`, `Spending.counts_in_runway`, `Spending.cut_confirmed`, `Monthly Savings.spending_id`, `Monthly Savings.monthly_cents`, and `Monthly Savings.cut_confirmed` from `data-model.md`
- [X] T022 [US3] Include counted spendings that are not confirmed as cut in `backend/app/money_calc.py`, using `Spending.amount_cents`, `Spending.frequency`, `Spending.paid_on`, `Spending.counts_in_runway`, and `Spending.cut_confirmed` from `data-model.md`
- [X] T023 [US3] Add spending questions, can-cut savings, and cut confirmation in `frontend/src/components/Money.tsx` and `frontend/src/api.ts`

**Checkpoint**: User Stories 1, 2, and 3 should all work independently

---

## Phase 6: User Story 4 - Review suggested amounts from a document (Priority: P2)

**Goal**: The user uploads a Money document or chooses a termination file, reviews suggested amounts with source lines, and saves nothing until confirmation. Account numbers are hidden before the model call.

**Independent Test**: Use a new upload and an existing termination file, each with a known amount and source line. Confirm each suggestion shows that line, reject one, and confirm the saved Money details did not change. Then confirm a suggestion and confirm it is saved.

### Tests for User Story 4

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T024 [P] [US4] Add pytest coverage in `backend/tests/test_money.py` with a fake model for a Money upload and a termination file, source lines, no save before confirmation, rejection, confirmation, no usable text, account-number hiding, and writing help that is not set up, using `Money Document.size_bytes`, `Amount Suggestion.target`, `Amount Suggestion.amount_cents`, `Amount Suggestion.source_line`, and `Amount Suggestion.document_name` from `data-model.md`
- [X] T025 [P] [US4] Add Vitest coverage in `frontend/tests/money.test.tsx` for suggestion review, the source line, reject, and confirm

### Implementation for User Story 4

- [X] T026 [US4] Extract local text from Money uploads and termination files in `backend/app/money_text.py`, using `Money Document.original_name`, `Money Document.stored_name`, `Money Document.content_type`, and `Money Document.size_bytes` from `data-model.md`
- [X] T027 [US4] Hide account numbers and call `gpt-6-luna` through a replaceable fake in `backend/app/money_ai.py`, reading `OPENAI_API_KEY` from the environment
- [X] T028 [US4] Add Money document upload, suggestion, and confirm routes in `backend/app/api/money.py`, saving a suggestion only after confirmation, using `Amount Suggestion.target`, `Amount Suggestion.amount_cents`, `Amount Suggestion.source_line`, and `Amount Suggestion.document_name` from `data-model.md`
- [X] T029 [US4] Add document choice, suggestion review, reject, and confirm in `frontend/src/components/Money.tsx` and `frontend/src/api.ts`

**Checkpoint**: User Story 4 should be testable with a fake model and without a real key

---

## Phase 7: User Story 5 - Read an explanation of the results (Priority: P2)

**Goal**: The user asks for an explanation of the runway. The explanation uses only the calculated numbers.

**Independent Test**: Calculate a known runway, request an explanation, and confirm the explanation uses only those calculated numbers and does not add new amounts.

### Tests for User Story 5

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T030 [P] [US5] Add pytest coverage in `backend/tests/test_money.py` with a fake model for an explanation that uses only calculated numbers, a rejected explanation that adds an amount or date, account-number hiding, and writing help that is not set up, using `Runway Result.weeks_covered`, `Runway Result.runs_out_on`, `Runway Result.short_weeks`, `Runway Result.message`, and `Runway Result.includes_unemployment` from `data-model.md`
- [X] T031 [P] [US5] Add Vitest coverage in `frontend/tests/money.test.tsx` for requesting and showing a runway explanation

### Implementation for User Story 5

- [X] T032 [US5] Implement `POST /api/money/explain` in `backend/app/api/money.py` and `backend/app/money_ai.py` so the request sends only calculated results and a reply that adds an amount or date is not returned, using `Runway Result.weeks_covered`, `Runway Result.runs_out_on`, `Runway Result.short_weeks`, `Runway Result.message`, and `Runway Result.includes_unemployment` from `data-model.md`
- [X] T033 [US5] Add the explanation request and display in `frontend/src/components/Money.tsx` and `frontend/src/api.ts`

**Checkpoint**: User Story 5 should be testable from a known calculated runway

---

## Phase 8: User Story 6 - Draft a hardship request (Priority: P2)

**Goal**: The user chooses a bill and drafts a hardship request from their own facts. The user can edit the draft. The helper does not send it.

**Independent Test**: Choose a saved bill, enter a reason, a request, and a length of time, and confirm the draft contains those facts and no invented amounts or dates. Confirm the helper does not send the letter.

### Tests for User Story 6

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T034 [P] [US6] Add pytest coverage in `backend/tests/test_money.py` with a fake model for a hardship draft that includes the user's reason, request, duration, and lender, rejects an invented amount or date, hides account numbers, saves edited text, and does not send the letter, using `Hardship Draft.bill_id`, `Hardship Draft.reason`, `Hardship Draft.request_kind`, `Hardship Draft.duration`, and `Hardship Draft.body` from `data-model.md`
- [X] T035 [P] [US6] Add Vitest coverage in `frontend/tests/money.test.tsx` for drafting, editing, and the absence of a send control

### Implementation for User Story 6

- [X] T036 [US6] Implement hardship draft creation and edit in `backend/app/api/money.py`, `backend/app/db.py`, and `backend/app/money_ai.py`, using `Hardship Draft.bill_id`, `Hardship Draft.reason`, `Hardship Draft.request_kind`, `Hardship Draft.duration`, and `Hardship Draft.body` from `data-model.md`
- [X] T037 [US6] Add hardship draft, edit, and keep controls in `frontend/src/components/Money.tsx` and `frontend/src/api.ts`, with no send control

**Checkpoint**: All user stories should now be independently functional

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Confirm Money works with the rest of the app and matches the quickstart

- [X] T038 Run the backend tests in `backend/tests/test_money.py` and the frontend tests in `frontend/tests/money.test.tsx`
- [X] T039 Confirm Money stays usable at 375px and 1440px in `frontend/src/components/Money.tsx` and `frontend/src/styles.css`
- [X] T040 Run the validation steps in `specs/011-money-runway/quickstart.md`
- [X] T041 Confirm `.env` stays untracked, `.env.example` has no secret value, and `backend/app/api/money.py` has no bank connection, letter send, or investment advice

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User Story 2 and User Story 3 also depend on the User Story 1 runway
  - User Story 4 depends on User Story 1 Money fields, and on User Story 3 when a suggestion targets a spending amount
  - User Story 5 depends on the User Story 1 calculated runway
  - User Story 6 depends on User Story 1 saved bills
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Depends on User Story 1 saved bills and runway calculation
- **User Story 3 (P1)**: Depends on User Story 1 runway calculation
- **User Story 4 (P2)**: Depends on User Story 1 Money fields. Spending-amount confirmation also depends on User Story 3
- **User Story 5 (P2)**: Depends on User Story 1 calculated results
- **User Story 6 (P2)**: Depends on User Story 1 saved bills

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Storage and models before endpoints
- Calculator before runway display
- Story complete before moving to the next priority when working alone

### Parallel Opportunities

- T001 and T002 can run in parallel
- Within each user story, the backend test task and the frontend test task can run in parallel
- User Story 5 and User Story 6 can proceed in parallel after User Story 1 only if two people coordinate edits to `backend/app/api/money.py`, `backend/tests/test_money.py`, `frontend/src/components/Money.tsx`, `frontend/src/api.ts`, and `frontend/tests/money.test.tsx`

---

## Parallel Example: User Story 1

```bash
# Launch both User Story 1 test tasks together:
Task: "Add pytest coverage in backend/tests/test_money.py for known runway answers"
Task: "Add Vitest coverage in frontend/tests/money.test.tsx for exclusive Money navigation and the disclaimer"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Demo the Money runway if ready

### Incremental Delivery

1. Complete Setup + Foundational
2. Add User Story 1 → Test independently → Demo the runway
3. Add User Story 2 → Test independently → Demo what-if
4. Add User Story 3 → Test independently → Demo spending cuts
5. Add User Story 4 → Test independently → Demo suggestions
6. Add User Story 5 → Test independently → Demo the explanation
7. Add User Story 6 → Test independently → Demo the hardship draft
8. Finish polish and quickstart validation

### Parallel Team Strategy

With two developers:

1. Both complete Setup and Foundational
2. Developer A completes User Story 1, then User Story 2 and User Story 3
3. After User Story 1, Developer B can start User Story 5 or User Story 6 only while coordinating the shared Money files
4. Both finish User Story 4, polish, and quickstart validation

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Use a fake model in tests. Do not call the real model from the test command
- Field constraints stay in `data-model.md`. Tasks cite those `Entity.field` names instead of restating the rules
- The runway calculation stays in code. The model is used only for suggestions, explanations, and hardship drafts
