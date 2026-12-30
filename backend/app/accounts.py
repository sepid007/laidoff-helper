"""Accounts, sessions, and login limits, kept in accounts.db.

Passwords, session values, and emailed links are created and checked only by the
fastapi-users library. This module connects it to the app and adds Dorood's rules.
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import os
import secrets
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

from fastapi.security import OAuth2PasswordRequestForm
from fastapi_users import BaseUserManager, UUIDIDMixin, exceptions, schemas
from fastapi_users.authentication import CookieTransport
from fastapi_users.authentication.strategy.db import DatabaseStrategy
from fastapi_users.db import SQLAlchemyBaseUserTableUUID, SQLAlchemyUserDatabase
from fastapi_users_db_sqlalchemy.access_token import (
    SQLAlchemyAccessTokenDatabase,
    SQLAlchemyBaseAccessTokenTableUUID,
)
from fastapi_users_db_sqlalchemy.generics import GUID, TIMESTAMPAware
from pydantic import ValidationError
from sqlalchemy import Boolean, Integer, String, delete, event, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.pool import NullPool

from backend.app import db, emailer
from backend.app.current_user import as_user

log = logging.getLogger(__name__)
# The driver's debug log contains session values and password hashes, so it stays off
logging.getLogger("aiosqlite").setLevel(logging.WARNING)

COOKIE_NAME = "dorood_session"
SESSION_LIFETIME = timedelta(days=30)
SESSION_IDLE = timedelta(days=7)
SESSION_TOUCH = timedelta(hours=1)
RESET_LINK_SECONDS = 60 * 60
CONFIRM_LINK_SECONDS = 24 * 60 * 60
LIMIT_WINDOW = timedelta(minutes=15)
MAX_FAILURES_PER_EMAIL = 5
MAX_FAILURES_PER_SOURCE = 20
MAX_EMAILS_PER_HOUR = 3
MIN_PASSWORD = 12
MAX_PASSWORD = 1024

BAD_LOGIN = "Email or password is incorrect."
TOO_MANY = "Too many attempts. Try again in 15 minutes."
BAD_EMAIL = "Enter a valid email address."
TOO_SHORT = f"Use at least {MIN_PASSWORD} characters."
TOO_LONG = f"Use at most {MAX_PASSWORD:,} characters."
TOO_COMMON = "That password is too common. Choose another."
EXISTS = "This account could not be created. If you already have one, log in."
BAD_CONFIRM = "This link or password is not valid. Sign up again to get a new link."
BAD_RESET_LINK = "This link no longer works. Ask for a new one."


def now() -> datetime:
    return datetime.now(timezone.utc)


class AccountError(Exception):
    def __init__(self, status: int, detail: str, retry_after: int | None = None) -> None:
        super().__init__(detail)
        self.status = status
        self.detail = detail
        self.retry_after = retry_after


# Tables


class Base(DeclarativeBase):
    pass


class User(SQLAlchemyBaseUserTableUUID, Base):
    must_confirm: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reset_link_hash: Mapped[str | None] = mapped_column(String(64), index=True)
    confirm_link_hash: Mapped[str | None] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMPAware(timezone=True), default=now, nullable=False)


class AccessToken(SQLAlchemyBaseAccessTokenTableUUID, Base):
    last_used_at: Mapped[datetime] = mapped_column(TIMESTAMPAware(timezone=True), default=now, nullable=False)


class LoginFailure(Base):
    __tablename__ = "login_failure"
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email_key: Mapped[str] = mapped_column(String(64), index=True)
    source: Mapped[str] = mapped_column(String(100), index=True)
    at: Mapped[datetime] = mapped_column(TIMESTAMPAware(timezone=True))


class EmailRequest(Base):
    __tablename__ = "email_request"
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email_key: Mapped[str] = mapped_column(String(64), index=True)
    at: Mapped[datetime] = mapped_column(TIMESTAMPAware(timezone=True))


class ExistingData(Base):
    __tablename__ = "existing_data"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    user_id: Mapped[uuid.UUID] = mapped_column(GUID)
    assigned_at: Mapped[datetime] = mapped_column(TIMESTAMPAware(timezone=True), default=now)
    backup_path: Mapped[str] = mapped_column(String)


# Files


def accounts_path() -> Path:
    return db.data_dir() / "accounts.db"


def key_path() -> Path:
    return db.data_dir() / "accounts.key"


_engines: dict[Path, AsyncEngine] = {}


def _engine() -> AsyncEngine:
    path = accounts_path()
    if path not in _engines:
        engine = create_async_engine(f"sqlite+aiosqlite:///{path}", poolclass=NullPool, hide_parameters=True)

        @event.listens_for(engine.sync_engine, "connect")
        def _foreign_keys(connection, _record) -> None:
            cursor = connection.cursor()
            cursor.execute("PRAGMA foreign_keys = ON")
            cursor.close()

        _engines[path] = engine
    return _engines[path]


def _database() -> AsyncSession:
    return async_sessionmaker(_engine(), expire_on_commit=False)()


def _signing_key() -> str:
    path = key_path()
    try:
        handle = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        return path.read_text().strip()
    with os.fdopen(handle, "w") as target:
        target.write(secrets.token_urlsafe(48))
    return path.read_text().strip()


async def prepare() -> None:
    """Create accounts.db and the signing key if needed, and remove old rows."""
    accounts_path().parent.mkdir(parents=True, exist_ok=True)
    async with _engine().begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    accounts_path().chmod(0o600)
    _signing_key()
    async with _database() as database:
        await _remove_old_rows(database)
        await database.commit()


async def _remove_old_rows(database: AsyncSession) -> None:
    day_ago = now() - timedelta(hours=24)
    await database.execute(delete(LoginFailure).where(LoginFailure.at < day_ago))
    await database.execute(delete(EmailRequest).where(EmailRequest.at < day_ago))
    await database.execute(
        delete(AccessToken).where(
            (AccessToken.created_at < now() - SESSION_LIFETIME) | (AccessToken.last_used_at < now() - SESSION_IDLE)
        )
    )


# The library, with Dorood's rules added at its extension points


@lru_cache(maxsize=1)
def _common_passwords() -> frozenset[str]:
    lines = (Path(__file__).parent / "common_passwords.txt").read_text().splitlines()
    return frozenset(line.strip() for line in lines if line.strip() and not line.startswith("#"))


def fingerprint(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


class IdleLimitedTokens(SQLAlchemyAccessTokenDatabase[AccessToken]):
    """The library's session storage, plus the 7-day limit on unused sessions."""

    async def get_by_token(self, token: str, max_age: datetime | None = None) -> AccessToken | None:
        found = await super().get_by_token(token, max_age)
        if found is None or max_age is None:
            return found
        moment = now()
        if found.last_used_at < moment - SESSION_IDLE:
            return None
        if found.last_used_at < moment - SESSION_TOUCH:
            found = await self.update(found, {"last_used_at": moment})
        return found


