# Implementation Plan: People Network

**Branch**: `012-people-network` | **Date**: 2026-12-25 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Add a People section that shows only itself. The user keeps a network of people, logs contact history, and tracks one open follow-up per person. The main list shows name, company, last contacted, how, result, and next follow-up, with search, follow-up sort, and tabs for All, Follow up today, Overdue, and Not contacted yet. Open follow-ups appear on the Calendar and use its email reminders.

Technical approach: store people, contacts, and follow-ups in SQLite. Enforce duplicate email and phone checks, contact rules, and follow-up rules in the backend. When a follow-up opens, create a linked Calendar reminder event at 9:00 local time with the default 1 hour reminder. Closing, moving, or deleting that follow-up updates the Calendar event and its reminders. No new dependency, contact import, or in-app messaging.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: Existing FastAPI, React, Vite, and SQLite. Calendar events and email reminders are reused. No new library and no new framework.

**Storage**: Existing SQLite database. Add people, contact entries, and follow-ups. Open follow-ups link to existing calendar events and email reminders.

**Testing**: pytest for person rules, duplicate blocking, contact history, follow-up closing, tab filters, and Calendar sync. Vitest for exclusive People navigation, list behavior, forms, empty/loading/error states, and email or phone links.

**Target Platform**: Local macOS 12.5, localhost only, no Docker

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: A user can add a person in under 1 minute and log a contact, including an optional follow-up, in under 2 minutes.

**Constraints**: Constitution stack; no secrets; WCAG AA contrast; usable at 375px and 1440px; follow `docs/design/DESIGN.md`; reuse shared components

**Scale/Scope**: One local user; one People section with a personal network, contact history, and follow-ups linked to Calendar

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | People storage, validation, and follow-up rules stay on Python 3.12 |
| Automated tests for every feature | Pass | pytest covers saved records and follow-up rules. Vitest covers the People page |
| No secrets in code or git | Pass | People adds no secret. Reminder email still uses the existing local email setup |
| Local macOS 12.5 without Docker | Pass | The feature runs in the existing local app |
| Simplicity and few dependencies | Pass | No new library. Follow-ups reuse Calendar events and reminders |
| UI design | Pass | People reuses the shared panel, field, button, and status components, and stays usable at 375px and 1440px |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, and Vitest remain the stack |
| No unapproved frameworks | Pass | No new application framework is added |

Post-design re-check: still Pass. The data model stores people, contacts, and follow-ups in SQLite and links an open follow-up to one Calendar event. The API contract keeps duplicate checks and date rules on the server. The UI contract keeps People exclusive, shows empty, loading, and error states, and reuses shared components.

## Project Structure

### Documentation (this feature)

```text
specs/012-people-network/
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
│   │   ├── events.py
│   │   └── people.py
│   ├── db.py
│   ├── main.py
│   └── models.py
└── tests/
    └── test_people.py

frontend/
├── src/
│   ├── App.tsx
│   ├── api.ts
│   ├── components/
│   │   ├── Calendar.tsx
│   │   ├── NavBar.tsx
│   │   └── People.tsx
│   └── styles.css
└── tests/
    ├── navigation.test.tsx
    └── people.test.tsx
```

**Structure Decision**: Keep the existing web application layout. Add People as its own backend module and frontend section. Calendar event update and delete stay in the existing Calendar API, and they also update a linked People follow-up. Leave Profile, Termination files, Checklist, Journals, and Money behavior unchanged, except for the new People navigation link and exclusive `#people` section.

## Implementation notes

- Require a saved profile with a name before People can be used.
- Add People after Money in the navigation bar. Choosing it shows only the People section.
- Save a person with a required name. Email, phone, company, how the user knows them, and notes are optional.
- Compare emails after trimming and ignoring letter case. Compare phones after removing spaces, dashes, and parentheses. An empty email or phone is not a duplicate. A person keeping their own email or phone is not a duplicate.
- Warn and block the save when another person already has that email or phone.
- Show saved email and phone as links that open the user's email or phone app.
- Ask before deleting a person, and say that history and follow-ups will also be deleted. Canceling keeps them. Confirming deletes the person, contacts, follow-ups, and linked Calendar events and reminders.
- Log a contact with a date that starts as today, a required How, a required Result, optional notes, and Follow up starting as No.
- Reject a contact date after today. Reject a follow-up date before today.
- Count 3 days, 1 week, and 2 weeks from the contact date.
- Add each new contact without replacing older contacts. Show history newest first: later contact date first, and when dates match, the more recently saved contact first.
- Any saved contact can be edited or deleted. Editing changes only that contact. Deleting a contact also deletes that contact's follow-up and linked Calendar event and reminders.
- Logging a new contact closes the person's open follow-up. Follow up Yes creates the new open follow-up. A person has at most one open follow-up.
- Marking a follow-up done closes it and removes its Calendar event and reminders. Moving its date updates the Calendar event and reschedules reminders.
- Create the Calendar event as a Reminder titled for that person, on the follow-up date, at 9:00 in the computer's local time zone, with one reminder 1 hour before.
- Editing that Calendar event can change the date, time, and reminder choices. A date before today is rejected. Deleting it asks for confirmation, then closes the follow-up and keeps the person and history.
- Last contacted, how, and result on the list come from the newest remaining contact. Next follow-up is the open follow-up date.
- Search matches part of a name or company and ignores letter case. The list starts on All and sorted by follow-up date, soonest first, with people who have no open follow-up after them.
- Show empty, loading, and error states. Do not import contacts or send messages from the app.

## Complexity Tracking

No constitution violations. The existing stack and Calendar reminder flow cover this feature.
