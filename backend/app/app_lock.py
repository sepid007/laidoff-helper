"""Lets the account commands know whether the app is using the data folder."""

from __future__ import annotations

import fcntl
from collections.abc import Iterator
from contextlib import contextmanager

from backend.app import db


class AppIsRunning(RuntimeError):
    pass


@contextmanager
def _lock(kind: int) -> Iterator[None]:
    folder = db.data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "app.lock", "w") as handle:
        try:
            fcntl.flock(handle, kind | fcntl.LOCK_NB)
        except OSError as exc:
            raise AppIsRunning from exc
        yield


def held_by_app():
    """Taken while the app runs. The system releases it if the app stops for any reason."""
    return _lock(fcntl.LOCK_SH)


def held_by_command():
    """Taken by a command that must not run beside the app."""
    return _lock(fcntl.LOCK_EX)
