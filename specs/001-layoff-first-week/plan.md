# Implementation Plan: Layoff First Week

**Branch**: `001-layoff-first-week` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

A laid-off person uses a local helper to save a personal profile, upload termination paperwork, and work a first-week checklist. The checklist starts with three default tasks: create an EDD account, sign the paperwork, and start creating a new resume. The user can add tasks and select them to mark done.

Technical approach: a FastAPI backend on Python 3.12, a React + TypeScript + Vite frontend, and SQLite plus a local uploads folder. The app runs on macOS 12.5 without Docker. Supporting libraries are limited to those required by the approved stack; each one is explained in [research.md](./research.md).

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: FastAPI, uvicorn, python-multipart, React, Vite, `@vitejs/plugin-react`

**Storage**: SQLite via stdlib `sqlite3` for records; local disk `data/uploads/` for file bytes

**Testing**: pytest + httpx TestClient for backend; Vitest + jsdom for frontend

**Target Platform**: Local macOS 12.5, localhost only, no Docker

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: Profile save under 3 minutes of user time; file upload listed in under 1 minute; add or complete a task in under 30 seconds

**Constraints**: Constitution stack only; fewest supporting libraries; no secrets or user data in git; must run on macOS 12.5; Node.js 24+ is not used because official builds require macOS 13.5+

**Scale/Scope**: One local user; one profile; one checklist; a modest number of termination files and custom tasks

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Backend uses `python3.12` |
| Automated tests for every feature | Pass | pytest and Vitest cover profile, files, and checklist |
| No secrets in code or git | Pass | Local `data/` and env files stay untracked; no credentials in source |
| Local macOS 12.5 without Docker | Pass | venv + Node 22 + SQLite; no containers |
| Simplicity and few dependencies | Pass | stdlib SQLite, no ORM, no router, no CSS framework |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, Vitest |
| No unapproved frameworks | Pass | Supporting libraries only, each justified in research.md |

Post-design re-check: still Pass. Contracts, data model, and quickstart stay within the same stack and local runtime.

## Project Structure

### Documentation (this feature)

```text
specs/001-layoff-first-week/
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
│   ├── main.py
│   ├── db.py
│   ├── models.py
│   └── api/
│       ├── profile.py
│       ├── files.py
│       └── checklist.py
├── tests/
│   ├── test_profile.py
│   ├── test_files.py
│   └── test_checklist.py
└── requirements.txt

frontend/
├── src/
│   ├── App.tsx
│   ├── api.ts
│   ├── components/
│   │   ├── ProfileForm.tsx
│   │   ├── FileUpload.tsx
│   │   └── Checklist.tsx
│   └── styles.css
├── tests/
│   ├── profile.test.tsx
│   ├── files.test.tsx
│   └── checklist.test.tsx
├── package.json
├── tsconfig.json
└── vite.config.ts

data/                    # local SQLite DB and uploads; gitignored
```

**Structure Decision**: Use the web application layout because the constitution requires a FastAPI backend and a React frontend. Keep one page and three API areas. Do not add extra services, workers, or packages.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations. Supporting libraries are listed and justified in [research.md](./research.md).
