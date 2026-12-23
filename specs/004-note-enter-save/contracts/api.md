# API Contract: Note Enter Save

Base URL during local development: `http://127.0.0.1:8000`

The checklist API is unchanged from [003-checklist-row-controls API contract](../../003-checklist-row-controls/contracts/api.md).

## `POST /api/checklist/tasks/{id}/notes`

```json
{ "body": "Follow up Friday" }
```

- `201` with the updated task. The new note is the last item in `notes`, and `updated_at` is refreshed.
- `400` when `body` is missing or blank, with `{ "detail": "Note is required" }`
- `404` for an unknown id
- `403` when no profile is saved

The frontend calls this endpoint when the user presses Enter in that task's note entry. No new endpoint is added.
