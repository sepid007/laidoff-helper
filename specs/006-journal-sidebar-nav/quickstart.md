# Quickstart: Journal Sidebar Navigation

Validate navigation, the profile sidebar, and journals locally on macOS 12.5 without Docker.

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

1. Navigation and sidebar
   - Use the navigation bar to reach Profile, Termination files, First-week checklist, and Journals.
   - Hide the profile sidebar, then show it again.
   - Expected: each section is reachable, and the sidebar can be hidden and shown.

2. Compact files and checklist
   - Confirm termination files take less space.
   - Confirm the first-week checklist is still on the page and can still be changed.

3. Private journals
   - Set a journal password and save a journal for today.
   - Lock journals and confirm the journal text is hidden.
   - Enter a wrong password and confirm the journal text stays hidden.
   - Enter the correct password and confirm the journal is shown.
   - Try to save more than 1,000 words for one day.
   - Expected: the extra words are not saved.

## Success check

The feature is ready when automated tests pass and the validation scenarios succeed on macOS 12.5 without Docker.
