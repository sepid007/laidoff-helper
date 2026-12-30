# Research: User Accounts and Login

**Date**: 2026-12-29 | **Plan**: [plan.md](./plan.md)

## 1. How each user's data is kept apart

**Decision**: Give each user their own database file and uploads folder, `users/<user id>/laidoff.db` and `users/<user id>/uploads/`. `db.connect()`, `db.db_path()`, and `db.uploads_dir()` use the current user, which is set for the length of a request or background job. With no current user they raise an error and open nothing. Accounts and sessions live in a separate `accounts.db`.

**Rationale**:
- Every database call already goes through `db.connect()`, and every upload path through `db.uploads_dir()`. The rule is enforced in one place instead of in about 260 separate statements, so a forgotten filter cannot leak data.
- Another user's ID is not in the opened file. The existing "not found" answers then meet FR-012, and a link to another user's record fails the existing checks and foreign keys (FR-013).
- All 37 tables stay as they are, including the single-row tables (`profile`, `checklist`, `journal_lock`, `money_settings`, `money_unemployment`, `jobs_certification`), the fixed `default-1` task IDs, and journals keyed by date. A shared database would need every one of these rebuilt.
- Research reuse and the search cache stay within one user with no change (FR-016).
- Moving the existing data is a copy of one file and one folder, not a rewrite of every row.

**Alternatives considered**:
- *An owner column on every table*: rejected. It touches every query, needs rebuilt keys on at least seven tables, and one missed filter exposes private data.
- *Separate app folders with no accounts*: rejected. It does not give login or sessions.

**Consequences**: Schema updates run for each user's file at startup. No query can span users, and no feature needs one.

## 2. Authentication library

**Decision**: `fastapi-users[sqlalchemy]` 15.x with `aiosqlite`, pinned to `>=15.0.5,<16`. Use its user manager, its Argon2 password hashing, its database session strategy, its cookie transport, and its reset and verification tokens.

**Rationale**: It is made for FastAPI, runs fully inside the app, and needs no outside account. A trial in a temporary environment on macOS 12.5 with Python 3.12 and this project's installed versions showed:

| Check | Result |
| --- | --- |
| Installs with the current packages | Yes, no conflicts |
| Password storage | Argon2id |
| Same address in different letter case | Refused as a duplicate |
| Median failed login, known and unknown address | 28.8 ms and 28.9 ms |
| Confirmation link used twice | Refused |
| Reset link used after the password changed | Refused |
| Logged-out session | Rejected |
| Older reset link after a newer one was requested | **Accepted, so the app must refuse it** |
| Session after a password reset | **Still valid, so the app must end it** |

**Maintenance status**: The project has been in maintenance mode since October 2025. Security and dependency updates continue, and new features do not. The latest release is 15.0.5, March 2026. This meets FR-005 because the features needed here are complete and security fixes are still made. Its successor, Reauth, describes itself as early-stage with changing interfaces.

**Alternatives considered**:

| Option | Why not |
| --- | --- |
| Django's auth | The most established, but it adds a second web framework, which the constitution allows only with specific approval |
| TinySesam | Needs Python 3.13. The project uses 3.12 |
| better-auth-server, olauth, regstack | New or alpha projects without an established record |
| Auth0, Clerk, and similar services | Every person who downloads the app would need an account with that company |
| Hashing library plus our own sessions | FR-005 forbids it |

**What Dorood adds, using the library's documented extension points**:
- *Only the newest link works*: the manager's "after request" hooks save a fingerprint of the newest link. A link that does not match is refused before the library checks it.
- *Password change ends sessions*: the "after reset" hook deletes that user's session rows.
- *7-day idle limit*: the session table gains a last-used time, and the session lookup also requires it to be recent. The library enforces the 30-day limit.
- *Password rules*: the `validate_password` hook requires 12 to 1,024 characters and refuses a bundled list of common passwords.

None of these creates, hashes, or verifies a password, session value, or link.

## 3. Requiring sign-in

**Decision**: One guard in front of the whole backend refuses every request without a valid session, except a short written list: `/` and the signed-out routes in [contracts/api.md](./contracts/api.md). It sets the current user for the rest of the request.

**Rationale**: A new route is private unless someone adds it to the list, which FR-009 and FR-033 require. The API documentation pages also need sign-in. The existing Host and Origin check stays in front of the guard.

