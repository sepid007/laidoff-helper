# Implementation Plan: Calendar Email Reminders

**Branch**: `009-calendar-reminders` | **Date**: 2026-12-23 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Add a Calendar section with month, week, and list views. The user can create, edit, and delete events, and each event can send email reminders. Reminders go only to the email address saved in Profile.

Technical approach: store events and reminders in the existing SQLite database, with times in UTC plus the user's time zone. Use FullCalendar for the calendar views. Send email with Resend, keeping the key in `.env`. Run a job every minute in the local backend. Build in this order: calendar, test email, reminders, then the job.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: Existing FastAPI, React, Vite, and SQLite. Add FullCalendar for month, week, and list views. Send email through Resend's HTTP API. No Docker.

**Storage**: Existing SQLite database, with new calendar event and reminder records. Event times stored in UTC plus the user's time zone.

**Testing**: pytest + httpx TestClient for backend; Vitest + jsdom for frontend. Automated tests use a fake email sender.

**Target Platform**: Local macOS 12.5, localhost only, no Docker. The local backend keeps running after the page is closed.

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: A user can open Calendar and create an event in under 2 minutes. The reminder job checks for due reminders every minute.

**Constraints**: Constitution stack, plus the FullCalendar component requested for this feature; keys stay in `.env`; no secrets in code or git; WCAG AA contrast; usable at 375px and 1440px; follow `docs/design/DESIGN.md`

**Scale/Scope**: One local user; Calendar, Profile email, test email, and reminder sending

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Backend remains on `python3.12` |
| Automated tests for every feature | Pass | pytest covers events, reminders, and the job; Vitest covers Calendar and Profile email |
| No secrets in code or git | Pass | The Resend key stays in `.env`, which is already ignored by git |
| Local macOS 12.5 without Docker | Pass | The minute job runs in the local backend |
| Simplicity and few dependencies | Pass | One calendar component is added because the user asked for an existing calendar component |
| UI design | Pass | Calendar follows `docs/design/DESIGN.md` and works at 375px and 1440px |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, Vitest remain the application stack |
| No unapproved frameworks | Pass | FullCalendar is a calendar component requested for this feature, not a new application framework |

Post-design re-check: still Pass.

## Project Structure

### Documentation (this feature)

```text
specs/009-calendar-reminders/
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
│   ├── emailer.py
│   ├── reminder_job.py
│   └── api/
│       ├── profile.py
│       └── events.py
└── tests/
    ├── test_profile.py
    └── test_events.py

frontend/
├── src/
│   ├── App.tsx
│   ├── api.ts
│   ├── components/
│   │   ├── NavBar.tsx
│   │   ├── ProfileForm.tsx
│   │   └── Calendar.tsx
│   └── styles.css
└── tests/
    ├── calendar.test.tsx
    └── profile.test.tsx

.env                     # local Resend key; gitignored
data/                    # local SQLite DB; gitignored
```

**Structure Decision**: Keep the existing web application layout. Add calendar storage, email sending, and the reminder job to the backend, and add Calendar to the frontend.

## Implementation notes

- Build in this order: calendar, test email, reminders, then the minute job.
- Store event times in UTC and keep the user's time zone with the event.
- Add an email address to Profile. For now, a saved address is treated as verified.
- Use FullCalendar for month, week, and list views.
- Use Resend for email. Expected cost is $0 on the free plan for this one-user app.
- Host the minute job in the local backend. Hosting cost is $0.
- Keep `RESEND_API_KEY` in `.env`.
- Reminder emails include the title, time with time zone, and a link to the event. They do not include notes.
- Never send the same reminder twice. Retry failed sends and show failed reminders in Calendar.
- Send a missed reminder late only if the event has not started.
- Ask for confirmation before deleting an event.
- Keep the rule that each nav link shows only its own section.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations. FullCalendar is added because this feature asks for an existing calendar component.
