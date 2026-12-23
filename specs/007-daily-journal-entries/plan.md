# Implementation Plan: Daily Journal Entries

**Branch**: `007-daily-journal-entries` | **Date**: 2026-12-23 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Give each local calendar day its own journal entry. Opening Journals on a new day shows today's date and a blank entry. Opening it again on the same day shows what was already written. Earlier entries stay saved and can be opened, updated, or deleted. Writing saves automatically. Future dates cannot be used. Existing journal text is kept.

Technical approach: extend the existing Journals section and journal storage. Save automatically after writing. Keep the date that was current when Journals was opened if midnight passes while that view stays open. No new dependencies.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: FastAPI, uvicorn, python-multipart, React, Vite, `@vitejs/plugin-react`. No new dependencies.

**Storage**: Existing SQLite journal records, already keyed by `entry_date`.

**Testing**: pytest + httpx TestClient for backend; Vitest + jsdom for frontend

**Target Platform**: Local macOS 12.5, localhost only, no Docker. Browser support includes Safari 15.6.

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: Automatic saving finishes without a separate save action, and a user can open, update, and delete a past entry in under 30 seconds.

**Constraints**: Constitution stack only; no secrets in code or git; WCAG AA contrast; usable at 375px and 1440px; reuse shared components; keep existing journal password protection and the 1,000-word limit

**Scale/Scope**: One local user; the Journals section

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Backend remains on `python3.12` |
| Automated tests for every feature | Pass | pytest covers journal dates, deletion, and future-date refusal; Vitest covers the Journals section |
| No secrets in code or git | Pass | The journal password is not stored as readable text; local `data/` stays untracked |
| Local macOS 12.5 without Docker | Pass | Existing venv, Node 22, and SQLite |
| Simplicity and few dependencies | Pass | Existing journal storage and section are extended |
| UI design | Pass | Existing shared components, WCAG AA contrast, and 375px and 1440px layouts |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, Vitest |
| No unapproved frameworks | Pass | No new libraries |

Post-design re-check: still Pass.

## Project Structure

### Documentation (this feature)

```text
specs/007-daily-journal-entries/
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
│   │   └── Journals.tsx
│   └── styles.css
└── tests/
    └── journals.test.tsx

data/                    # local SQLite DB; gitignored
```

**Structure Decision**: Keep the existing web application layout.

## Implementation notes

- Use the browser's local calendar date for today.
- Save automatically after writing, and flush pending text when the user switches sections, locks journals, refreshes, or closes the page.
- Keep the date that was current when Journals was opened if midnight passes while that view stays open.
- When Journals is opened again after midnight, show the new day's entry.
- Offer a way to leave the earlier day's open view after midnight without deleting that entry.
- Refuse future dates in the Journals section and on the backend.
- Delete an entry after confirmation. Clearing all text deletes that day's entry.
- Keep existing journal text under its stored date.
- Keep password protection and the 1,000-word limit.
- Keep the rule that each nav link shows only its own section.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations.
