"""Every address needs a session unless it is listed here."""

from __future__ import annotations

from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from backend.app import accounts
from backend.app.current_user import as_nobody, as_user

LOG_IN = "Log in to continue."

OPEN_ROUTES = frozenset(
    {
        ("GET", "/"),
        ("GET", "/api/auth/session"),
        ("POST", "/api/auth/signup"),
        ("POST", "/api/auth/confirm"),
        ("POST", "/api/auth/login"),
        ("POST", "/api/auth/forgot-password"),
        ("POST", "/api/auth/reset-password"),
    }
)


class AuthGuard:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "lifespan":
            await self.app(scope, receive, send)
            return
        if scope["type"] != "http":
            await send({"type": "websocket.close", "code": 1008})
            return
        if (scope["method"], scope["path"]) in OPEN_ROUTES:
            with as_nobody():
                await self.app(scope, receive, send)
            return
        token = Request(scope).cookies.get(accounts.COOKIE_NAME)
        account = await accounts.read_session(token)
        if account is None:
            await JSONResponse({"detail": LOG_IN}, status_code=401)(scope, receive, send)
            return
        with as_user(account.id, accounts.fingerprint(token or ""), account.is_demo):
            await self.app(scope, receive, send)
