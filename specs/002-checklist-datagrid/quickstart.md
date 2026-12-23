# Quickstart: Checklist Datagrid

Validate the checklist datagrid locally on macOS 12.5 without Docker.

## Prerequisites

- macOS 12.5
- Python 3.12 available as `python3.12`
- Node.js 22.x, version 22.12 or newer, and npm
- The existing LaidOff Helper setup from [001-layoff-first-week quickstart](../001-layoff-first-week/quickstart.md)
- No Docker

## Run automated tests

Backend, from the repository root:

```bash
source .venv/bin/activate && pytest backend/tests
```

Frontend:

```bash
cd frontend && npx vitest run
```

Expected: both commands exit 0. Checklist tests cover the three statuses, migration from `not_done`, newest-first order, Enter-to-add, and the status select.

## Run the app

Terminal 1:

```bash
source .venv/bin/activate && uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Terminal 2:

```bash
cd frontend && npm run dev -- --host 127.0.0.1 --port 5173
```

Open `http://127.0.0.1:5173` and save a profile with a name if one is not already saved.

## Validation scenarios

Use the [UI contract](./contracts/ui.md), [API contract](./contracts/api.md), and [data model](./data-model.md).

1. Datagrid and statuses
   - Open the first-week checklist.
   - Expected: a table with Task, Status, and Actions columns.
   - Expected: the entry row is the first body row.
   - Expected: each task row shows Not started, In progress, or Done.
   - If the local database still has tasks saved before this feature, previously not-done tasks show Not started and previously done tasks show Done.

2. Add with Enter
   - Type a task name in the entry-row textbox and press Enter.
   - Expected: the new task is the first task row, directly below the entry row, with status Not started.
   - Expected: the textbox is empty and ready for another entry.
   - Press Enter on an empty textbox.
   - Expected: no row is added and the page says a task name is required.

3. Change status
   - Open a task's status select and choose In progress, then Done, then Not started.
   - Expected: each choice is shown on that row.
   - Reload the page.
   - Expected: the last saved status and the task order remain.

4. Existing-row limits
   - Confirm a task title cannot be edited.
   - Remove a custom task.
   - Expected: that custom task disappears and the default tasks remain.

## Success check

The feature is ready when automated tests pass and the four validation scenarios succeed on macOS 12.5 without Docker.
