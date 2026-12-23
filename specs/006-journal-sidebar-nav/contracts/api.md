# API Contract: Journal Sidebar Navigation

Base URL during local development: `http://127.0.0.1:8000`

Existing profile, file, and checklist endpoints stay unchanged. Journal endpoints require a saved profile.

## `GET /api/journals/status`

Returns whether a journal password has been set. Does not return journal text.

## `POST /api/journals/setup`

```json
{ "password": "chosen-by-the-user" }
```

- `201` when the first journal password is set.
- `409` when a journal password already exists.
- `400` when the password is blank.

## `POST /api/journals/unlock`

```json
{ "password": "chosen-by-the-user" }
```

- `200` with an unlock token when the password is correct.
- `401` when the password is incorrect.

## `GET /api/journals`

Requires the unlock token. Returns saved journals.

- `200` with the journals
- `401` when journals are locked

## `PUT /api/journals/{entry_date}`

Requires the unlock token.

```json
{ "body": "Today I called references." }
```

- `200` with the saved journal
- `400` when the body is blank or longer than 1,000 words
- `401` when journals are locked

## `POST /api/journals/reset`

Erases saved journals and the journal password so a new password can be set.

- `204` after the journals are erased
