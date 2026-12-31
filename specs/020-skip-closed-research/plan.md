# Implementation Plan: Skip Closed Research Sections

**Branch**: `020-skip-closed-research` | **Date**: 2026-12-30 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

When the user runs Research and drafts again on the same job, skip every research section that is already approved or discarded, including an empty Nothing found result. Keep that closed section as the user left it. Search only sections that are still waiting, failed, or never searched. Retry stays limited to a failed section and cannot reopen a closed section.

Technical approach: at the start of the existing research run, list this job's closed research sections, including discarded items, and mark those sections covered so the agent, the standard steps, missing-topic fill, and Retry do not search them or save a new waiting item. Show discarded research sections as Discarded so a skipped section does not look blank. Details are in [research.md](./research.md).

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x

**Primary Dependencies**: Existing FastAPI, React, Vite, SQLite, LangGraph, `langchain-openai`, and the current writing and search services. No new packages.

**Storage**: Existing SQLite research items. No new table or column. Closed state is the existing `approved` or `discarded` item state. See [data-model.md](./data-model.md).

**Testing**: pytest with the existing fakes, scripted model, and clock. Vitest for approved empty results, the Discarded label, and the waiting-item warning. No network in automated tests.

**Target Platform**: Local macOS 12.5, localhost only, no Docker

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**:
- Choosing closed sections is a local lookup on the current job and stays within the current research start.
- A closed section spends no search. Open sections keep the current 10-minute, 15-search, and 60-action limits.

**Constraints**:
- Closed means approved or discarded on this same job, including Nothing found.
- Open means waiting, failed, or never searched.
- Covered sections: What it does, Recent news, Size, Layoffs, Interview reports, Recruiter, and People you know.
- Fit still runs. Drafting is unchanged.
- Cash-in reuse across jobs stays, except this job's closed sections are not searched on this job.
- Nothing is applied or sent. WCAG AA, usable at 375px and 1440px.
- No secrets in code or git.

**Scale/Scope**: One local user. Tens of applications. Each later research run may skip up to seven research sections.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| I. Python 3.12 | Pass | No new runtime or package. Backend stays on Python 3.12 |
| II. Automated tests | Pass | Every new rule maps to pytest or Vitest in [quickstart.md](./quickstart.md) |
| III. No secrets in code or git | Pass | Uses the existing local keys only. No new secret |
| IV. macOS 12.5 without Docker | Pass | Local SQLite and the current host setup. No container |
| V. Simplicity and few dependencies | Pass | No new dependency. Closed sections are existing approved or discarded items |
| VI. UI design | Pass | Reuses the current research cards and shared components. See [contracts/ui.md](./contracts/ui.md) |
| Approved stack and no unapproved frameworks | Pass | No new framework |

Post-design re-check: still Pass. The data model adds no storage. The research and Retry routes keep their contracts and change only which sections are searched. The UI contract adds a Discarded label on existing research cards.

## Project Structure

### Documentation (this feature)

```text
specs/020-skip-closed-research/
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
│   ├── jobs_agent.py
│   ├── jobs_graph.py
│   ├── jobs_tools.py
│   ├── jobs_cash_in.py
│   └── api/jobs_agent.py
└── tests/
    ├── test_jobs_agent.py
    ├── test_jobs_graph.py
    └── test_jobs_cash_in.py

frontend/
├── src/
│   ├── api.ts
│   └── components/JobsAgent.tsx
└── tests/
    └── jobs_agent.test.tsx
```

**Structure Decision**: Keep the current backend and frontend layout. Closed-section skipping belongs in the existing research run, agent tools, Retry path, summary, and Jobs research panel.

## Complexity Tracking

No constitution violations.