class UserManager(UUIDIDMixin, BaseUserManager[User, uuid.UUID]):
    reset_password_token_lifetime_seconds = RESET_LINK_SECONDS
    verification_token_lifetime_seconds = CONFIRM_LINK_SECONDS

    def __init__(self, database: AsyncSession) -> None:
        super().__init__(SQLAlchemyUserDatabase(database, User))
        self.database = database
        self.reset_password_token_secret = _signing_key()
        self.verification_token_secret = self.reset_password_token_secret
        self.outbox: list[emailer.Message] = []

    async def validate_password(self, password: str, user: object) -> None:
        if len(password) < MIN_PASSWORD:
            raise exceptions.InvalidPasswordException(TOO_SHORT)
        if len(password) > MAX_PASSWORD:
            raise exceptions.InvalidPasswordException(TOO_LONG)
        lowered = password.strip().lower()
        same_as_email = lowered == str(getattr(user, "email", "")).lower()
        if lowered in _common_passwords() or len(set(lowered)) <= 3 or same_as_email:
            raise exceptions.InvalidPasswordException(TOO_COMMON)

    async def on_after_request_verify(self, user: User, token: str, request=None) -> None:
        await self.user_db.update(user, {"confirm_link_hash": fingerprint(token)})
        self.outbox.append(emailer.confirm_message(user.email, token))

    async def on_after_forgot_password(self, user: User, token: str, request=None) -> None:
        await self.user_db.update(user, {"reset_link_hash": fingerprint(token)})
        self.outbox.append(emailer.reset_message(user.email, token))

    async def on_after_reset_password(self, user: User, request=None) -> None:
        await self._password_changed(user, {"is_verified": True})

    async def on_after_update(self, user: User, update_dict: dict, request=None) -> None:
        if "password" in update_dict:
            await self._password_changed(user, {})

    async def _password_changed(self, user: User, changes: dict) -> None:
        await self.database.execute(delete(AccessToken).where(AccessToken.user_id == user.id))
        await self.database.execute(delete(LoginFailure).where(LoginFailure.email_key == email_key(user.email)))
        await self.user_db.update(user, {"reset_link_hash": None, "confirm_link_hash": None, **changes})


