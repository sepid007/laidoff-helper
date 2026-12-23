# Data Model: Redesign Page

This feature does not change stored data. Profile, termination files, checklist tasks, and notes keep their existing stored fields.

## Profile

Existing saved profile. No new fields.

## Termination File

Existing uploaded termination file. No new fields.

## Checklist Task

Existing checklist task, including status, last-changed date, and notes. No new fields.

## Page State

Presentation state for the page or one section.

| Field | Type | Rules |
| --- | --- | --- |
| kind | text | One of `loading`, `empty`, `ready`, or `error` |
| message | text | Shown to the user for loading, empty, and error states |

| From | To | Result |
| --- | --- | --- |
| loading | ready | Saved information is shown |
| loading | empty | The section has no saved items |
| loading | error | Saved information could not be loaded |
| empty | ready | The user saves the missing item |
| error | loading | The user retries a failed load |
| error | ready | A retried load succeeds |

A failed save leaves previously saved profile, file, and checklist information unchanged.
