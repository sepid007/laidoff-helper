# Quickstart: Layoff First Week

Validate the feature locally on macOS 12.5 without Docker.

## Prerequisites

- macOS 12.5
- Python 3.12 available as `python3.12`
- Node.js 22.x, version 22.12 or newer, and npm
- No Docker

Do not use Node.js 24 or newer on macOS 12.5. Official builds of those versions require macOS 13.5 or later.

## Setup

From the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

```bash
cd frontend
npm install
cd ..
```

Confirm ignored local data paths exist in `.gitignore`: `.venv/`, `frontend/node_modules/`, and `data/`.

## Run automated tests

Backend:

```bash
source .venv/bin/activate
pytest backend/tests
```

Frontend:

```bash
cd frontend
npx vitest run
```

Expected: both commands exit 0.

## Run the app

Terminal 1:

```bash
source .venv/bin/activate
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Terminal 2:

```bash
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

Open `http://127.0.0.1:5173`.

## Validation scenarios

Use the [UI contract](./contracts/ui.md), [API contract](./contracts/api.md), and [data model](./data-model.md).

1. Profile save and reload
   - Save a profile with a name and optional layoff details.
   - Reload the page.
   - Expected: the same profile values are shown.
   - Saving with a blank name shows an error and does not create a profile.

2. Termination file upload and retrieve
   - Confirm files stay hidden until a profile with a name is saved.
   - Upload a PDF or other allowed file.
   - Expected: the original file name appears in the list.
   - Open the listed file and confirm it is the same file.
   - Reload the page and confirm the file is still listed.
   - Upload an empty file or `.exe` and confirm a clear rejection message.
   - Delete the uploaded file and confirm it disappears and can no longer be opened.

3. First-week checklist
   - Confirm the checklist stays hidden until a profile with a name is saved.
   - After saving a profile, open the checklist.
   - Expected: the three default tasks are present and not done.
   - Add a custom task, select a task to mark it done, then reload.
   - Expected: the custom task and done status remain.
   - Undo the done task, remove the custom task, and confirm default tasks remain.

4. Persistence and privacy
   - Stop both servers, start them again, and reload the page.
   - Expected: profile, files, and checklist are unchanged.
   - Confirm `data/` is not tracked by git.

## Success check

The feature is ready when automated tests pass and the four validation scenarios succeed on macOS 12.5 without Docker.
