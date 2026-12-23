# Implementation Plan: Redesign Page

**Branch**: `005-redesign-page` | **Date**: 2026-12-23 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Redesign the LaidOff Helper page to match the light, bordered visual language in `docs/design/`, while keeping every current profile, file, and checklist behavior. Add shared loading, empty, and error states, meet WCAG AA contrast, and keep the page usable at 375px and 1440px.

Technical approach: restyle the existing frontend and introduce a small set of shared React components for panels, buttons, fields, and status messages. Reuse the existing API. No new dependencies and no backend changes.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: FastAPI, uvicorn, python-multipart, React, Vite, `@vitejs/plugin-react`. No new dependencies.

**Storage**: Existing SQLite profile, termination-file, checklist, and note records. No schema change.

**Testing**: pytest + httpx TestClient for backend regression; Vitest + jsdom for frontend behavior and page states

**Target Platform**: Local macOS 12.5, localhost only, no Docker. Browser support includes Safari 15.6.

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: A user can find the profile, termination files, and checklist in under 10 seconds

**Constraints**: Constitution stack only; follow `docs/design/DESIGN.md`; WCAG AA contrast; usable at 375px and 1440px; reuse shared components; keep current behavior

**Scale/Scope**: One local user; one page with profile, termination files, and the first-week checklist

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Backend remains on `python3.12` and is not changed |
| Automated tests for every feature | Pass | Vitest covers redesigned layout states and existing behavior; pytest keeps backend behavior covered |
| No secrets in code or git | Pass | No credentials; local `data/` stays untracked |
| Local macOS 12.5 without Docker | Pass | Existing venv, Node 22, and SQLite |
| Simplicity and few dependencies | Pass | Existing React components plus a few shared UI components |
| UI design | Pass | Design references, WCAG AA contrast, 375px and 1440px layouts, and shared components |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, Vitest |
| No unapproved frameworks | Pass | No new libraries |

Post-design re-check: still Pass. The data model, contracts, and quickstart use only the existing stack and keep current behavior.

## Project Structure

### Documentation (this feature)

```text
specs/005-redesign-page/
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
backend/                 # unchanged
frontend/
├── src/
│   ├── App.tsx
│   ├── components/
│   │   ├── ProfileForm.tsx
│   │   ├── FileUpload.tsx
│   │   ├── Checklist.tsx
│   │   └── shared/      # Panel, Button, Field, StatusMessage
│   └── styles.css
└── tests/

docs/design/             # visual reference
data/                    # local SQLite DB; gitignored
```

**Structure Decision**: Keep the existing web application layout. Change only the frontend presentation and shared UI components.

## Implementation notes

- Restyle `frontend/src/styles.css` with a light gray page, white bordered panels, and a system sans-serif stack.
- Add shared `Panel`, `Button`, `Field`, and `StatusMessage` components and use them from the profile, files, and checklist.
- Use a two-column layout at 1440px and a single column at 375px. Keep the checklist table horizontally scrollable inside its panel at 375px.
- Show loading, empty, and error states for the page, files, and checklist.
- Preserve existing handlers, messages, the red Remove button, and the white note entry with a green border.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations.
