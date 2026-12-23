# Research: Layoff First Week

## Python runtime

- Decision: Use CPython 3.12 via `python3.12`, not the machine default `python3`.
- Rationale: The constitution requires Python 3.12. This Mac currently exposes Python 3.15 as `python3`, which is outside the approved language version. `python3.12` is already installed.
- Alternatives considered: Using whatever `python3` resolves to. Rejected because it would violate Principle I.

## Backend framework and server

- Decision: FastAPI served by plain `uvicorn`, bound to `127.0.0.1`.
- Rationale: FastAPI is the approved backend framework. FastAPI itself is not an HTTP server, so an ASGI server is required. Plain `uvicorn` is the smallest supported option and runs locally on macOS without Docker. Binding to localhost keeps the single-user helper private.
- Alternatives considered: `uvicorn[standard]` adds uvloop, httptools, watchfiles, websockets, and dotenv. Those extras are unnecessary for this local app. `fastapi[standard]` also pulls the FastAPI CLI and unrelated extras. Hypercorn would be a second server choice with no benefit here.

## Request validation and uploads

- Decision: Use FastAPI's built-in Pydantic models plus `python-multipart` for file uploads.
- Rationale: Pydantic ships with FastAPI, so profile and checklist validation need no extra library. Browser file uploads use `multipart/form-data`, and FastAPI requires `python-multipart` to parse those requests.
- Alternatives considered: Reading raw request bodies by hand. Rejected because it duplicates work FastAPI already does and is more error-prone.

## Persistence

- Decision: Store profile, file metadata, and checklist rows in SQLite through the Python standard library `sqlite3`. Store uploaded file bytes on disk under `data/uploads/`.
- Rationale: SQLite is the approved local database and needs no separate server. `sqlite3` avoids an ORM. Termination papers can be large, so keeping bytes on disk and metadata in SQLite stays simple and lets the user retrieve the original file.
- Alternatives considered: SQLAlchemy or another ORM. Rejected as an extra framework-like dependency for three small tables. Storing blobs only in SQLite would also work, but disk files make retrieval and size limits simpler.

## Frontend

- Decision: One React + TypeScript page built with Vite. Use `fetch` for API calls and plain CSS for layout. Proxy `/api` from Vite to FastAPI during local development.
- Rationale: React, TypeScript, and Vite are the approved frontend stack. A single page covers profile, files, and the first-week checklist without a router. Browser `fetch` avoids an HTTP client library. A Vite proxy avoids a CORS package.
- Alternatives considered: React Router, Axios, and a CSS framework. Rejected because they add frameworks or libraries the current screens do not need.

## Node.js version for macOS 12.5

- Decision: Require Node.js 22.x, at least 22.12. Do not use Node.js 24 or later on this machine.
- Rationale: The constitution requires local execution on macOS 12.5. Official Node.js 24+ binaries require macOS 13.5 or newer. Node.js 22 is the current LTS line that still publishes official macOS 12 binaries. This machine already runs Node.js 22.14.0. Vite and Vitest versions used here must declare support for Node 22.12+.
- Alternatives considered: Node 24/26. Rejected because they break the macOS 12.5 constraint. Unofficial community Node builds for Monterey add supply and support risk.

## Testing

- Decision: Backend tests use pytest with FastAPI `TestClient`, which requires `httpx`. Frontend tests use Vitest with `jsdom`.
- Rationale: pytest and Vitest are the approved test runners. `httpx` is required by FastAPI's test client. `jsdom` gives Vitest a browser-like document so checklist clicks and form saves can be tested without a real browser runner.
- Alternatives considered: pytest-asyncio, Playwright, Cypress, and Testing Library. Rejected for this first version: the API tests can stay synchronous, and a full browser or extra assertion library is more than the current UI needs.

## Library list and why each one is present

| Library | Role | Why it is needed |
| --- | --- | --- |
| FastAPI | Backend framework | Approved stack; HTTP API for profile, files, and checklist |
| uvicorn | ASGI server | FastAPI cannot listen for HTTP without a server |
| python-multipart | Upload parser | FastAPI file uploads fail without it |
| pytest | Backend tests | Approved backend test runner |
| httpx | FastAPI TestClient transport | FastAPI tests cannot run without it |
| React / react-dom | Frontend UI | Approved stack |
| TypeScript | Frontend types | Approved stack |
| Vite | Frontend dev server and build | Approved stack |
| `@vitejs/plugin-react` | Vite React transform | Vite's React template requires this plugin |
| Vitest | Frontend tests | Approved frontend test runner |
| jsdom | Vitest DOM environment | Needed to test form and click behavior in Vitest |

No other frameworks are included. Standard-library modules used on the backend include `sqlite3`, `pathlib`, `uuid`, and `datetime`.

## Privacy and local data

- Decision: Keep `data/laidoff.db` and `data/uploads/` on the local machine and out of git. Serve the API only on localhost.
- Rationale: The spec requires one user's records to stay private. Termination papers are sensitive. The constitution forbids secrets in git; local user data likewise must not be committed.
- Alternatives considered: Cloud storage or a hosted database. Rejected because the helper must run locally on macOS 12.5 without Docker.

## File acceptance rules

- Decision: Accept `.pdf`, `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.doc`, `.docx`, `.txt`, `.rtf`, and `.odt`. Reject empty files, unreadable files, other extensions, and files larger than 10 MB.
- Rationale: The spec requires common PDF, image, and word-processing termination papers, plus a clear rejection message. A 10 MB cap is enough for typical signed paperwork and keeps local storage simple.
- Alternatives considered: Accepting any file type. Rejected because the spec requires unsupported types to be rejected. Content-sniffing libraries were rejected as extra dependencies; extension plus a non-empty readable body is enough for this local helper.

## First-week checklist defaults

- Decision: On first checklist read, insert three not-done default tasks: create an EDD account, sign the paperwork, and start creating a new resume. Default tasks cannot be deleted. Custom tasks can be added and removed. Selecting a task toggles done and not done.
- Rationale: Matches the spec defaults and the requested click-to-done behavior, while allowing correction of mistakes.
- Alternatives considered: Letting users delete default tasks. Rejected because the spec requires default tasks to remain available.
