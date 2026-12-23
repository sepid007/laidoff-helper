# API Contract: Daily Journal Entries

Base URL during local development: `http://127.0.0.1:8000`

Existing profile, file, checklist, and journal lock endpoints stay unchanged. Journal endpoints still require a saved profile and, for reading or changing entries, the unlock token.

## `GET /api/journals`

Returns saved journals, newest date first. Existing entries keep their stored dates.

- `200` with the journals
- `401` when journals are locked

## `PUT /api/journals/{entry_date}`

Saves the entry for that date.

```json
{
  "body": "Today I called references.",
  "local_today": "2026-12-23"
}
```

- `200` with the saved journal
- `200` or `204` when a blank body deletes that day's entry
- `400` when the date is invalid, later than `local_today`, or the entry is longer than 1,000 words
- `401` when journals are locked

The body is stored as written when it contains text. A blank or whitespace-only body deletes that day's entry.

## `DELETE /api/journals/{entry_date}`

Deletes one existing entry.

- `204` when the entry is deleted
- `401` when journals are locked
