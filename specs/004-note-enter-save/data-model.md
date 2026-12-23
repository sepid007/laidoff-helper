# Data Model: Note Enter Save

This feature does not change stored data. Checklist tasks and notes keep the model in [003-checklist-row-controls data model](../003-checklist-row-controls/data-model.md).

## Checklist Task

Existing `checklist_tasks` row. No new fields.

## Task Note

Existing `checklist_task_notes` row.

| Field | Type | Rules |
| --- | --- | --- |
| id | integer | Unique. Increasing insertion order |
| task_id | text | Required. References `checklist_tasks.id`. Deleted with that task |
| body | text | Required. Trimmed. Empty or whitespace-only is rejected |
| created_at | datetime text | UTC timestamp when the note was appended |

Relationships: one checklist task has zero or more task notes. Notes are returned in ascending `id` order.

## Validation rules

- Pressing Enter in a row's note entry saves that row's note.
- A note body is trimmed before storage.
- Blank or whitespace-only notes are rejected with `Note is required`.
- Appending a note never changes earlier notes.
- A successful append refreshes that task's `updated_at`.
- The note entry colors are presentation only and are not stored.
