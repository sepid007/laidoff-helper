# Research: Checklist Row Controls

## Red Remove button

- Decision: Keep the existing Remove button on custom rows and give it a red background with white text.
- Rationale: Custom rows already have Remove. A dedicated style makes the requested red control without a new component library.
- Alternatives considered:
  - Adding Remove to default tasks. Rejected because the spec limits Remove to newly added custom rows.
  - A new button component. Rejected as unnecessary.

## Blocking done-task changes

- Decision: Leave the In progress option and the Remove button available so the user can attempt the action. Refuse the attempt in the frontend and again in the backend.
- Rationale: The spec requires a visible message when the user tries the blocked action. Disabling the control would hide that attempt. Backend enforcement keeps the stored data consistent.
- Alternatives considered:
  - Disabling the In progress option and the Remove button. Rejected because a disabled control cannot produce the required message.
  - Frontend-only checks. Rejected because a direct request could still change or delete a done task.

## Restriction message placement and color

- Decision: Render checklist feedback immediately under the checklist heading and above the datatable. Use a dark red text color on a pale amber background with a visible border.
- Rationale: Current feedback is below the table. Moving it above the table matches "on top". Dark red on pale amber remains readable on the light page.
- Alternatives considered:
  - A page-wide banner above the profile. Rejected because the message belongs to the checklist.
  - The existing below-table error style. Rejected because it is not at the top.

## Last-changed date

- Decision: Expose the existing `checklist_tasks.updated_at` value and display its local calendar date.
- Rationale: That timestamp is already written when a task is created or its status changes. Appending a note will update it as well.
- Alternatives considered:
  - A new date-only column. Rejected because it duplicates `updated_at`.
  - Showing the full timestamp. Rejected because the spec asks for the date.

## Append-only notes

- Decision: Store notes in a new `checklist_task_notes` table, one row per note, ordered by insertion. Add `POST /api/checklist/tasks/{id}/notes`.
- Rationale: Separate rows append cleanly and cannot overwrite an earlier note. SQLite from the standard library is enough.
- Alternatives considered:
  - One text column on `checklist_tasks` with concatenated notes. Rejected because later edits or separators are easier to get wrong.
  - Replacing the whole notes list on each save. Rejected because the spec requires appending.

## Note entry

- Decision: Put a text input in each task's Notes cell. Enter appends the note. A small Add note button does the same.
- Rationale: The existing checklist already uses Enter to add a task. A button also makes the action visible.
- Alternatives considered:
  - A separate notes dialog. Rejected as more interaction than this feature needs.

## Dependencies

- Decision: Add no dependencies.
- Rationale: FastAPI, SQLite, React, TypeScript, Vite, pytest, and Vitest already cover this feature.
- Alternatives considered: A date-formatting or notes library. Rejected under the constitution's simplicity rule.
