---

description: "Task list for user accounts and login"
---

# Tasks: User Accounts and Login

**Input**: Design documents from `/specs/019-user-accounts-login/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.md, contracts/commands.md, contracts/ui.md, quickstart.md

**Tests**: Included. The spec (FR-032, FR-033) and the constitution require them.

**Organization**: Tasks are grouped by user story, in priority order. User Story 9 (P2) comes before User Story 8 (P3).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on an unfinished task)
- **[Story]**: The user story the task belongs to
- Fields are cited as data-model.md `Entity.field`. The rules for each field are there and are not repeated here

**Safety rule for every task**: Use a temporary `LAIDOFF_DATA_DIR`. Do not open, move, or change the real data folder. Tests send no email and use no API credits.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Add the library and record the starting point

- [X] T001 Run `.venv/bin/python -m pytest`, `npm --prefix frontend test`, and `npm --prefix frontend run build`, and record the results under "Automated tests" in `specs/019-user-accounts-login/quickstart.md`. Expected failures are two in `backend/tests/test_datadir.py` and one holiday test in `frontend/tests/calendar.test.tsx`
- [X] T002 Add `fastapi-users[sqlalchemy]>=15.0.5,<16` and `aiosqlite` to `backend/requirements.txt`, install them in `.venv`, and confirm the T001 backend results do not change
- [X] T003 [P] Add `backend/app/common_passwords.txt`: common passwords of 12 or more characters, in lower case, one per line. The list was written for this project instead of copied from a published one, so it has no outside license and is shorter. The first line says so

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Give every request and job a current user, and make the database open only that user's files

**⚠️ CRITICAL**: No user story can start until this phase is complete

- [X] T004 Create `backend/app/current_user.py` for the data-model.md "Current user" item: a context variable holding the user ID and session, an `as_user(user_id, session=None)` context manager that restores the earlier value, `require_user_id()` that raises `NoCurrentUser`, and a check that the ID is a UUID before it is used in a path
- [X] T005 In `backend/app/db.py`, keep `data_dir()` as the shared folder and add `user_dir()`, which is `users/<user id>/` for the current user. Make `db_path()`, `uploads_dir()`, and `connect()` use it, create new folders readable only by the computer user, and raise `NoCurrentUser` without creating any file when there is no user. Do not change any table (depends on T004)
- [X] T006 Create the `accounts.db` tables in `backend/app/accounts.py` with the library's SQLAlchemy base classes, following data-model.md `user.id`, `user.email`, `user.hashed_password`, `user.is_active`, `user.is_verified`, `user.is_superuser`, `user.must_confirm`, `user.is_demo`, `user.reset_link_hash`, `user.confirm_link_hash`, `user.created_at`, `accesstoken.token`, `accesstoken.user_id`, `accesstoken.created_at`, and `accesstoken.last_used_at` (each defined in data-model.md). Choose the file from `LAIDOFF_DATA_DIR` at startup, not at import, so tests can use separate folders
- [X] T007 In `backend/app/accounts.py`, set up the library's user manager, Argon2 hashing, database session strategy, and cookie transport as described in research.md sections 2 and 4. Create `accounts.key` on first start, readable only by the computer user. Do not write any code that hashes, creates, or verifies a password, session value, or link (depends on T006)
- [X] T008 In `backend/tests/conftest.py`, make the `client` fixture create a user and session directly through the library in `backend/app/accounts.py`, because the login routes do not exist yet, and set that user as current in the test itself so tests that call `db` directly still work. Add `signed_out_client`, `second_client` for user B, and `accounts` helpers. Clear the current user after each test (depends on T005, T007)
- [X] T009 Update the tests that build their own app or database without the `client` fixture: `backend/tests/test_agent_web.py`, `backend/tests/test_jobs_agent.py`, and `backend/tests/test_local_request.py`. Change only their setup, not what they check (depends on T008)

**Checkpoint**: Opening the database without a user fails. Existing tests are ready to run once login routes exist

---

## Phase 3: User Story 1 - Only signed-in users get in, and each sees only their own data (Priority: P1) 🎯 MVP

**Goal**: People sign up and log in, everything else needs a session, and no one can reach another person's data

**Independent Test**: Create users A and B with a record in every section and an uploaded file. As A, try every address with B's IDs. Every attempt fails and B's data is unchanged. Every private route rejects a signed-out request

### Tests for User Story 1

> Write these first and confirm they fail

- [X] T010 [P] [US1] Write `backend/tests/test_auth_access.py`: read every operation from `app.openapi()["paths"]`, call each one signed out, and expect the `401` in contracts/api.md unless it is on the open list there. Also check `/docs`, `/redoc`, and `/openapi.json`. Fail if the number of operations does not match the routes declared in `backend/app/api/` plus the root route. Do not use `app.routes` (research.md section 3)
- [X] T011 [P] [US1] Write `backend/tests/test_auth_ownership.py`: fill A and B with a record for every row of the record table in data-model.md, and keep a copy of B's database and files. As A, call every operation that has an ID in its address with B's ID and expect the same answer as for a made-up ID. Then send B's `resume_id`, `person_id`, and other linked IDs in A's request bodies and expect a refusal. Check that A's lists, totals, EDD exports, and downloads contain nothing of B's. Confirm B's rows and file contents are identical at the end. Fail if an operation with an ID has no case
- [X] T012 [P] [US1] Write `backend/tests/test_auth_login.py` signup and login tests with email off, from contracts/api.md: new address, invalid address, short password, common password, letter case and spaces in the address, correct login, cookie flags, and an empty app after signup. Confirm the saved password is Argon2id and appears in no log
- [X] T013 [P] [US1] Write `frontend/tests/auth.test.tsx` for: loading before the session is known, a signed-out visit to each section showing login with no private request sent, returning to the requested section after login including `#calendar?event=1`, ignoring a return address outside the app, and signing up. Add a signed-in session answer to `frontend/tests/helpers.ts` so existing tests keep working

