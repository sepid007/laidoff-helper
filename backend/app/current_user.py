from __future__ import annotations

import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar, Token
from dataclasses import dataclass, field


class NoCurrentUser(RuntimeError):
    """Private data was requested without saying whose it is."""


@dataclass(frozen=True)
class CurrentUser:
    user_id: str
    session: str | None = field(default=None, repr=False)
    is_demo: bool = False
    building: bool = False  # Use <user id>.partial, while a new folder is being prepared

    @property
    def folder(self) -> str:
        return f"{self.user_id}.partial" if self.building else self.user_id


_current: ContextVar[CurrentUser | None] = ContextVar("dorood_current_user", default=None)


def clean_user_id(value: object) -> str:
    """User IDs name folders, so only a real UUID is accepted."""
    try:
        return str(uuid.UUID(str(value)))
    except ValueError as exc:
        raise NoCurrentUser("The user ID is not valid") from exc


def set_current(user: CurrentUser | None) -> Token:
    return _current.set(user)


def reset_current(token: Token) -> None:
    _current.reset(token)


def get_current() -> CurrentUser | None:
    return _current.get()


def require_current() -> CurrentUser:
    user = _current.get()
    if user is None:
        raise NoCurrentUser("No user is signed in for this work")
    return user


def require_user_id() -> str:
    return require_current().user_id


@contextmanager
def as_user(
    user_id: object, session: str | None = None, is_demo: bool = False, building: bool = False
) -> Iterator[CurrentUser]:
    user = CurrentUser(clean_user_id(user_id), session, is_demo, building)
    token = _current.set(user)
    try:
        yield user
    finally:
        _current.reset(token)


@contextmanager
def as_nobody() -> Iterator[None]:
    token = _current.set(None)
    try:
        yield
    finally:
        _current.reset(token)
