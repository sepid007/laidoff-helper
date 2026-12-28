# Implementation Plan: Cash In on Company Research

**Branch**: `018-cash-in-company-research` | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

When the user researches a later job at a company researched within the last 90 days, keep What it does, Recent news, Size, Layoffs, and People you know instead of searching those topics again. Copy the newest approved or waiting result onto the later job, keep the earlier job unchanged, and still search for a recruiter and interview reports, score fit, and wait for Continue to drafting. A new company, a discarded topic with no other kept result, or research older than 90 days is searched again.

Technical approach: at the start of the existing research run, select reusable topics from finished runs, copy them onto the later application, and mark those topics covered so the agent and the standard steps skip them. Store the source job and original finish date on the copied item. Refresh reused people from the saved People list without a web search. Details are in [research.md](./research.md).

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x

**Primary Dependencies**: Existing FastAPI, React, Vite, SQLite, LangGraph, `langchain-openai`, and the current writing and search services. No new packages.

**Storage**: Existing SQLite. Add reuse fields inside existing research item data. No new table. See [data-model.md](./data-model.md).

**Testing**: pytest with the existing fakes, scripted model, and clock. Vitest for the reused line, copied approval state, and unchanged approval actions. No network in automated tests.

**Target Platform**: Local macOS 12.5, localhost only, no Docker

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**:
- Choosing reusable topics is a local lookup across the user's applications and stays within the current research start.
- A reused topic spends no search. The run keeps the current 10-minute, 15-search, and 60-action limits for searches that still run.

**Constraints**:
- Reuse only What it does, Recent news, Size, Layoffs, and People you know.
- Reuse only approved or waiting results from a finished run within 90 days.
- The earlier job's research and approval choices stay unchanged.
- A recruiter, interview reports, fit, and posting checks still run for the later job.
- Drafting still starts only after Continue to drafting and uses only approved research on that job.
- EDD, exports, People records, and Money stay unchanged.
- Nothing is applied or sent. WCAG AA, usable at 375px and 1440px.
- No secrets in code or git.

**Scale/Scope**: One local user. Tens of applications. Each later research run may copy up to five company topics.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| I. Python 3.12 | Pass | No new runtime or package. Backend stays on Python 3.12 |
| II. Automated tests | Pass | Every new rule maps to pytest or Vitest in [quickstart.md](./quickstart.md) |
| III. No secrets in code or git | Pass | Uses the existing `.env` keys only. No new secret |
| IV. macOS 12.5 without Docker | Pass | Local SQLite and the current host setup. No container |
| V. Simplicity and few dependencies | Pass | No new dependency. Reuse is a local copy of existing research items |
| VI. UI design | Pass | Reuses the current research cards and shared components. See [contracts/ui.md](./contracts/ui.md) |
| Approved stack and no unapproved frameworks | Pass | No new framework |

Post-design re-check: still Pass. The data model adds fields on existing items only. The research route keeps its contract and changes only when company searches run. The UI contract adds a reused line on the existing research panel and does not change EDD, exports, People, or Money.

## Project Structure

### Documentation (this feature)

```text
specs/018-cash-in-company-research/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── api.md
│   ├── ui.md
│   └── flow.md
└── tasks.md             # created later by /speckit-tasks
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── jobs_agent.py        # start research, skip covered topics, standard fallback
│   ├── jobs_graph.py        # agent research skips reused topics
│   ├── db.py                # read finished runs and items across applications
│   └── api/jobs_agent.py    # summary returns reuse fields already stored on items
└── tests/
    └── test_jobs_cash_in.py

frontend/
├── src/
│   ├── api.ts               # reuse fields on research items
│   └── components/
│       └── JobsAgent.tsx    # reused line and copied approval state
└── tests/
    └── jobs_agent.test.tsx
```

**Structure Decision**: Keep the current backend and frontend layout. Reuse selection and copying stay in the backend research start. The frontend only displays the reuse fields and the copied approval state.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations. The extra lookup and copy stay inside the current research run and add no dependency, table, or framework.
