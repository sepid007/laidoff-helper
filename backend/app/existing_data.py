"""Move the data from before accounts into one account. The original files are only read."""

from __future__ import annotations

import hashlib
import shutil
import sqlite3
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from backend.app import accounts, db, user_folder
from backend.app.current_user import as_user

COMMAND = ".venv/bin/python -m backend.app.accounts_cli assign-existing-data"
WAITING = f"""Data from before accounts is waiting and no account can see it.
Sign up in Dorood, stop the app, then run:
  {COMMAND} YOUR_EMAIL"""

NO_ACCOUNT = "No account uses that email. Sign up in Dorood first."
NOTHING = "There is no data from before accounts."
HAS_DATA = "That account already has data. Add --replace to back it up and replace it."
NO_MATCH = "The copy did not match, so nothing was moved. Your data is unchanged."
COULD_NOT_COPY = "The data could not be copied, so nothing was moved. Your data is unchanged."


class Stopped(Exception):
    """The move stopped with nothing half-changed. The text is for the owner."""


class Mismatch(Exception):
    pass


@dataclass(frozen=True)
class Checked:
    tables: int
    records: int
    files: int


@dataclass(frozen=True)
class Assigned:
    backup: Path
    checked: Checked


def original_db() -> Path:
    return db.data_dir() / "laidoff.db"


def original_uploads() -> Path:
    return db.data_dir() / "uploads"


async def is_waiting() -> bool:
    return original_db().exists() and await accounts.existing_data_record() is None


async def assign(email: str, replace: bool = False) -> Assigned:
    account = await accounts.find_account(email)
    if account is None:
        raise Stopped(NO_ACCOUNT)
    record = await accounts.existing_data_record()
    if record is not None:
        raise Stopped(f"The existing data was already assigned on {record.assigned_at.astimezone():%B %-d, %Y}.")
    if not original_db().exists():
        raise Stopped(NOTHING)

    finished = _finished_earlier(account.id)
    if finished is None:
        if not replace and _has_data(account.id):
            raise Stopped(HAS_DATA)
        finished = _move(account.id)
    await accounts.record_existing_data(account.id, finished.backup)
    return finished


def _move(user_id: str) -> Assigned:
    try:
        backup = _back_up()
        _build(user_id)
        checked = _check(user_folder.folder_of(user_id, building=True))
    except Mismatch as exc:
        user_folder.stop_building(user_id)
        raise Stopped(NO_MATCH) from exc
    except (OSError, sqlite3.Error) as exc:
        user_folder.stop_building(user_id)
        raise Stopped(COULD_NOT_COPY) from exc
    user_folder.swap_in(user_id)
    return Assigned(backup, checked)


def _back_up() -> Path:
    backup = user_folder.new_backup_path("before-accounts")
    db.make_private_dir(backup)
    # A leftover -journal or -wal file belongs to the database, so it is kept with it
    for path in sorted(db.data_dir().glob("laidoff.db*")):
        shutil.copy2(path, backup / path.name)
        if _file_hash(path) != _file_hash(backup / path.name):
            raise Mismatch
    if original_uploads().is_dir():
        shutil.copytree(original_uploads(), backup / "uploads")
        if _files(original_uploads()) != _files(backup / "uploads"):
            raise Mismatch
    return backup


def _build(user_id: str) -> None:
    folder = user_folder.start_building(user_id)
    with closing(_read_only(original_db())) as source, closing(sqlite3.connect(folder / "laidoff.db")) as target:
        source.backup(target)
    if original_uploads().is_dir():
        shutil.copytree(original_uploads(), folder / "uploads", dirs_exist_ok=True)
    with as_user(user_id, building=True):
        db.init_db()


def _check(folder: Path) -> Checked:
    """Every original record and file must be in the new folder, unchanged, and nothing else."""
    records = 0
    with closing(_read_only(original_db())) as old, closing(_read_only(folder / "laidoff.db")) as new:
        old_tables, new_tables = _tables(old), _tables(new)
        for name in new_tables:
            columns = _columns(old, name) if name in old_tables else _columns(new, name)
            select = "SELECT {} FROM {}".format(", ".join(map(_quoted, columns)), _quoted(name))
            before = Counter(old.execute(select)) if name in old_tables else Counter()
            if before != Counter(new.execute(select)):
                raise Mismatch
            records += before.total()
        if set(old_tables) - set(new_tables):
            raise Mismatch
    files = _files(original_uploads())
    if files != _files(folder / "uploads"):
        raise Mismatch
    return Checked(len(new_tables), records, len(files))


def _finished_earlier(user_id: str) -> Assigned | None:
    """An earlier run may have stopped after the folder was in place but before it was recorded."""
    backups = sorted(user_folder.backups_dir().glob("before-accounts-*"))
    folder = user_folder.folder_of(user_id)
    if not backups or not (folder / "laidoff.db").exists():
        return None
    try:
        return Assigned(backups[-1], _check(folder))
    except (Mismatch, sqlite3.Error):
        return None


def _has_data(user_id: str) -> bool:
    folder = user_folder.folder_of(user_id)
    if not (folder / "laidoff.db").exists():
        return False
    if _files(folder / "uploads"):
        return True
    with closing(_read_only(folder / "laidoff.db")) as connection:
        return any(connection.execute(f"SELECT 1 FROM {_quoted(name)} LIMIT 1").fetchone() for name in _tables(connection))


def _read_only(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)


def _quoted(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def _tables(connection: sqlite3.Connection) -> list[str]:
    rows = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite\\_%' ESCAPE '\\' ORDER BY name"
    )
    return [row[0] for row in rows]


def _columns(connection: sqlite3.Connection, table: str) -> list[str]:
    return [row[1] for row in connection.execute(f"PRAGMA table_info({_quoted(table)})")]


def _file_hash(path: Path) -> tuple[int, str]:
    with path.open("rb") as handle:
        return path.stat().st_size, hashlib.file_digest(handle, "sha256").hexdigest()


def _files(folder: Path) -> dict[str, tuple[int, str]]:
    return {str(path.relative_to(folder)): _file_hash(path) for path in sorted(folder.rglob("*")) if path.is_file()}