### Implementation for User Story 1

- [X] T014 [US1] In `backend/app/accounts.py`, add signup and login using the library, the password rules through its `validate_password` hook with `backend/app/common_passwords.txt`, and creation of the user's folder and tables with `db.init_db()`. Apply data-model.md `user.email` and `user.must_confirm`
- [X] T015 [US1] Create `backend/app/api/auth.py` with `GET /api/auth/session`, `POST /api/auth/signup`, and `POST /api/auth/login` for the email-off cases in contracts/api.md (depends on T014)
- [X] T016 [US1] Create `backend/app/auth_guard.py`: check the session through the library, set the current user for the rest of the request, and answer `401` to everything not on the open list in contracts/api.md. Keep the list in one place, matched by method and exact address (depends on T007)
- [X] T017 [US1] In `backend/app/main.py`, add the login routes and the guard, with the Host and Origin check still first and `no-store` still on every `/api` answer, including `401`. Start `accounts.db` at startup. Update the tables of every user's database, and mark interrupted runs as stopped for every user (depends on T015, T016)
- [X] T018 [US1] Run `backend/tests/test_auth_ownership.py` and fix any route in `backend/app/api/` that answers differently for B's ID than for a made-up ID, or accepts a link to a record that does not exist
- [X] T019 [US1] In `frontend/src/api.ts`, add session, signup, and login calls, and one shared place that reports a `401` to the app
- [X] T020 [US1] Create `AuthPage.tsx`, `Login.tsx`, and `Signup.tsx` in `frontend/src/components/auth/` with the working fields and messages in contracts/ui.md, using `Field`, `Button`, and `StatusMessage` from `frontend/src/components/shared/`
- [X] T021 [US1] In `frontend/src/App.tsx`, check the session first, show the login pages when signed out, remember the requested section, and rebuild the signed-in part when the person changes. Move the current contents into a signed-in component without changing them (depends on T019, T020)
- [X] T022 [US1] Run all tests in `backend/tests/` and `frontend/tests/` and confirm only the failures recorded in T001 remain

**Checkpoint**: Accounts and ownership work. Do not use this with real data yet

---

## Phase 4: User Story 2 - Existing data moves to the owner's account (Priority: P1)

**Goal**: The owner's current data moves into their account with nothing lost and no one else able to claim it

**Independent Test**: With a made-up copy of old data, create two accounts. Both are empty. Assign the data to one. Every record and file matches, and the other account is still empty

### Tests for User Story 2

