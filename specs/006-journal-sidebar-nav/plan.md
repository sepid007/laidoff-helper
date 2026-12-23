# Implementation Plan: Journal Sidebar Navigation

**Branch**: `006-journal-sidebar-nav` | **Date**: 2026-12-23 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Keep the LaidOff Helper page clean. Add a navigation bar, turn the profile into a sidebar the user can hide, make termination files smaller, keep the first-week checklist available after the first week, and add a password-protected daily journal of up to 1,000 words.

Technical approach: reuse the existing React sections and shared components. Store journals in SQLite, encrypted with a key derived from the journal password. Enforce the journal lock on the backend. No new dependencies.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: FastAPI, uvicorn, python-multipart, React, Vite, `@vitejs/plugin-react`. Journal encryption uses the Python standard library. No new dependencies.

**Storage**: Existing SQLite profile, termination-file, and checklist records, plus new journal tables.

**Testing**: pytest + httpx TestClient for backend; Vitest + jsdom for frontend

**Target Platform**: Local macOS 12.5, localhost only, no Docker. Browser support includes Safari 15.6.

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: A user can reach any section from the navigation bar in under 10 seconds

**Constraints**: Constitution stack only; no secrets in code or git; WCAG AA contrast; usable at 375px and 1440px; reuse shared components; keep existing profile, file, and checklist behavior

**Scale/Scope**: One local user; one page with profile, termination files, first-week checklist, and journals

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Backend remains on `python3.12` |
| Automated tests for every feature | Pass | pytest covers journals and the password lock; Vitest covers navigation, the sidebar, and journals |
| No secrets in code or git | Pass | The journal password is not stored as readable text; local `data/` stays untracked |
| Local macOS 12.5 without Docker | Pass | Existing venv, Node 22, and SQLite |
| Simplicity and few dependencies | Pass | Existing sections and standard-library encryption |
| UI design | Pass | Existing shared components, WCAG AA contrast, and 375px and 1440px layouts |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, Vitest |
| No unapproved frameworks | Pass | No new libraries |

Post-design re-check: still Pass.

## Project Structure

### Documentation (this feature)

```text
specs/006-journal-sidebar-nav/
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
│   ├── db.py
│   ├── models.py
│   └── api/
│       └── journals.py
└── tests/
    └── test_journals.py

frontend/
├── src/
│   ├── App.tsx
│   ├── api.ts
│   ├── components/
│   │   ├── NavBar.tsx
│   │   ├── ProfileForm.tsx
│   │   ├── FileUpload.tsx
│   │   ├── Checklist.tsx
│   │   ├── Journals.tsx
│   │   └── shared/
│   └── styles.css
└── tests/

data/                    # local SQLite DB; gitignored
```

**Structure Decision**: Keep the existing web application layout.

## Implementation notes

- Add a navigation bar that links to Profile, Termination files, First-week checklist, and Journals.
- Make the profile a sidebar that can be hidden and shown.
- Compact the termination files section.
- Keep the first-week checklist on the page and keep its existing rules.
- Encrypt journal text with a key derived from the journal password.
- Do not store the journal password itself.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations.
