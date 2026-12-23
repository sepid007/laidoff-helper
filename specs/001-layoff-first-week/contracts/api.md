# API Contract: Layoff First Week

Base URL during local development: `http://127.0.0.1:8000`

All JSON responses use UTF-8. Errors return:

```json
{ "detail": "human-readable message" }
```

The API binds to localhost only.

File and checklist endpoints require a saved profile. If none exists they return `403` with `{ "detail": "Save a profile with your name first" }`.

## Profile

### `GET /api/profile`

- `200` with the saved profile
- `404` with `{ "detail": "Profile not found" }` when none exists

Profile body:

```json
{
  "name": "Alex Rivera",
  "last_employer": "Example Co",
  "last_day_of_work": "2026-12-18",
  "contact_information": "alex@example.com",
  "notes": "Asked HR about unused PTO",
  "updated_at": "2026-12-22T16:00:00"
}
```

### `PUT /api/profile`

Create or update the single profile.

Request body: same fields except `updated_at`.

- `200` with the saved profile
- `400` when `name` is missing or blank

## Termination files

### `GET /api/files`

- `200` with `{ "files": [ ... ] }`
- Empty list is valid

File summary:

```json
{
  "id": "f3c1...",
  "original_name": "separation-agreement.pdf",
  "content_type": "application/pdf",
  "size_bytes": 20480,
  "uploaded_at": "2026-12-22T16:05:00"
}
```

### `POST /api/files`

`multipart/form-data` with field `file`.

- `201` with the stored file summary
- `400` when the file is empty, unreadable, oversized, or an unsupported type

### `GET /api/files/{id}`

- `200` with the original file bytes and download/inline headers using `original_name`
- `404` when the id is unknown

### `DELETE /api/files/{id}`

- `204` when the file is removed from the list and storage
- `404` when the id is unknown

## Checklist

### `GET /api/checklist`

Creates the checklist and default tasks if needed.

```json
{
  "tasks": [
    {
      "id": "t1",
      "title": "Create an EDD account",
      "status": "not_done",
      "origin": "default"
    }
  ]
}
```

Default titles:

- Create an EDD account
- Sign the paperwork
- Start creating a new resume

### `POST /api/checklist/tasks`

```json
{ "title": "Call former manager for references" }
```

- `201` with the created custom task, `status` `not_done`
- `400` when `title` is missing or blank

### `PATCH /api/checklist/tasks/{id}`

```json
{ "status": "done" }
```

`status` must be `done` or `not_done`.

- `200` with the updated task
- `400` for an invalid status
- `404` for an unknown id

### `DELETE /api/checklist/tasks/{id}`

- `204` when a custom task is removed
- `400` when the task is a default task
- `404` when the id is unknown
