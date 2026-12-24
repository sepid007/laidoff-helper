# Implementation Plan: Calendar Holidays

**Branch**: `010-calendar-holidays` | **Date**: 2026-12-23 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Show United States federal holidays on Calendar in light pink, and color the Saturday and Sunday headers light green. Holidays are calculated in Calendar, shown with their names, and kept separate from the user's events and email reminders.

Technical approach: add a small date calculator for the 11 federal holidays and their observed weekdays. Show those holidays in the existing month, week, and list views. Use the existing calendar's day and header styling hooks. No new dependency, database table, or API.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: Existing FastAPI, React, Vite, SQLite, and FullCalendar. No new dependency.

**Storage**: No new storage. Holidays are calculated for display and are not saved.

**Testing**: Vitest + jsdom for holiday dates, calendar display, and weekend headers. Existing pytest coverage stays in place because this feature adds no backend behavior.

**Target Platform**: Local macOS 12.5, localhost only, no Docker

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: A user can open Calendar and identify a holiday in the current month in under 30 seconds.

**Constraints**: Constitution stack; no new framework; WCAG AA contrast; usable at 375px and 1440px; follow `docs/design/DESIGN.md`

**Scale/Scope**: One local user; holiday display and weekend header colors on the existing Calendar section

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Backend stays on Python 3.12 and does not need a change for this display feature |
| Automated tests for every feature | Pass | Vitest covers holiday dates, pink holidays, green weekend headers, and holiday clicks |
| No secrets in code or git | Pass | This feature adds no secrets |
| Local macOS 12.5 without Docker | Pass | Holidays are calculated in the existing local app |
| Simplicity and few dependencies | Pass | Date rules are calculated in the existing frontend, with no new package |
| UI design | Pass | Light pink and light green keep near-black text, and Calendar stays usable at 375px and 1440px |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, and Vitest remain the stack |
| No unapproved frameworks | Pass | The existing calendar component is reused |

Post-design re-check: still Pass. The UI contract names the light pink and light green colors and keeps near-black text. The API contract adds no endpoints.

## Project Structure

### Documentation (this feature)

```text
specs/010-calendar-holidays/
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
frontend/
├── src/
│   ├── components/
│   │   └── Calendar.tsx
│   ├── holidays.ts
│   └── styles.css
└── tests/
    ├── calendar.test.tsx
    └── holidays.test.ts
```

**Structure Decision**: Keep the existing web application layout. Add holiday calculation and display to the frontend Calendar. Leave the backend unchanged.

## Implementation notes

- Calculate the 11 federal holidays for the year in view, plus the previous and next year, so month edges and a New Year's observed day on December 31 are included.
- Show the official date. If it falls on Saturday, also show the Friday before as observed. If it falls on Sunday, also show the Monday after as observed.
- Show holidays as named all-day items in month, week, and list views.
- Color holiday days and holiday names light pink `#F8D0DC`, with near-black `#1F2024` text.
- Color Saturday and Sunday headers light green `#C8E6C9` in month and week views, with near-black `#1F2024` text.
- Leave Monday through Friday headers as they are.
- Ignore clicks on holidays so the event form does not open.
- Do not save holidays, and do not create reminders for them.
- Keep existing event, reminder, and exclusive Calendar section behavior.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations.
