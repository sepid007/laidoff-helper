import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse

from backend.app import accounts, app_lock, existing_data
from backend.app.api import auth, checklist, events, files, jobs, jobs_agent, journals, money, people, profile
from backend.app.auth_guard import AuthGuard
from backend.app.bind import require_loopback_bind
from backend.app.datadir import require_safe_data_dir
from backend.app.local_request import REJECT_MESSAGE, request_allowed
from backend.app.current_user import as_user
from backend.app.db import fail_running_agent_runs, init_db
from backend.app.jobs_agent import INTERRUPTED
from backend.app.envfile import load_env_file
from backend.app.reminder_job import process_due_reminders

log = logging.getLogger(__name__)


def _prepare_user(account: accounts.Account) -> None:
    with as_user(account.id, is_demo=account.is_demo):
        init_db()
        fail_running_agent_runs(INTERRUPTED)


def _send_reminders(account: accounts.Account) -> None:
    with as_user(account.id, is_demo=account.is_demo):
        process_due_reminders()


async def for_each_user(work) -> None:
    """Run work for one user at a time. A failure for one user does not stop the others."""
    for account in await accounts.list_accounts():
        try:
            await asyncio.to_thread(work, account)
        except Exception as exc:
            log.error("%s failed for user %s (%s)", work.__name__, account.id, type(exc).__name__)


async def reminder_loop() -> None:
    while True:
        try:
            await for_each_user(_send_reminders)
        except Exception as exc:
            log.error("Reminders could not run (%s)", type(exc).__name__)
        await asyncio.sleep(60)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    require_loopback_bind()
    load_env_file()
    require_safe_data_dir()
    with app_lock.held_by_app():
        await accounts.prepare()
        await for_each_user(_prepare_user)
        if await existing_data.is_waiting():
            print(existing_data.WAITING, flush=True)
        task = asyncio.create_task(reminder_loop())
        try:
            yield
        finally:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass


app = FastAPI(title="LaidOff Helper", lifespan=lifespan)
app.include_router(auth.router, prefix="/api")
app.include_router(profile.router, prefix="/api")
app.include_router(files.router, prefix="/api")
app.include_router(checklist.router, prefix="/api")
app.include_router(journals.router, prefix="/api")
app.include_router(events.router, prefix="/api")
app.include_router(money.router, prefix="/api")
app.include_router(people.router, prefix="/api")
app.include_router(jobs.router, prefix="/api")
app.include_router(jobs_agent.router, prefix="/api")

# The last one added runs first: no-store, then the address check, then the session check
app.add_middleware(AuthGuard)


@app.exception_handler(RequestValidationError)
async def hide_account_input(request: Request, exc: RequestValidationError):
    """The usual answer repeats what was sent, which could include a password."""
    if request.url.path.startswith("/api/auth/"):
        return JSONResponse({"detail": "Check the form and try again."}, status_code=422)
    return await request_validation_exception_handler(request, exc)


@app.middleware("http")
async def reject_foreign_hosts(request: Request, call_next):
    if not request_allowed(request.headers.get("host"), request.headers.get("origin")):
        return JSONResponse({"detail": REJECT_MESSAGE}, status_code=403)
    return await call_next(request)


@app.middleware("http")
async def disable_api_caching(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/api"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/", response_class=HTMLResponse)
def root() -> str:
    return """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>LaidOff Helper</title>
  </head>
  <body>
    <p>LaidOff Helper API is running.</p>
    <p>Open the app at <a href="http://127.0.0.1:5173">http://127.0.0.1:5173</a>.</p>
  </body>
</html>
"""


if __name__ == "__main__":
    import uvicorn

    host = require_loopback_bind(["--host", "127.0.0.1"])
    uvicorn.run("backend.app.main:app", host=host, port=8000)