- [X] T023 [P] [US2] Write `backend/tests/test_existing_data.py` with made-up data in the old layout, including a journal and an older table format. Cover: new accounts are empty while data is unassigned; the startup message; a successful move with matching rows and file contents; the original files byte-for-byte unchanged; the backup; every stop message in contracts/commands.md; `--replace`; a second run; the same journal password opening the same entries; and approvals, dates, and research unchanged
- [X] T024 [US2] In `backend/tests/test_existing_data.py`, stop the move at each step in research.md section 8 and run it again. Expect the full data once, with no duplicates (depends on T023)

### Implementation for User Story 2

- [X] T025 [US2] Add the `existing_data` table in `backend/app/accounts.py`, following data-model.md `existing_data.id`, `existing_data.user_id`, `existing_data.assigned_at`, and `existing_data.backup_path` (each defined in data-model.md)
- [X] T026 [US2] Create `backend/app/existing_data.py` with the five steps in research.md section 8. Open the original database read-only. Change nothing in the original files, and put the new folder in place only after every count and file matches (depends on T025)
- [X] T027 [US2] Create `backend/app/accounts_cli.py` with `assign-existing-data` and `--replace` as in contracts/commands.md. Hold a lock file in the data folder while the app runs, taken in `backend/app/main.py`, so the command can refuse to start (depends on T026)
- [X] T028 [US2] In `backend/app/main.py`, show the startup message in contracts/commands.md when old data is unassigned

**Checkpoint**: The move is proven on made-up data. The owner's real data is still untouched

---

## Phase 5: User Story 3 - Log out, and sessions that end (Priority: P1)

**Goal**: Logging out or waiting too long ends the session on the server

**Independent Test**: Copy a session, log out, and use the copy. It is rejected. Repeat with sessions past each time limit

### Tests for User Story 3

- [X] T029 [P] [US3] Add to `backend/tests/test_auth_login.py`: a copied session fails after logout; a second browser stays signed in; a session fails after 7 days unused and 30 days after login, just before and just after each limit; use extends the 7 days but not the 30
- [X] T030 [P] [US3] Add to `backend/tests/test_journals.py`: a journal token fails after logout, after a new login, and for another user; resetting one user's journals leaves another user's unlocked
- [X] T031 [P] [US3] Add to `frontend/tests/auth.test.tsx`: Log out returns to login with no message; a `401` clears the page and shows "You were signed out. Log in to continue."; a page restored by the browser checks the session before showing anything; a different person sees nothing from the earlier one

### Implementation for User Story 3

- [X] T032 [US3] In `backend/app/accounts.py`, apply data-model.md `accesstoken.created_at` and `accesstoken.last_used_at` through the library's session storage class
- [X] T033 [US3] Add `POST /api/auth/logout` in `backend/app/api/auth.py` as in contracts/api.md
- [X] T034 [US3] In `backend/app/api/journals.py`, follow the data-model.md "Journal unlock" item: save the user and login session with each journal token, check both, and clear only the current user's tokens on reset and logout
- [X] T035 [US3] Add **Log out** and the signed-in email to `frontend/src/components/NavBar.tsx`, with the signed-out message and restored-page check in `frontend/src/App.tsx`, as in contracts/ui.md

**Checkpoint**: Sessions end on the server

---

## Phase 6: User Story 4 - Agents and background jobs stay inside one user's data (Priority: P1)

**Goal**: Research, drafting, scoring, and reminders use only one user's data

**Independent Test**: A and B have jobs at the same company with different people, resumes, and research. Run A's research and both users' reminders. Nothing of B's appears in A's results, and each reminder goes to its own user

### Tests for User Story 4

- [X] T036 [P] [US4] Write `backend/tests/test_auth_background.py` for: only A's people, resume, and earlier research are used; B's search cache is not reused; A's run continues after A logs out; a job without a user opens nothing and logs no private text; and each due reminder goes only to its owner's saved address, or nowhere if none is saved
- [X] T037 [US4] In `backend/tests/test_auth_background.py`, run research for A and B at the same time with the scripted model. Confirm each result, log, and trace mask holds only that user's data, including in code LangGraph runs in its own threads (depends on T036)

### Implementation for User Story 4

