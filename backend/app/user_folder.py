"""Build a user's folder beside the current one, then swap it in."""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from backend.app import db
from backend.app.current_user import as_user


def backups_dir() -> Path:
    return db.data_dir() / "backups"


def new_backup_path(label: str) -> Path:
    db.make_private_dir(backups_dir())
    name = f"{label}-{datetime.now():%Y%m%d-%H%M%S}"
    path = backups_dir() / name
    number = 2
    while path.exists():
        path = backups_dir() / f"{name}-{number}"
        number += 1
    return path


def folder_of(user_id: str, building: bool = False) -> Path:
    with as_user(user_id, building=building):
        return db.user_dir()


def start_building(user_id: str) -> Path:
    """An empty folder to fill. Anything left by an interrupted attempt is removed."""
    folder = folder_of(user_id, building=True)
    if folder.exists():
        shutil.rmtree(folder)
    db.make_private_dir(db.users_dir())
    db.make_private_dir(folder)
    db.make_private_dir(folder / "uploads")
    return folder


def stop_building(user_id: str) -> None:
    shutil.rmtree(folder_of(user_id, building=True), ignore_errors=True)


def swap_in(user_id: str) -> Path | None:
    """Put the finished folder in place. The earlier folder is kept in backups."""
    folder = folder_of(user_id)
    kept = None
    if folder.exists():
        kept = new_backup_path(f"account-{user_id}")
        folder.rename(kept)
    folder_of(user_id, building=True).rename(folder)
    return kept