transport = CookieTransport(
    cookie_name=COOKIE_NAME,
    cookie_max_age=int(SESSION_LIFETIME.total_seconds()),
    cookie_secure=False,  # The app runs over plain http on this computer only
    cookie_httponly=True,
    cookie_samesite="strict",
)


def _sessions(database: AsyncSession) -> DatabaseStrategy:
    return DatabaseStrategy(
        IdleLimitedTokens(database, AccessToken),
        lifetime_seconds=int(SESSION_LIFETIME.total_seconds()),
    )


@asynccontextmanager
async def _manager() -> AsyncIterator[UserManager]:
    async with _database() as database:
        yield UserManager(database)


# What the rest of the app uses


@dataclass(frozen=True)
class Account:
    id: str
    email: str
    is_demo: bool


@dataclass
class Outcome:
    session: str | None = field(default=None, repr=False)
    messages: list[emailer.Message] = field(default_factory=list, repr=False)


def _account(user: User) -> Account:
    return Account(str(user.id), user.email, user.is_demo)


def clean_email(value: str) -> str:
    return (value or "").strip().lower()


def email_key(value: str) -> str:
    return fingerprint(clean_email(value))


def _new_user(email: str, password: str) -> schemas.BaseUserCreate:
    try:
        return schemas.BaseUserCreate(email=clean_email(email), password=password)
    except ValidationError as exc:
        raise AccountError(400, BAD_EMAIL) from exc


async def _find(manager: UserManager, email: str) -> User | None:
    return await manager.user_db.get_by_email(clean_email(email))


def prepare_user_data(user_id: object, is_demo: bool = False) -> None:
    with as_user(user_id, is_demo=is_demo):
        db.init_db()


async def _open_session(manager: UserManager, user: User) -> str:
    with as_user(user.id):
        missing = not db.db_path().exists()
    if missing:
        prepare_user_data(user.id, user.is_demo)
    return await _sessions(manager.database).write_token(user)


async def read_session(token: str | None) -> Account | None:
    if not token:
        return None
    async with _manager() as manager:
        user = await _sessions(manager.database).read_token(token, manager)
        if user is None or not user.is_active or user.must_confirm:
            return None
        return _account(user)


async def list_accounts() -> list[Account]:
    async with _database() as database:
        users = (await database.execute(select(User).order_by(User.created_at))).scalars().all()
        return [_account(user) for user in users]


async def find_account(email: str) -> Account | None:
    async with _manager() as manager:
        user = await _find(manager, email)
        return _account(user) if user else None


async def create_account(email: str, password: str, *, is_demo: bool = False) -> Account:
    """Create an account that can be used at once, without email."""
    async with _manager() as manager:
        user = await _create(manager, email, password, must_confirm=False, is_demo=is_demo)
        prepare_user_data(user.id, is_demo)
        return _account(user)


