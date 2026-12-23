# Implementation Plan: Note Enter Save

**Branch**: `004-note-enter-save` | **Date**: 2026-12-23 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

The checklist notes area no longer shows an Add note button. The user saves a note by pressing Enter in the note entry, and that note entry has a white background and a green border. The existing note-append behavior stays the same. No Undo button is added.

Technical approach: remove the Add note button from `Checklist.tsx`, keep the existing Enter handler that calls the note-append flow, and style the note input with a white background and a green border in `styles.css`. The backend note API and stored notes stay unchanged. No new dependencies.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: FastAPI, uvicorn, python-multipart, React, Vite, `@vitejs/plugin-react`. No new dependencies.

**Storage**: Existing SQLite `checklist_tasks` and `checklist_task_notes` tables. No schema change.

**Testing**: pytest + httpx TestClient for backend regression; Vitest + jsdom for the note-entry UI

**Target Platform**: Local macOS 12.5, localhost only, no Docker. Browser support includes Safari 15.6.

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: A user can write a note and save it with Enter in under 15 seconds of user time

**Constraints**: Constitution stack only; no secrets or user data in git; preserve existing notes; profile gate remains; Actions column stays unchanged

**Scale/Scope**: One local user; one checklist; the notes cell on each task row

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Backend remains on `python3.12` and is not changed |
| Automated tests for every feature | Pass | Vitest covers Enter-to-save, the missing Add note button, and the white note-entry background with a green border; pytest keeps note persistence covered |
| No secrets in code or git | Pass | No credentials; local `data/` stays untracked |
| Local macOS 12.5 without Docker | Pass | Existing venv, Node 22, and SQLite |
| Simplicity and few dependencies | Pass | Remove one button and add one CSS rule |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, Vitest |
| No unapproved frameworks | Pass | No new libraries |

Post-design re-check: still Pass. The data model, contracts, and quickstart use only the existing stack.

## Project Structure

### Documentation (this feature)

```text
specs/004-note-enter-save/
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
│   ├── db.py            # unchanged note storage
│   └── api/checklist.py # unchanged note append
└── tests/
    └── test_checklist.py

frontend/
├── src/
│   ├── components/Checklist.tsx
│   └── styles.css
└── tests/
    └── checklist.test.tsx

data/                    # local SQLite DB; gitignored
```

**Structure Decision**: Keep the existing web application layout. Change only the checklist frontend.

## Implementation notes

- Remove the **Add note** button from the notes cell in `frontend/src/components/Checklist.tsx`.
- Keep the existing Enter handler on `.note-input`, which already appends a trimmed note.
- Change the note-entry placeholder to `Add a note and press Enter`.
- Style `.note-input` with a white background and a darker green border. Keep typed text dark so it stays readable.
- Do not add an Undo button. Leave the Actions column as it is.
- Update the frontend note test that currently clicks Add note so the second note is also saved with Enter, and assert that no Add note button exists.
- Assert the green note-entry style.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations.