- [X] T038 [US4] In `backend/app/jobs_agent.py`, make `start_background()` carry the current user into the new thread and refuse to start without one
- [X] T039 [P] [US4] In `backend/app/reminder_job.py` and `reminder_loop()` in `backend/app/main.py`, go through users one at a time with `as_user`. One user's failure must not stop the others, and slow email must not block requests
- [X] T040 [P] [US4] In `backend/app/agent_tracing.py`, follow the data-model.md "Trace masks" item by keeping one set per run
- [X] T041 [P] [US4] In `backend/app/agent_web.py`, read the search provider from the current user's settings and remove the shared value and its load at startup in `backend/app/main.py`

**Checkpoint**: All P1 stories work. This is the first point where the owner may move real data, after the checks in quickstart.md

---

## Phase 7: User Story 5 - Login that does not leak or allow guessing (Priority: P2)

**Goal**: Login does not reveal who has an account, and repeated guessing is stopped

**Independent Test**: With email on, compare every answer for registered and unregistered addresses, then fail repeatedly for each. The answers and limits match

### Tests for User Story 5

- [X] T042 [P] [US5] Add to `backend/tests/test_auth_login.py`: the same login answer for an unknown address, a wrong password, and an account waiting for confirmation; the 5 and 20 limits, their end after 15 minutes, and the same behavior for unknown addresses; limits kept after a restart; and response times within FR-018. Mark the timing test so it can be rerun alone if the computer is busy
- [X] T043 [P] [US5] Add to `backend/tests/test_auth_login.py`, with the fake mailbox: the same signup answer for new and registered addresses; the "already have an account" email; confirming with the link and password; a wrong password, used, expired, or older link; signing up again while waiting; the limit of 3 emails an hour; and no link in any log

### Implementation for User Story 5

- [X] T044 [US5] Add the `login_failure` and `email_request` tables and limits in `backend/app/accounts.py`, following data-model.md `login_failure.id`, `login_failure.email_key`, `login_failure.source`, `login_failure.at`, `email_request.id`, `email_request.email_key`, and `email_request.at` (each defined in data-model.md). Check the limit before the password
- [X] T045 [US5] Add account emails to `backend/app/emailer.py` with the links and wording in contracts/api.md. Send them after the response, and never log a link
- [X] T046 [US5] Add email-on signup, the login limit, and `POST /api/auth/confirm` in `backend/app/accounts.py` and `backend/app/api/auth.py` as in contracts/api.md. Apply data-model.md `user.confirm_link_hash`, `user.is_verified`, and `user.must_confirm` (depends on T044, T045)
- [X] T047 [US5] Create `frontend/src/components/auth/ConfirmEmail.tsx`, and show the "check your email" and limit messages in `Signup.tsx` and `Login.tsx` in the same folder. Test them in `frontend/tests/auth.test.tsx`

**Checkpoint**: Guessing is limited, and answers do not reveal accounts

---

## Phase 8: User Story 6 - Reset a forgotten password (Priority: P2)

**Goal**: A person can get back in, by email or with a command

**Independent Test**: Reset by link and by command. The old password, the used link, and earlier sessions all stop working

### Tests for User Story 6

- [X] T048 [P] [US6] Add to `backend/tests/test_auth_login.py`: the same answer for every address with email on and off; a link that works once; expired, changed, and older links refused; a refused password leaving the link usable; every session ended; the login limit cleared; and the journal password unchanged
- [X] T049 [P] [US6] Write `backend/tests/test_accounts_cli.py`: reset by command with matching and non-matching passwords, an unknown address, nothing shown or logged, sessions ended, the limit cleared, and a waiting account becoming usable

### Implementation for User Story 6

- [X] T050 [US6] Add `POST /api/auth/forgot-password` and `POST /api/auth/reset-password` in `backend/app/accounts.py` and `backend/app/api/auth.py`. Apply data-model.md `user.reset_link_hash`, and end every session through the library's "after reset" hook
- [X] T051 [US6] Add `reset-password` to `backend/app/accounts_cli.py` as in contracts/commands.md, using the library for the password and ending sessions the same way (depends on T050)
- [X] T052 [US6] Create `frontend/src/components/auth/ResetPassword.tsx` with the email, command, and new-password views in contracts/ui.md. Test them in `frontend/tests/auth.test.tsx`

