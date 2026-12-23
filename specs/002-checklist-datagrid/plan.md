# Implementation Plan: Checklist Datagrid

**Branch**: `002-checklist-datagrid` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

The first-week checklist becomes a datagrid. A dedicated entry row at the top holds a builtin textbox. Typing a task name and pressing Enter adds that task as the first task row, with status not started. Each task row shows its status, and opening that status lets the user pick not started, in progress, or done.

Technical approach: replace the existing checklist list in `Checklist.tsx` with a native HTML table. Extend the existing checklist API and SQLite records to the three statuses, migrate stored `not_done` values to `not_started`, and insert new tasks ahead of existing ones. No new dependencies.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: FastAPI, uvicorn, python-multipart, React, Vite, `@vitejs/plugin-react`. No new dependencies.

**Storage**: Existing SQLite `checklist_tasks` table via stdlib `sqlite3`

**Testing**: pytest + httpx TestClient for backend; Vitest + jsdom for frontend

**Target Platform**: Local macOS 12.5, localhost only, no Docker. Browser support includes Safari 15.6.

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: Add a task with Enter in under 15 seconds of user time; change a status in under 10 seconds

**Constraints**: Constitution stack only; no secrets or user data in git; preserve existing checklist tasks; profile gate remains

**Scale/Scope**: One local user; one checklist; three default tasks plus a modest number of custom tasks

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Backend remains on `python3.12` |
| Automated tests for every feature | Pass | pytest covers statuses, migration, and order; Vitest covers the datagrid, Enter-to-add, and status selection |
| No secrets in code or git | Pass | No credentials; local `data/` stays untracked |
| Local macOS 12.5 without Docker | Pass | Existing venv, Node 22, and SQLite; native table and select work in Safari 15.6 |
| Simplicity and few dependencies | Pass | Native HTML table and select; no datagrid library |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, Vitest |
| No unapproved frameworks | Pass | No new libraries |

Post-design re-check: still Pass. The data model, contracts, and quickstart use only the existing stack.

## Project Structure

### Documentation (this feature)

```text
specs/002-checklist-datagrid/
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
│   ├── db.py            # status migration, not_started defaults, newest-first insert
│   ├── models.py        # three status values
│   └── api/checklist.py # unchanged routes, updated status contract
└── tests/
    └── test_checklist.py

frontend/
├── src/
│   ├── api.ts           # ChecklistTask status union
│   ├── components/Checklist.tsx  # datagrid, entry row, status select
│   └── styles.css       # table layout and readable done state
└── tests/
    └── checklist.test.tsx

data/                    # local SQLite DB; gitignored
```

**Structure Decision**: Keep the existing web application layout. Change only the checklist pieces of the backend and frontend. Profile and file code stay as they are.

## Implementation notes

- Migrate `not_done` to `not_started` during `init_db`, so an existing local database is updated when the backend starts.
- Seed default tasks and new custom tasks as `not_started`.
- Assign a new custom task `MIN(sort_order) - 1`.
- Accept only `not_started`, `in_progress`, and `done` on status updates.
- Render the entry row before task rows. Submit it on Enter.
- Use a native `<select>` for status. Do not make the title editable.
- Keep Remove for custom tasks only.
- Update existing checklist tests that still expect `not_done`, the outside add form, or click-to-done.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations.
