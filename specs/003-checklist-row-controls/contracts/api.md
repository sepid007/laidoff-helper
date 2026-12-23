# API Contract: Checklist Row Controls

Base URL during local development: `http://127.0.0.1:8000`

Checklist endpoints still require a saved profile. If none exists they return `403` with `{ "detail": "Save a profile with your name first" }`.

## Task

```json
{
  "id": "c1",
  "title": "Call references",
  "status": "done",
  "origin": "custom",
  "updated_at": "2026-12-23T04:00:00+00:00",
  "notes": [
    {
      "id": 1,
      "body": "Asked for two names",
      "created_at": "2026-12-23T04:00:00+00:00"
    }
  ]
}
```

`notes` is an empty list when the task has no notes. Notes are ordered from oldest to newest.

## `GET /api/checklist`

Returns tasks in the existing order, each including `updated_at` and `notes`.

## `POST /api/checklist/tasks`

Creates a custom task as before. The created task includes `updated_at` and `"notes": []`.

## `PATCH /api/checklist/tasks/{id}`

```json
{ "status": "in_progress" }
```

- `200` with the updated task
- `400` when the current status is `done` and the requested status is `in_progress`, with `{ "detail": "A done task cannot be changed to in progress" }`
- `400` when `status` is invalid
- `404` for an unknown id

A successful status change sets `updated_at`. A refused change leaves the task unchanged.

## `DELETE /api/checklist/tasks/{id}`

- `204` when a custom task that is not done is removed, including its notes
- `400` when the task is done, with `{ "detail": "A done task cannot be removed" }`
- `400` when the task is a default task
- `404` for an unknown id

## `POST /api/checklist/tasks/{id}/notes`

```json
{ "body": "Follow up Friday" }
```

- `201` with the updated task. The new note is the last item in `notes`, and `updated_at` is refreshed.
- `400` when `body` is missing or blank, with `{ "detail": "Note is required" }`
- `404` for an unknown id
- `403` when no profile is saved

Notes may be appended for any task status.
