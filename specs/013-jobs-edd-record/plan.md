# Implementation Plan: Jobs and EDD Record

**Branch**: `013-jobs-edd-record` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Add a Jobs section that shows only itself, with Applications, Resumes, and EDD record tabs. The user tracks applications with full job descriptions, statuses, and dated status history. Duplicate company and position pairs are blocked, and only Saved applications can be deleted. Each application shows matching People with a button to add a follow-up. Resume versions can be uploaded, one can be marked main, and the version used is recorded on each application. EDD record groups applications and hand-entered activities into Sunday-to-Saturday weeks, flags missing fields, and exports chosen weeks as PDF and CSV without Saved jobs. An optional certification reminder puts a Calendar reminder every 14 days with a myEDD link.

Technical approach: store applications, status changes, resume versions, hand-entered activities, and the certification setting in SQLite. Build EDD week rows in backend Python when requested, and use the same rows for the page, CSV, and PDF. Write the PDF with a small standard-library writer. Reuse upload rules, Calendar events and reminder emails, and People follow-up code. Make the People follow-up contact link optional so Jobs can add a follow-up without logging a contact. Add no package and make no request to EDD.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: Existing FastAPI, python-multipart, React, Vite, and SQLite. Existing `pypdf` is used only by tests to read back exported PDFs. No new library and no new framework.

**Storage**: Existing SQLite database and local uploads folder. Add applications, status changes, resume versions, work-search activities, the certification setting, and certification event links. Change `people_follow_ups.contact_id` to optional with a one-time table rebuild.

**Testing**: pytest for application rules, status history, EDD week rows, exports, resumes, delete blocking, People follow-up from Jobs, the follow-up table rebuild, and certification events and email text. Vitest for exclusive Jobs navigation, tabs, forms, EDD record display, export controls, certification controls, and empty, loading, and error states.

**Target Platform**: Local macOS 12.5, localhost only, no Docker

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: A user can save an application in under 2 minutes. Upload two resumes, choose main, and record one on an application in under 2 minutes. EDD record and exports for a year of activity load without a noticeable wait.

**Constraints**: Constitution stack; no secrets; no request to EDD; no suggested EDD answers; WCAG AA contrast; usable at 375px and 1440px; follow `docs/design/DESIGN.md`; reuse shared components

**Scale/Scope**: One local user; hundreds of applications and activities over a benefit year; up to 26 certification reminder events at a time

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Jobs storage, rules, EDD rows, CSV, and PDF stay on Python 3.12 standard library and FastAPI |
| Automated tests for every feature | Pass | pytest covers saved records, EDD rows, exports, and Calendar links. Vitest covers the Jobs page |
| No secrets in code or git | Pass | Jobs adds no secret. Reminder email still uses the existing local email setup. No EDD login is stored |
| Local macOS 12.5 without Docker | Pass | The feature runs in the existing local app |
| Simplicity and few dependencies | Pass | No new package. The PDF writer is a small standard-library module. Uploads, Calendar, and People follow-ups are reused |
| UI design | Pass | Jobs reuses the shared Panel, Field, Button, and StatusMessage components and the People tab style, and stays usable at 375px and 1440px |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, and Vitest remain the stack |
| No unapproved frameworks | Pass | No new framework is added |

Post-design re-check: still Pass. The data model adds SQLite tables and one optional column change. The API contract keeps duplicate, date, delete, and EDD row rules on the server. The UI contract keeps Jobs exclusive and reuses shared components. Neither contract contacts EDD.

## Project Structure

### Documentation (this feature)

```text
specs/013-jobs-edd-record/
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
│   ├── api/
│   │   ├── jobs.py
│   │   └── people.py
│   ├── db.py
│   ├── emailer.py
│   ├── jobs_pdf.py
│   ├── jobs_record.py
│   ├── main.py
│   └── models.py
└── tests/
    ├── test_jobs.py
    └── test_people.py

frontend/
├── src/
│   ├── App.tsx
│   ├── api.ts
│   ├── components/
│   │   ├── Jobs.tsx
│   │   ├── JobsApplications.tsx
│   │   ├── JobsEddRecord.tsx
│   │   ├── JobsResumes.tsx
│   │   └── NavBar.tsx
│   └── styles.css
└── tests/
    ├── jobs.test.tsx
    └── navigation.test.tsx
```

**Structure Decision**: Keep the existing web application layout. Add Jobs as its own backend router and frontend section. Keep EDD row building in `backend/app/jobs_record.py` and the PDF writer in `backend/app/jobs_pdf.py` so both can be tested without the API. Add the follow-up-without-contact route to the existing People API. Add the myEDD line to the existing reminder email for certification events. Leave other sections unchanged except the new nav link and `#jobs` section.

## Implementation notes

- Require a saved profile with a name before Jobs can be used.
- Add Jobs after People in the nav bar. Choosing it shows only the Jobs section.
- Save company and position without surrounding spaces. Block a duplicate pair, ignoring letter case.
- A Saved application has no date applied. The first change from Saved sets date applied to that change date. An application first saved with another status starts date applied as today. Reject future date applied and future status change dates.
- Save each status change as a new history row. Reject a change to the same status. Keep the start change's date equal to date applied.
- Allow delete only when the current status is Saved.
- Match People by company, ignoring letter case and surrounding spaces. Add a follow-up through `POST /api/people/{id}/follow-ups`. Return `409` with the existing follow-up when one is open.
- Rebuild `people_follow_ups` once at startup if `contact_id` still requires a value, copying all rows inside one transaction.
- Store resumes in the uploads folder with the termination file limits. The first version is main. Block deleting a version used by an application.
- Build EDD rows from `data-model.md`. Weeks start on Sunday. Leave out applications whose current status is Saved.
- Export CSV with a UTF-8 byte order mark. Export PDF with the standard-library writer. Use the same rows for both.
- Certification reminder: 26 Calendar Reminder events, 14 days apart, at 9:00 local time with a 1 hour reminder. Put the myEDD link in event notes and add it to the reminder email. Turning off deletes events that have not started.
- Do not contact EDD, store EDD login details, or suggest EDD answers.
- Show empty, loading, and error states. Keep tables usable at 375px with labeled stacked cells.

## Complexity Tracking

No constitution violations. The PDF writer is new code instead of a new dependency, which follows Principle V.
