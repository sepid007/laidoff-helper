# Data Model: Checklist Row Controls

This feature extends checklist tasks. Profile and termination-file records stay unchanged.

## Checklist Task

Existing `checklist_tasks` row. Fields not listed here keep the rules in [002-checklist-datagrid data model](../002-checklist-datagrid/data-model.md).

| Field | Type | Rules |
| --- | --- | --- |
| id | text | Unique |
| title | text | Required. Not editable after creation |
| status | text | One of `not_started`, `in_progress`, `done` |
| origin | text | `default` or `custom`. Only `custom` tasks can be removed |
| updated_at | datetime text | UTC timestamp of the latest saved change. Set on create, status change, and note append. Displayed as the local calendar date |

## Task Note

One note appended to a checklist task. Stored in `checklist_task_notes`.

| Field | Type | Rules |
| --- | --- | --- |
| id | integer | Unique. Increasing insertion order |
| task_id | text | Required. References `checklist_tasks.id`. Deleted with that task |
| body | text | Required. Trimmed. Empty or whitespace-only is rejected |
| created_at | datetime text | UTC timestamp when the note was appended |

Relationships: one checklist task has zero or more task notes. Notes are returned in ascending `id` order.

## Migration

On database initialization, create `checklist_task_notes` if it does not exist. Existing tasks keep their current `updated_at` and have no notes.

## State transitions

| From | To | Result |
| --- | --- | --- |
| not_started | in_progress | Allowed |
| not_started | done | Allowed |
| in_progress | not_started | Allowed |
| in_progress | done | Allowed |
| done | not_started | Allowed |
| done | in_progress | Refused. Status stays `done` |
| any | same status | Allowed and unchanged |

## Removal rules

- A `default` task cannot be removed.
- A `custom` task whose status is `done` cannot be removed.
- A `custom` task whose status is `not_started` or `in_progress` can be removed. Its notes are removed with it.

## Validation rules

- A note body is trimmed before storage.
- Blank or whitespace-only notes are rejected with `Note is required`.
- Appending a note never changes earlier notes.
- Refusing a done-task change does not update `updated_at`.
