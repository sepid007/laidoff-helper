# Implementation Plan: Jobs Fit, Safety, Saved Copies, and Follow-ups

**Branch**: `016-jobs-fit-followups` | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Split Research and drafts into a research-and-fit run that stops, and a drafting run that starts only after Continue to drafting. Add a fit score calculated from approved part scores, optional Profile fields, location and work-authorization checks that show Not checked instead of guessing, a posting safety check before Prepare, research, or interview prep, a read-only copy on the first Applied mark, and follow-up suggestions after 10 Applied days with no status change.

Technical approach: keep the current research agent and fallback, and remove drafting from both. Add a draft run that uses only approved research. Score fit parts with the existing writing service, and calculate the total in Python. Run the location checks in Python from saved Profile text and stated posting text. Clean posting text in Python before it is sent, and pause when instruction-like lines are found. Store new data in added columns and tables only. Details are in [research.md](./research.md).

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x

**Primary Dependencies**: Existing FastAPI, React, Vite, SQLite, LangGraph, `langchain-openai`, and the current writing and search services. No new packages.

**Storage**: Existing SQLite. Add four Profile columns and four tables: `jobs_fit_scores`, `jobs_fit_checks`, `jobs_applied_copies`, and `jobs_followup_suggestions`. Add fit item kinds. See [data-model.md](./data-model.md).

**Testing**: pytest with the existing fakes, scripted model, and clock. Vitest for Profile fields, the safety panel, fit score, Continue to drafting, saved copy, and follow-ups. No network in automated tests.

**Target Platform**: Local macOS 12.5, localhost only, no Docker

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**:
- The research-and-fit run keeps the current 10-minute, 15-search, and 60-action limits.
- Fit scoring is one extra writing-service call after research.
- The follow-up check runs when the application summary is read or status changes, and does not need a background timer.

**Constraints**:
- Drafting starts only after Continue to drafting, and uses only approved research.
- The writing service does not supply the fit total, and does not decide location or authorization conflicts.
- Original posting text is never rewritten.
- Stored changes only add. EDD, exports, People, and Money stay unchanged.
- Nothing is applied or sent. WCAG AA, usable at 375px and 1440px.
- No secrets in code or git.

**Scale/Scope**: One local user. Tens of applications. Each research-and-fit run adds one fit scoring call and three local checks. Each application has at most two follow-up suggestions.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| I. Python 3.12 | Pass | No new runtime or package. Backend stays on Python 3.12 |
| II. Automated tests | Pass | Every new rule maps to pytest or Vitest in [quickstart.md](./quickstart.md) |
| III. No secrets in code or git | Pass | Uses the existing `.env` keys only. No new secret |
| IV. macOS 12.5 without Docker | Pass | Local SQLite and the current host setup. No container |
| V. Simplicity and few dependencies | Pass | No new dependency. Checks and totals are plain Python |
| VI. UI design | Pass | Reuses `Button`, `Field`, `Panel`, and `StatusMessage`. See [contracts/ui.md](./contracts/ui.md) |
| Approved stack and no unapproved frameworks | Pass | No new framework |

Post-design re-check: still Pass. The data model only adds columns and tables. The API keeps safety, scoring, and follow-up rules on the server. The UI contract reuses shared components and does not change EDD, exports, People, or Money.

## Project Structure

### Documentation (this feature)

```text
specs/016-jobs-fit-followups/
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
│   ├── posting_safety.py     # new: hide removal, instruction-like lines, cleaned copy
│   ├── jobs_fit.py           # new: part validation, total, location and authorization checks
│   ├── jobs_followups.py     # new: 10-day rule, two-suggestion limit, due check
│   ├── jobs_graph.py         # research ends after sections and fit; drafts removed from this graph
│   ├── jobs_agent.py         # research stops before drafts; draft run; safety gate; interview prep uses Applied copy
│   ├── jobs_tools.py         # read_job_posting returns the cleaned posting copy
│   ├── db.py                 # added Profile columns, new tables, fit item kinds
│   ├── models.py             # Profile, summary, prepare, and safety fields
│   └── api/
│       ├── profile.py        # save and return the new optional fields
│       ├── jobs.py           # first Applied saves the copy; status change no longer creates a 7-day follow-up
│       └── jobs_agent.py     # safety confirmation, draft route, summary fields, follow-up decisions
└── tests/
    ├── test_posting_safety.py
    ├── test_jobs_fit.py
    ├── test_jobs_followups.py
    └── test_jobs_agent.py    # research no longer drafts; Applied copy; compatibility

frontend/
├── src/
│   ├── api.ts
│   ├── components/ProfileForm.tsx
│   └── components/JobsAgent.tsx
└── tests/
    ├── profile.test.tsx
    └── jobs_agent.test.tsx
```

**Structure Decision**: Keep the existing web application layout. Put posting cleanup, fit math, and follow-up rules in small modules so they can be tested without the API. Keep `jobs_agent.py` as the run owner. Do not change EDD, export, People, or Money modules.

## Complexity Tracking

No constitution violations. No new dependency or framework.

## Implementation notes

- Research fallback must stop using the old `_standard_steps` order that drafts first. The draft run calls those draft functions separately.
- Existing tests that expect a cover letter from Research and drafts, or a follow-up as soon as Applied is saved, need to follow the new flow.
- A follow-up that becomes due appears the next time the application summary is read. Approval still creates the Calendar reminder.
- If the first Applied mark has no attached resume, the saved resume shows Not available, and interview prep uses the current resume and says the saved resume was not available.
- Interview prep that would start from a status change to Interview must pause when instruction-like lines are found, and show those lines on the application until the user continues or stops.
