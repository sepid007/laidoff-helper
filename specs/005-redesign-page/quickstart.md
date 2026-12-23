# Quickstart: Redesign Page

Validate the redesigned page locally on macOS 12.5 without Docker.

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

Open `http://127.0.0.1:5173`.

## Validation scenarios

Use the [UI contract](./contracts/ui.md), [API contract](./contracts/api.md), and [data model](./data-model.md).

1. Redesigned layout
   - View the page at 1440px.
   - Expected: profile is on the left, and files and checklist are on the right.
   - View the page at 375px.
   - Expected: the sections stack, and every control remains reachable.

2. Existing behavior
   - Save the profile, use a termination file, add a checklist task with Enter, and save a note with Enter.
   - Expected: each action still works as before.

3. Loading, empty, and error states
   - Open the page and confirm a loading state appears while saved information is retrieved.
   - View files with no uploads and a checklist task with no notes.
   - Expected: each empty section shows its empty state.
   - Cause a load or save to fail.
   - Expected: an error state is shown and earlier saved information remains.

## Success check

The feature is ready when automated tests pass and the validation scenarios succeed on macOS 12.5 without Docker.
