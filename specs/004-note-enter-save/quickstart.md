# Quickstart: Note Enter Save

Validate Enter-to-save notes locally on macOS 12.5 without Docker.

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

1. Note entry without a button
   - Look at the Notes cell on each task row.
   - Expected: each row has a note entry with a white background and a green border, and no Add note button.
   - Expected: the Actions column has no Undo button.

2. Save a note with Enter
   - Type a note in a row's note entry and press Enter.
   - Expected: the note is appended to that row and the entry is cleared.
   - Type a second note and press Enter.
   - Expected: both notes remain, oldest first.

3. Blank note
   - Press Enter in an empty note entry.
   - Expected: no note is added and `Note is required` is shown.

4. Persistence
   - Reload the page.
   - Expected: the saved notes remain on the same row.

## Success check

The feature is ready when automated tests pass and the four validation scenarios succeed on macOS 12.5 without Docker.