**How the tests find every route**: Read them from `app.openapi()["paths"]`, which lists all 97 operations today, 50 with an ID in the address. Do not use `app.routes`: this FastAPI version keeps included routers nested there, so a simple loop finds only 5 and the test would pass without checking anything. The test also compares its count with the routes declared in `backend/app/api/`, so a route hidden from the list fails it.

**Alternatives considered**: *A sign-in dependency on each router* - rejected, because a new router could be added without it.

## 4. Session cookie

**Decision**: An `HttpOnly`, `SameSite=Strict` cookie named `dorood_session`, for the whole site, for up to 30 days. It is not marked `Secure`, because the app runs over plain `http` on this computer.

**Rationale**: Page scripts cannot read it, and other websites cannot send it. File links that open in a new tab keep working without a token in the address. Email links open a page first, and that page then sends the cookie itself.

**Known limit**: Browsers share cookies between ports on the same address, so another app running on `127.0.0.1` could receive it. This is listed in `docs/SECURITY.md`.

## 5. Background work

**Decision**:
- `start_background()` carries the current user into the new thread and refuses to start without one.
- The reminder loop goes through the users one at a time, sets each as current, and skips demo accounts. One user's failure does not stop the others.
- At startup, each user's database is updated and their interrupted runs are marked as stopped.

**Shared state found in the code, and its fix**:

| Where | Problem with several users | Fix |
| --- | --- | --- |
| `agent_tracing._mask_values` | Two runs at once would overwrite each other's list of names to hide in traces | Keep the list per run |
| `agent_web._provider_name` | One user's search provider would apply to everyone | Read it from the current user's settings |
| `journals._sessions` | A journal token is not tied to a user or a login | Store the user and login session with it, and check both |
| `reset_journals()` clears every token | It would lock everyone's journals | Clear only the current user's |

## 6. Email on and off

**Decision**: Email counts as set up when `RESEND_API_KEY` has a value. Each account records whether it must confirm its address, decided at signup.
- *Off*: signup creates the account and signs the person in. Reset uses the command.
- *On*: signup, resend, and reset always give the same answer and send the email after responding.
- *On, address already registered*: that address gets a note that it already has an account.
- *Confirming*: the page asks for the password as well as the link. Without this, someone could sign up with another person's address and have that person activate it.
- The reset command also clears the need to confirm, so nobody is stuck if email is turned off later.

## 7. Limits

**Decision**: Save failed logins and email requests in `accounts.db`, so limits survive a restart. Check the limit before the password. Record unknown addresses the same way as known ones. Delete rows after 24 hours.

**Note**: Every request comes from this computer, so "20 from one source" is in practice a limit for the whole copy.

## 8. Moving the existing data

**Decision**: A command, not a page. Steps:
1. Copy the current database and uploads to `backups/before-accounts-<date and time>/` and check the copy.
2. Build `users/<id>.partial/` from the originals, using SQLite's own backup function, and update its tables.
3. Compare the number of rows in every table, and the size and SHA-256 of every file.
4. Rename the folder into place in one step, then record the assignment in `accounts.db`.
5. Leave the original files unchanged and say they can be deleted once the owner has checked their account.

**Rationale**: Nothing the owner has is edited or deleted. If it stops before step 4, running it again starts over from the originals. If it stops between the rename and the record, the next run sees the finished folder, checks it, and only adds the record.

**Account that already has data**: The command stops and explains. `--replace` backs up that account first, then continues.

## 9. Demo account

**Decision**: A command creates the account as `demo@example.com`, asks for a password, and fills it with made-up data through the same functions the app uses. That password also opens the demo journals. Dates are set relative to today so the content always looks current. Reset builds a fresh folder and swaps it in.

**Rationale**: Using the app's own functions keeps the content valid as the app changes. The finished research, score, and drafts are stored examples, so creating them uses no API credits. `example.com` is reserved and cannot belong to anyone.

**Alternatives considered**: *A saved database file in the repository* - rejected. It goes stale when tables change and is hard to review.

## 10. Browser side

**Decision**: Keep the current `#` addresses and add `#login`, `#signup`, `#reset`, and `#confirm`. The app asks who is signed in before showing anything. Any "not signed in" answer returns it to login. The signed-in part is rebuilt for each user, so nothing from one account stays on screen for the next.

**Rationale**: No router package is needed. Email links put the token after `#`, so it never reaches server logs. Return addresses are accepted only if they are one of the app's own sections.
