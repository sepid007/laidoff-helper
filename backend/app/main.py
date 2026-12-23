from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

from backend.app.api import checklist, files, journals, profile
from backend.app.db import init_db


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title="LaidOff Helper", lifespan=lifespan)
app.include_router(profile.router, prefix="/api")
app.include_router(files.router, prefix="/api")
app.include_router(checklist.router, prefix="/api")
app.include_router(journals.router, prefix="/api")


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

    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000)
