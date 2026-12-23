# Data Model: Layoff First Week

Single local user. There is at most one profile and one checklist. Uploaded files and custom tasks are many.

## Profile

The user's personal record.

| Field | Type | Rules |
| --- | --- | --- |
| id | integer | Always `1` |
| name | text | Required. Trimmed. Empty or whitespace-only is rejected |
| last_employer | text | Optional |
| last_day_of_work | date text | Optional. ISO date `YYYY-MM-DD` when present |
| contact_information | text | Optional |
| notes | text | Optional |
| updated_at | datetime text | Set on each successful save |

Relationships: none required. The profile identifies whose workspace this is.

## Termination File

A document or image uploaded because it relates to termination paperwork.

| Field | Type | Rules |
| --- | --- | --- |
| id | text | Unique identifier |
| original_name | text | Required. Original client file name |
| stored_name | text | Unique on-disk name so duplicate original names do not overwrite |
| content_type | text | Reported or inferred type |
| size_bytes | integer | Must be greater than 0 and at most 10 MB |
| uploaded_at | datetime text | Set on successful upload |

Validation:

- Accept extensions: `.pdf`, `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.doc`, `.docx`, `.txt`, `.rtf`, `.odt`
- Reject empty, unreadable, oversized, or unsupported files
- Duplicate `original_name` values are allowed because `id` and `stored_name` stay unique

Storage: file bytes live in `data/uploads/{stored_name}`. Metadata lives in SQLite.

## Checklist

The user's first-week task list.

| Field | Type | Rules |
| --- | --- | --- |
| id | integer | Always `1` |
| created_at | datetime text | Set when the checklist is first created |

On first access, the system creates the checklist and its three default tasks.

## Checklist Task

One item on the first-week list.

| Field | Type | Rules |
| --- | --- | --- |
| id | text | Unique identifier |
| title | text | Required. Trimmed. Empty or whitespace-only is rejected |
| status | text | `not_done` or `done` |
| origin | text | `default` or `custom` |
| sort_order | integer | Default tasks first, then custom tasks in creation order |
| created_at | datetime text | Set on insert |
| updated_at | datetime text | Set on status change |

Default titles, inserted once:

1. Create an EDD account
2. Sign the paperwork
3. Start creating a new resume

State transitions:

- `not_done` → `done` when the user selects the task to complete it
- `done` → `not_done` when the user undoes completion
- Selecting an already done task leaves it done

Deletion:

- `custom` tasks may be deleted
- `default` tasks must not be deleted

Duplicate titles are allowed. Each task remains separately completable by `id`.

## Relationships

```text
Profile (0..1)
Checklist (1) 1──* Checklist Task
Termination File (0..*)
```

The three records share one local workspace. They are not linked by foreign keys beyond the single-user assumption.