async def _create(manager: UserManager, email: str, password: str, *, must_confirm: bool, is_demo: bool = False) -> User:
    details = _new_user(email, password)
    try:
        user = await manager.create(details, safe=True)
    except exceptions.InvalidPasswordException as exc:
        raise AccountError(400, str(exc.reason)) from exc
    except (exceptions.UserAlreadyExists, IntegrityError) as exc:
        raise AccountError(409, EXISTS) from exc
    if must_confirm or is_demo:
        user = await manager.user_db.update(user, {"must_confirm": must_confirm, "is_demo": is_demo})
    return user


async def open_session(user_id: str) -> str:
    async with _manager() as manager:
        return await _open_session(manager, await manager.get(uuid.UUID(user_id)))


async def sign_up(email: str, password: str) -> Outcome:
    async with _manager() as manager:
        if not emailer.email_enabled():
            user = await _create(manager, email, password, must_confirm=False)
            prepare_user_data(user.id)
            return Outcome(session=await _open_session(manager, user))

        details = _new_user(email, password)
        try:
            await manager.validate_password(password, details)
        except exceptions.InvalidPasswordException as exc:
            raise AccountError(400, str(exc.reason)) from exc
        may_send = await _may_email(manager.database, email)
        user = await _find(manager, email)
        if user is None:
            try:
                user = await _create(manager, email, password, must_confirm=True)
            except AccountError as exc:
                if exc.status == 409:  # Someone used the same address a moment earlier
                    return Outcome()
                raise
        elif user.must_confirm:
            user = await manager.update(schemas.BaseUserUpdate(password=password), user)
        else:
            manager.password_helper.hash(password)  # Same work as a new account, so timing gives nothing away
            return Outcome(messages=[emailer.already_registered_message(user.email)] if may_send else [])
        await manager.request_verify(user)
        return Outcome(messages=manager.outbox if may_send else [])


async def confirm(token: str, password: str, source: str) -> Outcome:
    async with _manager() as manager:
        user = await _by_link(manager, User.confirm_link_hash, token)
        if user is None:
            raise AccountError(400, BAD_CONFIRM)
        attempt = await _start_attempt(manager.database, user.email, source)
        if await _password_matches(manager, user.email, password) is None:
            raise AccountError(400, BAD_CONFIRM)
        try:
            user = await manager.verify(token)
        except (exceptions.InvalidVerifyToken, exceptions.UserAlreadyVerified) as exc:
            await _forget_attempt(manager.database, attempt)
            raise AccountError(400, BAD_CONFIRM) from exc
        await _clear_failures(manager.database, user.email)
        user = await manager.user_db.update(user, {"must_confirm": False, "confirm_link_hash": None})
        prepare_user_data(user.id)
        return Outcome(session=await _open_session(manager, user))


async def log_in(email: str, password: str, source: str, old_session: str | None = None) -> Outcome:
    async with _manager() as manager:
        await _start_attempt(manager.database, email, source)
        user = await _password_matches(manager, email, password)
        if user is None or not user.is_active or user.must_confirm:
            raise AccountError(401, BAD_LOGIN)
        await _clear_failures(manager.database, email)
        if old_session:
            await _sessions(manager.database).destroy_token(old_session, user)
        return Outcome(session=await _open_session(manager, user))


async def log_out(session: str) -> None:
    async with _manager() as manager:
        strategy = _sessions(manager.database)
        user = await strategy.read_token(session, manager)
        if user is not None:
            await strategy.destroy_token(session, user)


async def ask_for_reset(email: str) -> Outcome:
    async with _manager() as manager:
        may_send = await _may_email(manager.database, email)
        user = await _find(manager, email)
        if user is None or not user.is_active or user.is_demo:
            manager.password_helper.hash(email)  # Same work as for a registered address
            return Outcome()
        if may_send:
            await manager.forgot_password(user)
        return Outcome(messages=manager.outbox)


