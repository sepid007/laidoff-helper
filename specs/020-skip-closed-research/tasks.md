---

description: "Task list for Skip Closed Research Sections"
---

# Tasks: Skip Closed Research Sections

**Input**: Design documents from `/specs/020-skip-closed-research/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.md, contracts/ui.md, contracts/flow.md, quickstart.md

**Tests**: Required. Constitution Principle II says every feature needs automated tests, the spec defines an independent test for each user story, and spec.md Assumptions says automated tests will cover approved empty results, discarded empty results, approved findings, discarded findings, waiting sections, and failed sections. Within each story, write the tests first and check that they fail.

**Organization**: Tasks are grouped by user story, so each story can be built and tested on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story the task belongs to (US1 to US3)
- Paths follow the web app layout in plan.md: `backend/app/`, `backend/tests/`, `frontend/src/`, `frontend/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm this feature uses the existing app and adds no package

- [x] T001 Confirm `backend/requirements.txt` and `frontend/package.json` stay unchanged, and that backend and frontend tests still start from the repo root as in `specs/020-skip-closed-research/quickstart.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Closed-section lookup and item keeping that every later research path uses

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T002 Add a closed-section lookup in `backend/app/jobs_cash_in.py` that reads this job's research items, including discarded items, and returns the closed sections from data-model.md `Research section` kinds and topics: What it does, Recent news, Size, Layoffs, Interview reports, Recruiter, and People you know. A section is closed only for data-model.md `Closed research section` rules `Approved findings`, `Approved Nothing found`, `Discarded findings`, and `Discarded Nothing found`. Do not add a table or column in `backend/app/db.py`
- [x] T003 Keep approved and discarded research items when Research and drafts starts in `backend/app/jobs_agent.py`, following data-model.md `Later research run` steps 1, 2, and 3. Waiting research items are still removed. Fit items stay on their current rerun path
- [x] T004 [P] Include discarded research sections in the application summary in `backend/app/api/jobs_agent.py`, as `specs/020-skip-closed-research/contracts/api.md` requires. Keep other discarded drafts hidden. Keep `waiting_count` as the count of waiting items a later run will replace
- [x] T005 [P] Confirm `frontend/src/api.ts` already allows research item `state` values `waiting`, `approved`, and `discarded` from data-model.md `Research section`. Add only a missing type if a discarded research item cannot be read today

**Checkpoint**: A discarded or approved research item can be found on the same job, and existing Jobs tests still start

---

## Phase 3: User Story 1 - Do not search a research section the user already closed (Priority: P1) 🎯 MVP

**Goal**: A later Research and drafts run on the same job does not search a section the user already approved or discarded, including Nothing found. The closed result stays as the user left it. At least one still-open research section is still searched.

**Independent Test**: Finish research on a saved job where Layoffs is Nothing found. Discard Layoffs, run Research and drafts again, and confirm Layoffs is not searched and stays discarded. Repeat with Layoffs approved while empty, and confirm Layoffs is not searched and stays approved as Nothing found. Confirm at least one still-open research section is searched on that later run.

### Tests for User Story 1

- [x] T006 [P] [US1] Write backend tests in `backend/tests/test_jobs_agent.py` and `backend/tests/test_jobs_graph.py` for: discarded Nothing found Layoffs is not searched on a later run and does not return as waiting, matching data-model.md `Closed research section.Discarded Nothing found`; approved Nothing found Layoffs is not searched and stays approved, matching data-model.md `Closed research section.Approved Nothing found`; approved findings stay unchanged and are not searched again, matching data-model.md `Closed research section.Approved findings`; discarded findings do not reappear, matching data-model.md `Closed research section.Discarded findings`; a later run that closes one section still searches a still-open section; a skipped closed search does not add to searches used
- [x] T007 [P] [US1] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: an approved empty research section still shows Nothing found and Approved after a later run; a discarded research section does not come back as a waiting Approve or Discard card

### Implementation for User Story 1

- [x] T008 [US1] In `backend/app/jobs_agent.py`, skip closed sections in the standard research steps, section searching marks, and missing-topic fill. Follow data-model.md `Later research run` steps 4 and 5. Do not save a new waiting item for a closed section. Keep skipped closed searches from adding to searches used
- [x] T009 [US1] In `backend/app/jobs_graph.py` and `backend/app/jobs_tools.py`, treat this job's closed sections as covered for the agent: do not search or record them, and do not save a new waiting item for an approved or discarded topic. Update the agent instruction in `backend/app/jobs_graph.py` so it no longer allows a new waiting item for an approved research section. Tell the agent which sections are closed
- [x] T010 [US1] Keep cash-in reuse from other jobs in `backend/app/jobs_cash_in.py`, then apply this job's closed-section skip so a topic closed on this job is not searched on this job, as data-model.md Relationships requires. A discard on one job must not close that topic on a different job, matching data-model.md `Closed research section.Other job`
- [x] T011 [US1] Log each skipped closed section in `backend/app/jobs_agent.py` or `backend/app/jobs_graph.py` as a non-search step, naming the section and that it was already approved or discarded

**Checkpoint**: Approving or discarding a research section, including empty Layoffs, stops that search on the next Research and drafts run for the same job

---

## Phase 4: User Story 2 - Search again only while Approve or Discard is still open (Priority: P1)

**Goal**: Waiting, failed, and never-searched research sections are still searched. Retry still searches only a failed section. The page still warns that waiting items will be replaced.

**Independent Test**: Leave Layoffs waiting for approval, run Research and drafts again, and confirm Layoffs is searched again and the earlier waiting Layoffs result is replaced. Fail one research section, run research again, and confirm that failed section is searched. Retry the failed section and confirm only that section is searched.

### Tests for User Story 2

- [x] T012 [P] [US2] Write backend tests in `backend/tests/test_jobs_agent.py` for: a waiting section is searched again and replaced, matching data-model.md `Closed research section.Waiting`; a failed section is searched on a later full run, matching data-model.md `Closed research section.Failed`; a never-searched section is searched, matching data-model.md `Closed research section.Never searched`; Retry searches only that failed section; Retry on a closed section is refused and starts no search, matching data-model.md `Retry`
- [x] T013 [P] [US2] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: starting Research and drafts while waiting items exist still asks for confirmation and still says how many waiting items will be replaced; a failed section still shows Retry; a waiting section still shows Approve and Discard

### Implementation for User Story 2

- [x] T014 [US2] Keep waiting, failed, and never-searched sections open in the closed-section lookup in `backend/app/jobs_cash_in.py` and in the later research run in `backend/app/jobs_agent.py`, following data-model.md `Closed research section` rules `Waiting`, `Failed`, and `Never searched`
- [x] T015 [US2] In `backend/app/jobs_agent.py` and `backend/app/api/jobs_agent.py`, keep Retry for a failed section only. Refuse Retry when the section is approved or discarded, matching data-model.md `Retry`. Do not add Retry for People you know
- [x] T016 [US2] Keep the waiting-item confirmation in `frontend/src/components/JobsAgent.tsx`. The warning may also say that approved and discarded research sections stay as they are, as `specs/020-skip-closed-research/contracts/ui.md` allows

**Checkpoint**: A later run still searches every research section that is waiting, failed, or never searched, and Retry still works only for a failed section

---

## Phase 5: User Story 3 - Keep closed sections visible and unchanged after a later search (Priority: P2)

**Goal**: After a later research run, approved sections stay visible and unchanged, discarded sections stay visible as Discarded, and newly searched sections still show a source and date. One closed section does not block the others. If every research section is closed, none of them are searched.

**Independent Test**: Approve Size, discard Layoffs after Nothing found, leave Recruiter waiting, then run Research and drafts again. Confirm Size stays approved with the same findings, Layoffs stays discarded and is not searched, Recruiter is searched again, and each newly shown Recruiter result still has a source and date.

### Tests for User Story 3

- [x] T017 [P] [US3] Write backend tests in `backend/tests/test_jobs_agent.py` and `backend/tests/test_jobs_cash_in.py` for: approved Size keeps the same findings, sources, and dates after a later run; discarded Nothing found Layoffs is not shown as a new waiting result; one closed section does not stop an open Recruiter search; newly shown results still have a source and date; when every research section is closed, the later run searches none of them; discarding Layoffs on one job does not stop a later job from researching Layoffs; fit still runs on a later research run
- [x] T018 [P] [US3] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: an approved section still shows Approved with its source and date; an approved Nothing found section shows Nothing found and Approved; a discarded section shows Discarded and does not show Approve, Discard, or Retry; a newly searched section still waits for approval with a source link and a date

### Implementation for User Story 3

- [x] T019 [US3] Show closed research sections in `frontend/src/components/JobsAgent.tsx` as `specs/020-skip-closed-research/contracts/ui.md` requires: Approved stays Approved, including approved Nothing found; Discarded shows Discarded with no Approve, Discard, or Retry; waiting and failed sections keep their current actions. Reuse the existing research cards and shared buttons
- [x] T020 [US3] Keep source links and dates on newly shown research results in `frontend/src/components/JobsAgent.tsx`. A searched section with no usable source still says Nothing found. A failed searched section still says Failed and offers Retry
- [x] T021 [US3] Leave fit scoring, cover letters, resume comparison, referral requests, and practice questions on their current paths in `backend/app/jobs_agent.py` and `frontend/src/components/JobsAgent.tsx`. Follow data-model.md `Later research run` step 6 and still score fit. Do not skip fit because research sections are closed

**Checkpoint**: After a later run, closed sections remain visible as the user left them, and open sections still finish with sources and dates

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Compatibility, earlier cash-in rerun behavior, and the full local check

- [x] T022 Update the cash-in same-job discard rerun check in `backend/tests/test_jobs_cash_in.py` so a discarded reused topic on that same job is not searched again, while a later job at the same company can still research a topic discarded on an earlier job
- [x] T023 [P] Confirm existing rerun, research, cash-in, EDD, People, and Money tests still pass from `backend/tests/` and `frontend/tests/`
- [x] T024 Run the automated commands in `specs/020-skip-closed-research/quickstart.md`: `.venv/bin/python -m pytest backend/tests -q` and, in `frontend/`, `npx vitest run` and `npx tsc --noEmit`
- [x] T025 Check the Jobs research panel at 375px and 1440px against `specs/020-skip-closed-research/contracts/ui.md`, using a throwaway data folder from `specs/020-skip-closed-research/quickstart.md`. Do not use the real Jobs data folder. Leave the usual local servers running

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User Story 1 and User Story 2 are both P1. Build User Story 1 first, because User Story 2 keeps open sections searchable after closed sections are skipped
  - User Story 3 depends on User Story 1 skip behavior and User Story 2 open-section behavior
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - Uses the closed-section lookup from Phase 2 and should stay independently testable
- **User Story 3 (P2)**: Depends on User Story 1 and User Story 2 so closed sections are skipped and open sections still search, then keeps those closed sections visible

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Closed-section lookup before skip behavior
- Skip behavior before UI labels
- Core implementation before integration
- Story complete before moving to the next story in this feature

### Parallel Opportunities

- T004 and T005 can run in parallel after T002
- T006 and T007 can run in parallel
- T012 and T013 can run in parallel
- T017 and T018 can run in parallel
- T023 can run in parallel with other polish checks after the stories are done

---

## Parallel Example: User Story 1

```bash
# Launch both User Story 1 test tasks together:
Task: "Write backend tests in backend/tests/test_jobs_agent.py and backend/tests/test_jobs_graph.py for closed Layoffs reruns"
Task: "Write frontend tests in frontend/tests/jobs_agent.test.tsx for approved empty and discarded research sections"
```

---

## Parallel Example: User Story 2

```bash
# Launch both User Story 2 test tasks together:
Task: "Write backend tests in backend/tests/test_jobs_agent.py for waiting, failed, never-searched, and Retry"
Task: "Write frontend tests in frontend/tests/jobs_agent.test.tsx for the waiting warning and Retry"
```

---

## Parallel Example: User Story 3

```bash
# Launch both User Story 3 test tasks together:
Task: "Write backend tests in backend/tests/test_jobs_agent.py and backend/tests/test_jobs_cash_in.py for visible closed sections and other jobs"
Task: "Write frontend tests in frontend/tests/jobs_agent.test.tsx for Approved, Discarded, and source links"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently with an empty Layoffs discard and an empty Layoffs approval
5. Demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Demo (MVP)
3. Add User Story 2 → Test independently → Demo
4. Add User Story 3 → Test independently → Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2 after the closed-section lookup exists
3. User Story 3 follows after User Story 1 and User Story 2

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, searching a closed section on any research path
