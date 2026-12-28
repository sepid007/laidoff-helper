import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

from backend.app.api import checklist, events, files, jobs, jobs_agent, journals, money, people, profile
from backend.app.bind import require_loopback_bind
from backend.app.datadir import require_safe_data_dir
from backend.app.local_request import REJECT_MESSAGE, request_allowed
from backend.app.agent_web import load_search_provider
from backend.app.db import fail_running_agent_runs, init_db
from backend.app.jobs_agent import INTERRUPTED
from backend.app.envfile import load_env_file
from backend.app.reminder_job import process_due_reminders


async def reminder_loop() -> None:
    while True:
        try:
            process_due_reminders()
        except Exception:
            pass
        await asyncio.sleep(60)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    require_loopback_bind()
    load_env_file()
    require_safe_data_dir()
    init_db()
    load_search_provider()
    fail_running_agent_runs(INTERRUPTED)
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
app.include_router(profile.router, prefix="/api")
app.include_router(files.router, prefix="/api")
app.include_router(checklist.router, prefix="/api")
app.include_router(journals.router, prefix="/api")
app.include_router(events.router, prefix="/api")
app.include_router(money.router, prefix="/api")
app.include_router(people.router, prefix="/api")
app.include_router(jobs.router, prefix="/api")
app.include_router(jobs_agent.router, prefix="/api")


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
