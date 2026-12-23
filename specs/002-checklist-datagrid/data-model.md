# Data Model: Checklist Datagrid

This feature changes only checklist tasks. Profile and termination-file records stay as defined in [001-layoff-first-week data model](../001-layoff-first-week/data-model.md).

## Checklist Task

One row in the first-week checklist datagrid. Stored in the existing `checklist_tasks` table.

| Field | Type | Rules |
| --- | --- | --- |
| id | text | Unique. Default tasks keep `default-1`, `default-2`, and `default-3` |
| title | text | Required. Trimmed. Empty or whitespace-only is rejected. Duplicate titles are allowed. Not editable after creation |
| status | text | One of `not_started`, `in_progress`, `done` |
| origin | text | `default` or `custom` |
| sort_order | integer | Ascending display order. A new task receives `MIN(sort_order) - 1` |
| created_at | datetime text | Set when the task is created |
| updated_at | datetime text | Set when the task is created or its status changes |

Relationships: each task belongs to the single local checklist. The checklist is available only after a profile with a name is saved.

## Status migration

On database initialization:

- Every stored `not_done` becomes `not_started`.
- Stored `done` stays `done`.
- Stored `in_progress` and `not_started` stay unchanged.
- No task row is deleted or recreated.

Newly created default tasks and newly added custom tasks start as `not_started`.

## State transitions

Any of the three statuses may be set directly from any other:

| From | Allowed next statuses |
| --- | --- |
| not_started | not_started, in_progress, done |
| in_progress | not_started, in_progress, done |
| done | not_started, in_progress, done |

Setting the status already stored is accepted and leaves that status in place.

## Validation rules

- A new title is trimmed before storage.
- Blank or whitespace-only titles are rejected with `Task name is required`.
- A status outside `not_started`, `in_progress`, and `done` is rejected.
- The legacy value `not_done` is not accepted after migration.
- Default tasks cannot be deleted.
- Custom tasks can be deleted.
- There is no operation that changes an existing task's title.

## Display labels

| Stored value | Shown label |
| --- | --- |
| not_started | Not started |
| in_progress | In progress |
| done | Done |