**Checkpoint**: No one is locked out for good

---

## Phase 9: User Story 7 - A login page that looks like Dorood (Priority: P2)

**Goal**: The login pages match the app and work for everyone

**Independent Test**: Compare the pages with the app at 375px and 1440px, and use them with only the keyboard

### Tests for User Story 7

- [X] T053 [P] [US7] Add to `frontend/tests/auth.test.tsx`: the name Dorood and the exact line "For the days after a layoff."; no navigation when signed out; labels, `autocomplete` values, focus after an error, and focus on page change; a signed-in visit to `#login` or `#signup` going to `#profile`; and Log out in both the bar and the menu

### Implementation for User Story 7

- [X] T054 [US7] Style the login pages and the navigation bar's Log out in `frontend/src/styles.css`, following contracts/ui.md and `docs/design/DESIGN.md`. Use a secondary gray that meets 4.5:1
- [X] T055 [US7] Finish focus, labels, and error links in the files in `frontend/src/components/auth/` until T053 passes
- [X] T056 [US7] Check every login page and the navigation bar in the browser at 375px and 1440px, signed in and signed out, and fix problems in `frontend/src/styles.css`

**Checkpoint**: The login pages are ready to record

---

## Phase 10: User Story 9 - Download Dorood and use it with your own keys (Priority: P2)

**Goal**: Someone else can run the app from the download, with their own keys and nothing of the owner's

**Independent Test**: Clone into a new folder, follow only the README, and create an account. It works without keys. Add keys, and only those are used

### Tests for User Story 9

- [X] T057 [P] [US9] Write `backend/tests/test_shared_files.py`: Git tracks no `.env`, database, upload, `accounts.key`, or backup; `.env.example` has only empty values except non-secret defaults; and no code has a built-in key
- [X] T058 [P] [US9] Add tests in `backend/tests/test_auth_access.py` that, with no keys, everything except AI, web research, and email works, and that each unavailable feature names the missing key and how to add it, without showing any value

### Implementation for User Story 9

- [X] T059 [US9] Update the unavailable messages in `backend/app/money_ai.py`, `backend/app/search_provider.py`, `backend/app/emailer.py`, and the pages that show them, to name the missing key and point to `.env`. Update the tests that check the old wording
- [X] T060 [US9] Update `README.md`: accounts, first signup, own keys, updating to a newer version without losing data, the account commands, new tests, and the data folder layout. Remove statements that there is no sign-in
- [X] T061 [P] [US9] Update `docs/SECURITY.md`: login, sessions, limits, what stays unencrypted, the shared-port cookie limit in research.md section 4, and that the app must not be hosted before stored files are encrypted
- [X] T062 [US9] Search all tracked files, images in `docs/screenshots/`, and the full Git history for API keys, private files, and the owner's personal details. List what is found for the owner, starting with the GitLab address in `README.md` and the employer named in `specs/018-cash-in-company-research/research.md` and `specs/018-cash-in-company-research/contracts/api.md`. Do not rewrite history, push, or make the repository public without the owner's approval
- [X] T063 [US9] Clone into a temporary folder, follow only `README.md`, and time it from download to a running login page. Fix any missing step. The limit is 15 minutes

**Checkpoint**: Ready to share once the owner approves the T062 list

---

## Phase 11: User Story 8 - A demo account for recording (Priority: P3)

**Goal**: The owner can record every section with made-up data

**Independent Test**: Create the demo, open all eight sections, change something, and reset it. The starting content returns and other accounts do not change

### Tests for User Story 8

- [X] T064 [P] [US8] Write `backend/tests/test_demo_account.py`: no demo until it is created; made-up content in all eight sections, with finished research, a fit score, and drafts; only `example.com` addresses and reserved phone numbers; no email from reminders or the test button; reset restores the content and leaves other accounts identical; and no API credits used

### Implementation for User Story 8

