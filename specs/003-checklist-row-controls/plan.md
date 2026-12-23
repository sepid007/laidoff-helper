# Implementation Plan: Checklist Row Controls

**Branch**: `003-checklist-row-controls` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Custom checklist rows get a red Remove button. A done task cannot be moved to in progress or removed, and the restriction message appears above the datatable in a high-contrast style. The datatable also shows the date each row last changed and a notes column where new notes are appended.

Technical approach: extend the existing checklist table and API. Reuse `updated_at` for the last-changed date, store appended notes in a new SQLite table, and enforce done-task restrictions in both the frontend and backend. No new dependencies.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: FastAPI, uvicorn, python-multipart, React, Vite, `@vitejs/plugin-react`. No new dependencies.

**Storage**: Existing SQLite `checklist_tasks` table plus a new `checklist_task_notes` table

**Testing**: pytest + httpx TestClient for backend; Vitest + jsdom for frontend

**Target Platform**: Local macOS 12.5, localhost only, no Docker. Browser support includes Safari 15.6.

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: Append a note in under 20 seconds of user time; restriction feedback appears immediately after a blocked attempt

**Constraints**: Constitution stack only; no secrets or user data in git; preserve existing checklist tasks; profile gate remains

**Scale/Scope**: One local user; one checklist; a modest number of tasks and notes

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Backend remains on `python3.12` |
| Automated tests for every feature | Pass | pytest covers restrictions, dates, and notes; Vitest covers the red Remove button, top message, and new columns |
| No secrets in code or git | Pass | No credentials; local `data/` stays untracked |
| Local macOS 12.5 without Docker | Pass | Existing venv, Node 22, and SQLite |
| Simplicity and few dependencies | Pass | Existing table, native inputs, and one notes table |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, Vitest |
| No unapproved frameworks | Pass | No new libraries |

Post-design re-check: still Pass. The data model, contracts, and quickstart use only the existing stack.

## Project Structure

### Documentation (this feature)

```text
specs/003-checklist-row-controls/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── api.md
│   └── ui.md
└── tasks.md             # Created later by /speckit-tasks
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── db.py            # notes table, done restrictions, updated_at
│   ├── models.py        # task notes and updated_at
│   └── api/checklist.py # note append and restriction errors
└── tests/
    └── test_checklist.py

frontend/
├── src/
│   ├── api.ts
│   ├── components/Checklist.tsx
│   └── styles.css
└── tests/
    └── checklist.test.tsx

data/                    # local SQLite DB; gitignored
```

**Structure Decision**: Keep the existing web application layout. Change only the checklist pieces of the backend and frontend.

## Implementation notes

- Create `checklist_task_notes` in `init_db`.
- Include `updated_at` and `notes` in checklist task responses.
- Reject `done` to `in_progress` and deletion of a done custom task in `backend/app/db.py`.
- Move checklist feedback above the datatable.
- Keep blocked controls clickable so the restriction message can appear.
- Style Remove red.
- Append notes with Enter or Add note.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations.
