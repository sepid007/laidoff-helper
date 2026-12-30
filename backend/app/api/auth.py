from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from fastapi.responses import JSONResponse, Response

from backend.app import accounts, emailer
from backend.app.api import journals
from backend.app.models import ConfirmIn, ForgotPasswordIn, LoginIn, ResetPasswordIn

router = APIRouter()

CHECK_EMAIL = "Check your email to finish creating your account."
RESET_SENT = "If that address has an account, a reset link is on its way."
EMAIL_OFF = "Email is not set up. Reset the password with a command on this computer."
PASSWORD_CHANGED = "Your password was changed. Log in with the new one."


def _refuse(exc: accounts.AccountError) -> HTTPException:
    headers = {"Retry-After": str(exc.retry_after)} if exc.retry_after else None
    return HTTPException(status_code=exc.status, detail=exc.detail, headers=headers)


def _source(request: Request) -> str:
    return request.client.host if request.client else "unknown"


async def _signed_in(session: str, status: int = 200) -> JSONResponse:
    response = JSONResponse({"signed_in": True}, status_code=status)
    cookie = (await accounts.transport.get_login_response(session)).headers["set-cookie"]
    response.headers["set-cookie"] = cookie
    return response


@router.get("/auth/session")
async def read_session(request: Request) -> dict:
    account = await accounts.read_session(request.cookies.get(accounts.COOKIE_NAME))
    answer: dict = {"signed_in": account is not None, "email_enabled": emailer.email_enabled()}
    if account is not None:
        answer.update(email=account.email, is_demo=account.is_demo)
    return answer


@router.post("/auth/signup")
async def sign_up(payload: LoginIn, background: BackgroundTasks) -> Response:
    try:
        outcome = await accounts.sign_up(payload.email, payload.password)
    except accounts.AccountError as exc:
        raise _refuse(exc) from exc
    if outcome.session:
        return await _signed_in(outcome.session, 201)
    background.add_task(emailer.send_account_emails, outcome.messages)
    return JSONResponse({"detail": CHECK_EMAIL}, status_code=202, background=background)


@router.post("/auth/confirm")
async def confirm(payload: ConfirmIn, request: Request) -> Response:
    try:
        outcome = await accounts.confirm(payload.token, payload.password, _source(request))
    except accounts.AccountError as exc:
        raise _refuse(exc) from exc
    return await _signed_in(outcome.session or "")


@router.post("/auth/login")
async def log_in(payload: LoginIn, request: Request) -> Response:
    old_session = request.cookies.get(accounts.COOKIE_NAME)
    try:
        outcome = await accounts.log_in(payload.email, payload.password, _source(request), old_session)
    except accounts.AccountError as exc:
        raise _refuse(exc) from exc
    if old_session:
        journals.lock_for_session(accounts.fingerprint(old_session))
    return await _signed_in(outcome.session or "")


@router.post("/auth/logout", status_code=204)
async def log_out(request: Request) -> Response:
    session = request.cookies.get(accounts.COOKIE_NAME, "")
    await accounts.log_out(session)
    journals.lock_for_session(accounts.fingerprint(session))
    return await accounts.transport.get_logout_response()


@router.post("/auth/forgot-password")
async def forgot_password(payload: ForgotPasswordIn, background: BackgroundTasks) -> Response:
    if not emailer.email_enabled():
        raise HTTPException(status_code=409, detail=EMAIL_OFF)
    outcome = await accounts.ask_for_reset(payload.email)
    background.add_task(emailer.send_account_emails, outcome.messages)
    return JSONResponse({"detail": RESET_SENT}, status_code=202, background=background)


@router.post("/auth/reset-password")
async def reset_password(payload: ResetPasswordIn) -> dict:
    try:
        await accounts.reset_with_link(payload.token, payload.password)
    except accounts.AccountError as exc:
        raise _refuse(exc) from exc
    return {"detail": PASSWORD_CHANGED}
