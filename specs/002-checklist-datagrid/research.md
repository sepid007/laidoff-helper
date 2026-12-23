# Research: Checklist Datagrid

## Datagrid presentation

- Decision: Render the checklist as a native HTML `<table>` inside the existing `Checklist` component.
- Rationale: The spec asks for a simple table-like grid with a task column and a status column. A native table needs no new library, works in Safari 15.6 on macOS 12.5, and is easy to test in jsdom.
- Alternatives considered:
  - A third-party datagrid library. Rejected because it adds a dependency and features such as sorting and paging that the spec excludes.
  - A CSS-grid of divs. Rejected because a table already expresses rows and columns and exposes that structure to assistive technology.

## Builtin entry row

- Decision: Put a dedicated entry row as the first body row of the table, above all task rows. That row contains one text input. Pressing Enter in the input adds the task.
- Rationale: Clarification placed the builtin textbox in a dedicated entry row at the top. Handling Enter on the input itself keeps adding inside the grid and removes the separate add-task form.
- Alternatives considered:
  - Keeping the existing add-task form above the grid. Rejected because FR-016 replaces that form.
  - Making every task cell editable. Rejected because existing task names cannot be renamed.

## Status control

- Decision: Put a native `<select>` in each task row's status cell, with the options Not started, In progress, and Done.
- Rationale: Clarification requires that opening the status offers those three choices and the user picks one. A native select does that, is keyboard accessible, and needs no library.
- Alternatives considered:
  - Cycling the status on click. Rejected by the clarification.
  - A custom dropdown. Rejected because it is more code and more accessibility work than a native select.

## Stored status values

- Decision: Store and exchange `not_started`, `in_progress`, and `done`. On startup, rewrite any existing `not_done` value to `not_started`.
- Rationale: The three spec statuses map one-to-one to stored values. A one-time idempotent update preserves existing tasks and keeps later reads simple.
- Alternatives considered:
  - Leaving `not_done` in storage and translating it at the API boundary. Rejected because two names for the same state would remain in tests and code.
  - Recreating the checklist table. Rejected because it risks losing existing tasks.

## New-task order

- Decision: Insert a new task with a `sort_order` one less than the current minimum. Continue listing tasks by ascending `sort_order`.
- Rationale: The new task becomes the first task, directly below the entry row, and existing tasks keep their relative order.
- Alternatives considered:
  - Appending with `MAX(sort_order) + 1`. Rejected by the clarification that a new task is the first task.
  - Shifting every existing `sort_order`. Rejected because it writes every row for one insert.

## Duplicate Enter and failed saves

- Decision: Ignore another Enter while an add is in flight. Update the displayed grid only after a successful response. On failure, keep the previous rows and keep the typed entry.
- Rationale: This matches the spec's duplicate-Enter and failed-save rules without optimistic updates.
- Alternatives considered:
  - Optimistic row insertion. Rejected because a failed save would then need a rollback.

## Dependencies

- Decision: Add no dependencies.
- Rationale: The existing FastAPI, SQLite, React, TypeScript, Vite, pytest, and Vitest stack covers this feature.
- Alternatives considered: A datagrid package. Rejected under the constitution's simplicity and no-unapproved-framework rules.
