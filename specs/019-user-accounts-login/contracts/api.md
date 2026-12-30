# API Contract: Accounts and Login

## Access rule for every route

| Request | Answer |
| --- | --- |
| Wrong Host or Origin | `403`, as today |
| No session, or an ended or expired one, on any route not listed as open | `401 {"detail": "Log in to continue."}` |
| Signed in, but the ID belongs to another user | The route's existing `404`, the same as for an ID that does not exist |
| Signed in, but the body names another user's record | The route's existing `400` or `404` for an unknown record |

Existing routes keep their addresses, bodies, and answers. API answers keep `Cache-Control: no-store`, including files.

**Open routes**: `/`, and the `/api/auth/` routes below that say "open". `/docs`, `/redoc`, and `/openapi.json` need a session.

## `GET /api/auth/session` (open)

`200 {"signed_in": false, "email_enabled": false}`

`200 {"signed_in": true, "email_enabled": false, "email": "person@example.com", "is_demo": false}`

## `POST /api/auth/signup` (open)

Body: `{"email": "...", "password": "..."}`

| Case | Answer |
| --- | --- |
| Email off, new address | `201 {"signed_in": true}` and the session cookie |
| Email off, address registered | `409 {"detail": "This account could not be created. If you already have one, log in."}` |
| Email on, any valid address | `202 {"detail": "Check your email to finish creating your account."}` |
| Address not valid | `400 {"detail": "Enter a valid email address."}` |
| Password too short | `400 {"detail": "Use at least 12 characters."}` |
| Common password | `400 {"detail": "That password is too common. Choose another."}` |

With email on, signing up again while an account is still waiting replaces its password and sends a new link. A usable account is never changed by signup.

## `POST /api/auth/confirm` (open)

Body: `{"token": "...", "password": "..."}`

| Case | Answer |
| --- | --- |
| Newest valid link and the account's password | `200 {"signed_in": true}` and the session cookie |
| Anything else | `400 {"detail": "This link or password is not valid. Sign up again to get a new link."}` |

Wrong passwords here count toward the login limit.

## `POST /api/auth/login` (open)

Body: `{"email": "...", "password": "..."}`

| Case | Answer |
| --- | --- |
| Correct | `200 {"signed_in": true}` and the session cookie |
| Unknown address, wrong password, or waiting for confirmation | `401 {"detail": "Email or password is incorrect."}` |
| Limit reached | `429 {"detail": "Too many attempts. Try again in 15 minutes."}` with `Retry-After` |

## `POST /api/auth/logout`

`204`. Deletes the session, locks its journals, and clears the cookie. Other sessions stay.

## `POST /api/auth/forgot-password` (open)

Body: `{"email": "..."}`

| Case | Answer |
| --- | --- |
| Email on, any address, including over the limit | `202 {"detail": "If that address has an account, a reset link is on its way."}` |
| Email off, any address | `409 {"detail": "Email is not set up. Reset the password with a command on this computer."}` |

## `POST /api/auth/reset-password` (open)

Body: `{"token": "...", "password": "..."}`

| Case | Answer |
| --- | --- |
| Newest valid link and an acceptable password | `200 {"detail": "Your password was changed. Log in with the new one."}`. Every session for the account ends |
| Password not acceptable | `400` with the same messages as signup. The link still works |
| Link expired, used, changed, or replaced | `400 {"detail": "This link no longer works. Ask for a new one."}` |

## Emails

| Email | Link |
| --- | --- |
| Confirm your address | `http://127.0.0.1:5173/#confirm?token=...` |
| Reset your password | `http://127.0.0.1:5173/#reset?token=...` |
| You already have an account | `http://127.0.0.1:5173/#login` |

Each says that the link opens only on the computer running Dorood. Links and tokens are never logged.

## Changes to existing routes

- `POST /api/email/test`: for the demo account, `400 {"detail": "The demo account does not send email."}`.
- `/api/journals`: a journal token from another user or another login gets the existing `401 {"detail": "Journals are locked"}`.
- `PUT /api/jobs/agent/search-provider`: saves the choice for the signed-in user only.
