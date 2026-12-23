# Quickstart: Checklist Row Controls

Validate checklist row controls locally on macOS 12.5 without Docker.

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

Expected: both commands exit 0.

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

1. Red Remove button
   - Add a custom task with Enter.
   - Expected: that row has a red Remove button.
   - Expected: default rows have no Remove button.

2. Done-task restrictions
   - Set the custom task to Done.
   - Choose In progress.
   - Expected: the status stays Done, and a visible message appears above the datatable.
   - Choose Remove.
   - Expected: the row remains, and a visible message appears above the datatable.
   - Choose Not started.
   - Expected: the status becomes Not started.

3. Last changed and notes
   - Confirm each task row shows a Last changed date.
   - Add a note, then add a second note.
   - Expected: both notes remain, oldest first.
   - Reload.
   - Expected: the notes and last-changed dates remain.

4. Remove after leaving done
   - With the custom task no longer done, choose Remove.
   - Expected: that row disappears.

## Success check

The feature is ready when automated tests pass and the four validation scenarios succeed on macOS 12.5 without Docker.
