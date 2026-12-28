---

description: "Task list for Cash In on Company Research"
---

# Tasks: Cash In on Company Research

**Input**: Design documents from `/specs/018-cash-in-company-research/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.md, contracts/ui.md, contracts/flow.md, quickstart.md

**Tests**: Required. Constitution Principle II says every feature needs automated tests, and the spec defines an independent test for each user story. Within each story, write the tests first and check that they fail.

**Organization**: Tasks are grouped by user story, so each story can be built and tested on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story the task belongs to (US1 to US4)
- Paths follow the web app layout in plan.md: `backend/app/`, `backend/tests/`, `frontend/src/`, `frontend/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm this feature uses the existing app and adds no package

- [X] T001 Confirm `backend/requirements.txt` and `frontend/package.json` stay unchanged, and that backend and frontend tests still start from the repo root as in `specs/018-cash-in-company-research/quickstart.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Company matching, reuse fields, and cross-application reads that every story uses

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Add reuse fields in `frontend/src/api.ts` and keep them optional on older items for data-model.md `Reused finding.reused_from_application_id`, data-model.md `Reused finding.reused_from_company`, data-model.md `Reused finding.reused_from_position`, and data-model.md `Reused finding.reused_finished_on`. Do not add a table or column in `backend/app/db.py`
- [X] T003 Add a company-key helper in `backend/app/db.py` that applies data-model.md company-key rules for Trim, Extra spaces, Letter case, and Other differences. Keep today's People company match unchanged
- [X] T004 Add read helpers in `backend/app/db.py` that list applications, finished research runs, and research items across jobs, including data-model.md `Reused finding.application_id` and the source run finish time. Older items with no reuse fields must still load
- [X] T005 [P] Create `backend/tests/test_jobs_cash_in.py` with helpers that save two applications, a finished research run, and company-topic items, and that freeze the local start date used by the 90-day check

**Checkpoint**: Older applications still open, item payloads still load, and existing Jobs tests still start

---

## Phase 3: User Story 1 - Reuse company research for another job at the same company (Priority: P1) 🎯 MVP

**Goal**: A later job at the same company reuses What it does, Recent news, Size, Layoffs, and People you know when that research finished within 90 days. Those searches are skipped. The later job still searches for a recruiter and interview reports, scores fit, and waits for Continue to drafting.

**Independent Test**: Finish research on one saved job within the last 90 days. Save a second job with the same company name, start Research and drafts, and confirm the new job shows the earlier company facts, layoffs, and people the user knows, and that the run log shows those company searches were not repeated. Confirm the new job still searches for a recruiter and interview reports, and still receives a fit result for its own posting. Repeat with company research that finished more than 90 days ago and confirm those company topics are searched again.

### Tests for User Story 1

- [X] T006 [P] [US1] Write backend tests in `backend/tests/test_jobs_cash_in.py` for: the five reusable topics are copied when the source run finished within 90 days; data-model.md `Reused finding.state` stays `approved` or `waiting`; a not-found topic with no incomplete reason is reused; recruiter and interview reports are searched again; fit is scored; drafting does not start; skipped topics add no search; a finish date exactly 90 days earlier is reused; a finish date more than 90 days earlier is searched again; data-model.md `Reused finding.reused_finished_on` stays the original finish date
- [X] T007 [P] [US1] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: a reused company topic and reused People you know still show their saved facts; recruiter, interview reports, and fit still appear for the later job; Continue to drafting stays hidden until the research run ends

### Implementation for User Story 1

- [X] T008 [US1] In `backend/app/jobs_agent.py`, when Research and drafts starts, select reusable topics with the data-model.md reusable-company-topic rules: finished run, no incomplete reason, `approved` or `waiting`, and finished within 90 days. Copy each selected topic onto the later job as data-model.md `Reused finding.id`, data-model.md `Reused finding.application_id`, data-model.md `Reused finding.run_id`, data-model.md `Reused finding.kind`, and data-model.md `Reused finding.state`, and store the four reuse fields. Leave the source item unchanged
- [X] T009 [US1] When People you know is reused, refresh the copy in `backend/app/jobs_agent.py` with the data-model.md People refresh cases. Do not run a people web search. Do not copy email, phone, or notes
- [X] T010 [US1] In `backend/app/jobs_graph.py` and `backend/app/jobs_agent.py`, skip searches for reused topics in both the agent and the standard steps. Still search recruiter and interview reports, still score fit, and still stop before drafting. Log each reused topic with the source job and data-model.md `Reused finding.reused_finished_on`
- [X] T011 [US1] Return the reuse fields from the application summary in `backend/app/api/jobs_agent.py` without changing the research route body. A request while search is not set up still fails as it does today

**Checkpoint**: A later job at the same company reuses recent company research, skips those searches, and still finishes fit for the new posting

---

## Phase 4: User Story 2 - A new company is researched from scratch (Priority: P1)

**Goal**: A job at a company with no reusable research is researched from scratch. A different company name does not receive another company's findings.

**Independent Test**: Save a job at a company with no finished research, start Research and drafts, and confirm the run searches the company, layoffs, people, and the other current research topics. Confirm a job at a differently named company does not receive another company's findings.

### Tests for User Story 2

- [X] T012 [P] [US2] Write backend tests in `backend/tests/test_jobs_cash_in.py` for: no prior research searches company topics from scratch; research for a different company is not copied; names that differ only by the data-model.md company-key Trim, Extra spaces, and Letter case rules do match; names that differ under Other differences do not match; a from-scratch run still waits for approval and sends nothing

### Implementation for User Story 2

- [X] T013 [US2] In `backend/app/jobs_agent.py`, research company topics from scratch when no reusable topic exists for the later job's company key. Do not copy items from a different company key. Keep the current claim checks, approval wait, and search limits

**Checkpoint**: New companies still get a full company search, and another company's research is never copied

---

## Phase 5: User Story 3 - See that earlier research was reused, and keep the first job unchanged (Priority: P2)

**Goal**: The later job shows which earlier job each reused topic came from and when that research finished. Approval state is copied. Approving or discarding on the later job does not change the earlier job. When several jobs hold a topic, the newest kept result is used.

**Independent Test**: Approve company research on the first job within the last 90 days, research a second job at the same company, and confirm the second job names the first job, shows the earlier research date, and shows that reused research as already approved. Leave another reused topic waiting on the first job and confirm it arrives waiting on the second job. Discard a reused layoff finding on the second job and confirm the first job still shows that finding as approved.

### Tests for User Story 3

- [X] T014 [P] [US3] Write backend tests in `backend/tests/test_jobs_cash_in.py` for: data-model.md `Reused finding.reused_from_company`, data-model.md `Reused finding.reused_from_position`, and data-model.md `Reused finding.reused_finished_on` are stored; an approved source arrives approved and a waiting source arrives waiting; approving or discarding the copy leaves the source item unchanged; the newest kept result is copied when two jobs hold the same topic; drafts may use a reused topic that arrived approved
- [X] T015 [P] [US3] Write frontend tests in `frontend/tests/jobs_agent.test.tsx` for: the line `Reused from {company}, {position}. Researched {date}.`; Approved and Waiting for approval on reused topics; recruiter, interview reports, and fit show no reused line; Approve and Discard on a waiting copy call the existing item action; the reused line wraps at a narrow width

### Implementation for User Story 3

- [X] T016 [US3] In `frontend/src/components/JobsAgent.tsx`, show the reused line on company topics and People you know from data-model.md `Reused finding.reused_from_company`, data-model.md `Reused finding.reused_from_position`, and data-model.md `Reused finding.reused_finished_on`. Show the copied approval label. Do not show the reused line on recruiter, interview reports, or fit. Reuse the current cards. Keep the panel usable at 375px and 1440px, with the line readable and not relying on color alone
- [X] T017 [US3] Keep approve and discard in `backend/app/api/jobs_agent.py` scoped to the later job's item. Drafting in `backend/app/jobs_agent.py` uses approved research on that job, including a reused topic that arrived approved

**Checkpoint**: The user can see where reused research came from, and a choice on the later job does not change the earlier job

---

## Phase 6: User Story 4 - Research only the company topics that were never finished (Priority: P3)

**Goal**: Keep approved or waiting company research that finished within 90 days. Search again when a topic was incomplete, never researched, discarded with no other kept result, older than 90 days, or taken only from a run that did not finish.

**Independent Test**: Finish a company research run that left Layoffs incomplete, then research a second job at that company. Confirm the finished company topics are reused and Layoffs is searched for the new job. Discard Layoffs on the first job, research the second job, and confirm Layoffs is searched again and the discarded result is not copied. Cancel a first research run before it finishes, research a second job at that company, and confirm the second job researches the company from scratch.

### Tests for User Story 4

- [X] T018 [P] [US4] Write backend tests in `backend/tests/test_jobs_cash_in.py` for: an incomplete topic is searched again while finished topics are reused; a discarded topic is not copied and is searched again when no other job has a kept result; the newest job's discard does not block an older kept result within 90 days; `running`, `cancelled`, `failed`, and `time_limit` runs are not sources; a rerun on the later job searches a topic that job discarded and does not search topics still kept on that job; deleting the source job leaves an already copied item on the later job

### Implementation for User Story 4

- [X] T019 [US4] In `backend/app/jobs_agent.py`, ignore discarded items and runs that are not `finished`. If the newest kept result for a topic is missing, incomplete, or older than 90 days, search that topic again. On a rerun, keep topics still approved or waiting on the later job when data-model.md `Reused finding.reused_finished_on` is still within 90 days, and search again only topics that job discarded

**Checkpoint**: Reuse does not freeze a gap, a discard, or an unfinished earlier run

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Confirm unchanged areas and the full validation guide

- [X] T020 [P] Confirm existing tests in `backend/tests/test_jobs.py`, `backend/tests/test_jobs_agent.py`, and `frontend/tests/jobs.test.tsx` still pass, and that EDD, exports, People, and Money results are unchanged
- [X] T021 Run the automated commands and the manual checks in `specs/018-cash-in-company-research/quickstart.md` on a throwaway `LAIDOFF_DATA_DIR`. Confirm an older application still opens, and that its research is reused only when it finished within the last 90 days

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational. This is the MVP
- **User Story 2 (Phase 4)**: Depends on Foundational and on the reuse selection from US1, so a new company can be shown not to reuse
- **User Story 3 (Phase 5)**: Depends on US1 copies existing, so the reused line and copied approval have data to show
- **User Story 4 (Phase 6)**: Depends on US1 selection and copying, then narrows which earlier results are skipped
- **Polish (Phase 7)**: Depends on the stories being implemented

### User Story Dependencies

- **User Story 1 (P1)**: Starts after Foundational. No dependency on later stories
- **User Story 2 (P1)**: Starts after US1 selection exists. Independently tested with a new company and a different company name
- **User Story 3 (P2)**: Starts after US1 copies exist. Independently tested by approving, waiting, and discarding reused topics
- **User Story 4 (P3)**: Starts after US1. Independently tested with incomplete, discarded, and unfinished earlier research

### Within Each User Story

- Tests are written and fail before implementation
- Selection and copy before search skipping
- Backend reuse fields before the frontend reused line
- Story complete before moving to the next priority

### Parallel Opportunities

- T005 can run beside T002 through T004 after the test file path is chosen
- T006 and T007 can run in parallel
- T012 can be written while US1 implementation finishes, and fails until T013
- T014 and T015 can run in parallel
- T018 can be written before T019
- T020 can run beside the quickstart command setup in T021

---

## Parallel Example: User Story 1

```bash
# Write both failing test sets together:
Task: "Backend reuse tests in backend/tests/test_jobs_cash_in.py"
Task: "Frontend later-job research tests in frontend/tests/jobs_agent.test.tsx"
```

## Parallel Example: User Story 3

```bash
# Write both failing test sets together:
Task: "Backend approval-copy tests in backend/tests/test_jobs_cash_in.py"
Task: "Frontend reused-line tests in frontend/tests/jobs_agent.test.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. Stop and validate the US1 independent test
5. A later job at the same company reuses recent company research

### Incremental Delivery

1. Setup and Foundational
2. User Story 1: reuse recent company research
3. User Story 2: new companies still search from scratch
4. User Story 3: show the source job and keep the earlier job unchanged
5. User Story 4: search again for gaps, discards, and unfinished runs
6. Polish: existing Jobs tests and the quickstart

### Parallel Team Strategy

This feature is one research path. After Foundational, one person can take backend reuse while another writes the frontend reused line for User Story 3, but User Story 3 display needs the copied fields from User Story 1.

---

## Notes

- [P] tasks use different files and do not depend on an unfinished task
- [Story] labels map tasks to US1 through US4
- Every constrained data-model field used by a task is cited as `data-model.md` plus the field name
- Commit after each task or logical group only if the user asks
- Stop at each checkpoint and validate that story on its own