async def reset_with_link(token: str, password: str) -> None:
    async with _manager() as manager:
        user = await _by_link(manager, User.reset_link_hash, token)
        if user is None:
            raise AccountError(400, BAD_RESET_LINK)
        try:
            user = await manager.reset_password(token, password)
        except exceptions.InvalidPasswordException as exc:
            raise AccountError(400, str(exc.reason)) from exc
        except (exceptions.InvalidResetPasswordToken, exceptions.UserNotExists, exceptions.UserInactive) as exc:
            raise AccountError(400, BAD_RESET_LINK) from exc
        await manager.user_db.update(user, {"must_confirm": False})


async def reset_by_command(email: str, password: str) -> None:
    async with _manager() as manager:
        user = await _find(manager, email)
        if user is None:
            raise AccountError(404, "No account uses that email.")
        try:
            user = await manager.update(schemas.BaseUserUpdate(password=password), user)
        except exceptions.InvalidPasswordException as exc:
            raise AccountError(400, str(exc.reason)) from exc
        await manager.user_db.update(user, {"must_confirm": False})


async def password_is_right(email: str, password: str) -> bool:
    async with _manager() as manager:
        return await _password_matches(manager, email, password) is not None


async def _password_matches(manager: UserManager, email: str, password: str) -> User | None:
    form = OAuth2PasswordRequestForm(username=clean_email(email), password=password[: MAX_PASSWORD + 1])
    return await manager.authenticate(form)


async def _by_link(manager: UserManager, column, token: str) -> User | None:
    """Only the newest link is accepted. The library then checks the link itself."""
    wanted = fingerprint(token or "")
    user = (await manager.database.execute(select(User).where(column == wanted))).scalar_one_or_none()
    if user is None or not hmac.compare_digest(getattr(user, column.key) or "", wanted):
        return None
    return user


# Limits


async def _start_attempt(database: AsyncSession, email: str, source: str) -> int:
    """Count this attempt before checking the password, or refuse it if there were too many."""
    moment = now()
    key = email_key(email)
    attempt = LoginFailure(email_key=key, source=source[:100], at=moment)
    database.add(attempt)
    await database.commit()
    wait = 0.0
    for column, value, limit in (
        (LoginFailure.email_key, key, MAX_FAILURES_PER_EMAIL),
        (LoginFailure.source, source[:100], MAX_FAILURES_PER_SOURCE),
    ):
        earlier = (column == value) & (LoginFailure.id < attempt.id)
        newest = (await database.execute(select(LoginFailure.at).where(earlier).order_by(LoginFailure.id.desc()).limit(1))).scalar()
        if newest is None or newest <= moment - LIMIT_WINDOW:
            continue
        count = await database.scalar(
            select(func.count()).select_from(LoginFailure).where(earlier & (LoginFailure.at > newest - LIMIT_WINDOW))
        )
        if count >= limit:
            wait = max(wait, (newest + LIMIT_WINDOW - moment).total_seconds())
    if wait > 0:
        await _forget_attempt(database, attempt.id)
        raise AccountError(429, TOO_MANY, retry_after=int(wait) + 1)
    return attempt.id


async def _forget_attempt(database: AsyncSession, attempt_id: int) -> None:
    await database.execute(delete(LoginFailure).where(LoginFailure.id == attempt_id))
    await database.commit()


async def _clear_failures(database: AsyncSession, email: str) -> None:
    await database.execute(delete(LoginFailure).where(LoginFailure.email_key == email_key(email)))
    await database.commit()


async def _may_email(database: AsyncSession, email: str) -> bool:
    key = email_key(email)
    recent = await database.scalar(
        select(func.count())
        .select_from(EmailRequest)
        .where((EmailRequest.email_key == key) & (EmailRequest.at > now() - timedelta(hours=1)))
    )
    if recent >= MAX_EMAILS_PER_HOUR:
        return False
    database.add(EmailRequest(email_key=key, at=now()))
    await database.commit()
    return True


# Data from before accounts


async def existing_data_record() -> ExistingData | None:
    async with _database() as database:
        return await database.get(ExistingData, 1)


async def record_existing_data(user_id: str, backup_path: Path) -> None:
    async with _database() as database:
        database.add(ExistingData(id=1, user_id=uuid.UUID(user_id), backup_path=str(backup_path)))
        await database.commit()