- [X] T065 [US8] Create `backend/app/demo_data.py` with made-up content for every section, saved through the functions in `backend/app/db.py`, with dates relative to today and a generated resume file
- [X] T066 [US8] Add `demo create` and `demo reset` to `backend/app/accounts_cli.py` as in contracts/commands.md, using data-model.md `user.is_demo`. Build the new folder first, then swap it in (depends on T065)
- [X] T067 [P] [US8] In `backend/app/emailer.py`, `backend/app/reminder_job.py`, and `backend/app/api/events.py`, send no email for the demo account and return the message in contracts/api.md
- [X] T068 [US8] Add the demo commands to `README.md`, and check all eight sections in the browser at 1440px and 375px

**Checkpoint**: Ready to record

---

## Phase 12: Polish & Cross-Cutting Concerns

**Purpose**: Final checks across every story

- [X] T069 [P] Search `backend/app/` for code that hashes, creates, or checks a password, session, or link outside the library (FR-005), and for any database or upload path that does not go through `backend/app/db.py`. The journal password is the one allowed exception
- [X] T070 [P] Run `pip-audit` on `backend/requirements.txt` and `npm audit --omit=dev` in `frontend/`, and update the results in `README.md`
- [X] T071 Run all tests in `backend/tests/` and `frontend/tests/`, and the frontend build, again. Only the failures recorded in T001 may remain
- [X] T072 Do every hand check in `specs/019-user-accounts-login/quickstart.md` in a temporary data folder, using made-up data for the existing-data step
- [X] T073 Tell the owner the app is ready and give the steps to move their real data from `specs/019-user-accounts-login/contracts/commands.md`. The owner runs the command. Do not run it for them without asking

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Needs Setup. Blocks every story
- **User stories**: Need Foundational and User Story 1, because every other story needs a signed-in user
- **Polish (Phase 12)**: Needs every story

### User Story Dependencies

```text
Setup → Foundational → US1 ─┬─► US2 ─────────────┐
                            ├─► US3 ─┬─► US7 ────┤
                            ├─► US4 ─┼─► US8 ────┼─► Polish
                            └─► US5 ─┴─► US6 ────┤
                                         US9 ────┘
```

- **US2**: Needs US1 only
- **US3**: Needs US1 only
- **US4**: Needs US1 only
- **US5**: Needs US1 only
- **US6**: Needs US5 for emails and limits, and US2 for the command file
- **US7**: Needs US1, US3, US5, and US6, because it finishes all their pages
- **US9**: Needs US1 to US7, because the README describes them
- **US8**: Needs US2 for the command file and US4 for reminders

### Within Each User Story

- Write the tests first and see them fail
- Database, then account code, then routes, then pages
- Finish the checkpoint before moving on

### Parallel Opportunities

- T003 can run beside T002
- After US1: US2, US3, US4, and US5 can start together, taking turns in `backend/app/main.py`, `backend/app/accounts.py`, and `backend/app/api/auth.py`
- T010 to T013, T029 to T031, T042 and T043, T048 and T049, and T057 and T058 can be written together. Where two share a test file, agree on the order of edits
- T039, T040, and T041 change different code, except for short edits in `backend/app/main.py`

---

## Parallel Example: User Story 1

```bash
Task: "T010 Every route rejects a signed-out request, in backend/tests/test_auth_access.py"
Task: "T011 User A cannot reach user B's data, in backend/tests/test_auth_ownership.py"
Task: "T012 Signup and login, in backend/tests/test_auth_login.py"
Task: "T013 Login pages and redirects, in frontend/tests/auth.test.tsx"
```

## Parallel Example: User Story 4

```bash
Task: "T039 Reminders one user at a time, in backend/app/reminder_job.py"
Task: "T040 Trace masks per run, in backend/app/agent_tracing.py"
Task: "T041 Search provider per user, in backend/app/agent_web.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Finish Setup and Foundational
2. Finish User Story 1
3. **Stop and check**: both acceptance tests from the request must pass
4. Try it with a temporary folder only

### First Version for the Owner

User Stories 1 to 4. This is the smallest version that is safe with real data, because it includes the data move, real logout, and separate background jobs.

### Incremental Delivery

1. US1 to US4: safe for the owner
2. US5 to US7: limits, reset, and finished pages
3. US9: ready to share
4. US8: ready to record. It can move earlier, right after US4, if the video comes first

---

## Notes

- [P] tasks use different files and do not need an unfinished task
- Do not commit, push, or change Git history unless the owner asks
- Each checkpoint is a place to stop and check
