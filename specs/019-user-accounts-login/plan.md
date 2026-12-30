# Implementation Plan: User Accounts and Login

**Branch**: `019-user-accounts-login` | **Date**: 2026-12-29 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Add signup, login, logout, and password reset with email and password. Require sign-in for everything else, keep each user's data completely apart, move the owner's existing data into their account, add a demo account, and make the app ready for other people to download and run with their own keys.

Technical approach: each user gets their own database file and uploads folder. The one function that opens the database uses the signed-in user and refuses to open anything without one, so another user's record cannot be reached by any route or background job. The `fastapi-users` library handles passwords, sessions, and emailed links. One guard rejects every signed-out request except a short list of login routes. Details are in [research.md](./research.md).

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React 18; Node.js 22.x

**Primary Dependencies**: Existing FastAPI, React, Vite, and SQLite. New: `fastapi-users[sqlalchemy]>=15.0.5,<16` and `aiosqlite`. No new frontend packages.

**Storage**: A new `accounts.db` for users, sessions, and limits. One existing-format `laidoff.db` and `uploads/` per user, with no table changes. See [data-model.md](./data-model.md).

**Testing**: pytest with temporary folders, two signed-in users, the existing fake mailbox, scripted model, and clock. Vitest for the login pages and navigation. No network.

**Target Platform**: Local macOS 12.5, this computer only, no Docker

**Project Type**: Local web application with separate backend and frontend, plus a small command for account tasks

**Performance Goals**:
- Checking the session adds under 20 milliseconds to a request.
- Registered and unregistered addresses differ by under 100 milliseconds (FR-018).
- Demo reset takes under 1 minute.

**Constraints**:
- No hand-written password, session, or link handling (FR-005).
- The owner's original data is never edited or deleted.
- Signup works in a fresh download with no outside service.
- Every new route is private unless it is added to the open list.
- Existing routes keep their addresses and answers.
- No secrets, tokens, or addresses in logs. WCAG AA, 375px and 1440px.

**Scale/Scope**: A few accounts per copy. 97 existing routes, 37 tables, 8 sections, and 4 new pages.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| I. Python 3.12 | Pass | The library was installed and run on Python 3.12.13 |
| II. Automated tests | Pass | Every requirement area maps to a test file in [quickstart.md](./quickstart.md) |
| III. No secrets in code or git | Pass | The signing key is made on first start and kept in the data folder. FR-038 adds a check of files and history |
| IV. macOS 12.5 without Docker | Pass | The trial ran on macOS 12.5 using ready-made packages |
| V. Simplicity and few dependencies | Pass, with justification | Two direct packages. See Complexity Tracking |
| VI. UI design | Pass | Existing components and design guide. See [contracts/ui.md](./contracts/ui.md) |
| Approved stack and no unapproved frameworks | Pass | A supporting library for FastAPI. The owner asked for an established auth library on 2026-12-29. Django was rejected because it is a second framework |

Post-design re-check: still Pass. The design adds no change to existing tables or routes, and no frontend package.

## Project Structure

### Documentation (this feature)

```text
specs/019-user-accounts-login/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── api.md
│   ├── commands.md
│   └── ui.md
├── checklists/
│   └── requirements.md
└── tasks.md             # created later by /speckit-tasks
```

### Source Code (repository root)

```text
backend/
├── requirements.txt             # two new packages
├── app/
│   ├── current_user.py          # new: who a request or job is running for
│   ├── accounts.py              # new: accounts.db, library setup, limits
│   ├── auth_guard.py            # new: rejects signed-out requests
│   ├── accounts_cli.py          # new: reset, assign, and demo commands
│   ├── existing_data.py         # new: backup, move, and check
│   ├── demo_data.py             # new: made-up content
│   ├── common_passwords.txt     # new: refused passwords
│   ├── api/auth.py              # new: login routes
│   ├── db.py                    # open the current user's database and uploads
│   ├── main.py                  # guard, login routes, startup and reminders per user
│   ├── reminder_job.py          # one user at a time, skip demo
│   ├── emailer.py               # account emails, none for demo
│   ├── jobs_agent.py            # carry the user into background threads
│   ├── agent_tracing.py         # masks per run
│   ├── agent_web.py             # search provider per user
│   └── api/journals.py          # unlock tied to user and login
└── tests/
    ├── conftest.py              # sign in the shared test client, add a second user
    ├── test_auth_access.py
    ├── test_auth_ownership.py
    ├── test_auth_login.py
    ├── test_auth_background.py
    ├── test_existing_data.py
    ├── test_demo_account.py
    └── test_shared_files.py

frontend/
├── src/
│   ├── App.tsx                  # check the session, then login or the app
│   ├── api.ts                   # login calls, one place that handles 401
│   ├── styles.css
│   └── components/
│       ├── NavBar.tsx           # Log out
│       └── auth/                # new: shared layout, Login, Signup, ResetPassword, ConfirmEmail
└── tests/
    └── auth.test.tsx

README.md                        # accounts, setup, own keys, updating
docs/SECURITY.md                 # login, what stays on the computer, limits
```

**Structure Decision**: Keep the current layout. Ownership is enforced in `db.py` and `auth_guard.py`, so the existing route files need almost no change. Account code stays in new files.

**Build order**: current user and per-user database, then the guard and login, then background jobs, then existing data, then pages, then demo, then sharing. The app must not be used with real data until the ownership and access tests pass.

## Risks

| Risk | Handling |
| --- | --- |
| Existing data is damaged in the move | Originals are never changed, a backup is made first, and counts and file contents are compared before the folder is put in place |
| A background job runs for the wrong user | The user is carried into the thread explicitly, and a job without one cannot open a database |
| The current user does not reach code that LangGraph runs in its own threads | Covered by a test that runs research for two users at the same time |
| The library stops getting security updates | It is pinned, all use is in `accounts.py`, and its replacement can be reviewed there |
| Existing tests assume no login | The shared test client signs in once, so most tests need no change |
| Personal details in shared files | Checked before sharing. A first search found the owner's name in the GitLab address in `README.md`, and a real employer used as an example in two files in `specs/018-cash-in-company-research/` |

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations. The new dependency is recorded here because Principle V requires a reason.

| Addition | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| `fastapi-users[sqlalchemy]` | The owner requires an established library for passwords, sessions, and links | The standard library can hash passwords, but we would have to write the session and link handling ourselves |
| `aiosqlite`, and SQLAlchemy through the library | The library's own storage adapter for SQLite uses them | Writing our own adapter would save packages but put more hand-written code in the login path. They are used only for `accounts.db` |
