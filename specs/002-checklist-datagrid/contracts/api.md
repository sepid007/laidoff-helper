# API Contract: Checklist Datagrid

Base URL during local development: `http://127.0.0.1:8000`

Profile and file endpoints are unchanged. Checklist endpoints still require a saved profile. If none exists they return `403` with `{ "detail": "Save a profile with your name first" }`.

API responses keep `Cache-Control: no-store`.

## Task

```json
{
  "id": "default-1",
  "title": "Create an EDD account",
  "status": "not_started",
  "origin": "default"
}
```

`status` is one of `not_started`, `in_progress`, `done`.

## `GET /api/checklist`

Creates the checklist and default tasks if needed. Returns tasks in ascending `sort_order`, so the most recently added task is first.

```json
{
  "tasks": [
    {
      "id": "c2",
      "title": "Call references",
      "status": "not_started",
      "origin": "custom"
    },
    {
      "id": "default-1",
      "title": "Create an EDD account",
      "status": "not_started",
      "origin": "default"
    }
  ]
}
```

- `200` with the ordered task list
- `403` when no profile is saved

## `POST /api/checklist/tasks`

```json
{ "title": "Call references" }
```

- `201` with the created custom task. `status` is `not_started`. The task is stored ahead of existing tasks.
- `400` when `title` is missing or blank, with `{ "detail": "Task name is required" }`
- `403` when no profile is saved

## `PATCH /api/checklist/tasks/{id}`

```json
{ "status": "in_progress" }
```

- `200` with the updated task
- `400` when `status` is not `not_started`, `in_progress`, or `done`, including the legacy value `not_done`
- `404` for an unknown id
- `403` when no profile is saved

This endpoint does not change `title`.

## `DELETE /api/checklist/tasks/{id}`

- `204` when a custom task is removed
- `400` when the task is a default task
- `404` for an unknown id
- `403` when no profile is saved

## No rename

There is no endpoint for changing an existing task title.
