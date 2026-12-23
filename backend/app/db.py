from __future__ import annotations

import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_TASKS = (
    "Create an EDD account",
    "Sign the paperwork",
    "Start creating a new resume",
)

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".doc",
    ".docx",
    ".txt",
    ".rtf",
    ".odt",
}

MAX_FILE_BYTES = 10 * 1024 * 1024


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def data_dir() -> Path:
    return Path(os.environ.get("LAIDOFF_DATA_DIR", "data")).resolve()


def db_path() -> Path:
    return data_dir() / "laidoff.db"


def uploads_dir() -> Path:
    return data_dir() / "uploads"


def connect() -> sqlite3.Connection:
    data_dir().mkdir(parents=True, exist_ok=True)
    uploads_dir().mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path())
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db() -> None:
    with connect() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                name TEXT NOT NULL,
                last_employer TEXT,
                last_day_of_work TEXT,
                contact_information TEXT,
                notes TEXT,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS termination_files (
                id TEXT PRIMARY KEY,
                original_name TEXT NOT NULL,
                stored_name TEXT NOT NULL UNIQUE,
                content_type TEXT,
                size_bytes INTEGER NOT NULL,
                uploaded_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS checklist (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS checklist_tasks (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                status TEXT NOT NULL,
                origin TEXT NOT NULL,
                sort_order INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS checklist_task_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id TEXT NOT NULL REFERENCES checklist_tasks(id) ON DELETE CASCADE,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS journal_lock (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                salt TEXT NOT NULL,
                verifier TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS journals (
                entry_date TEXT PRIMARY KEY,
                ciphertext TEXT NOT NULL,
                nonce TEXT NOT NULL,
                tag TEXT NOT NULL,
                word_count INTEGER NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        connection.execute(
            "UPDATE checklist_tasks SET status = 'not_started' WHERE status = 'not_done'"
        )


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    if row is None:
        return None
    return dict(row)


def get_profile() -> dict | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM profile WHERE id = 1").fetchone()
    return row_to_dict(row)


def save_profile(payload: dict) -> dict:
    name = (payload.get("name") or "").strip()
    if not name:
        raise ValueError("Name is required")

    last_day = (payload.get("last_day_of_work") or "").strip() or None
    if last_day:
        try:
            datetime.strptime(last_day, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Last day of work must use YYYY-MM-DD") from exc

    record = {
        "id": 1,
        "name": name,
        "last_employer": (payload.get("last_employer") or "").strip() or None,
        "last_day_of_work": last_day,
        "contact_information": (payload.get("contact_information") or "").strip() or None,
        "notes": (payload.get("notes") or "").strip() or None,
        "updated_at": utc_now(),
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO profile (
                id, name, last_employer, last_day_of_work,
                contact_information, notes, updated_at
            ) VALUES (
                :id, :name, :last_employer, :last_day_of_work,
                :contact_information, :notes, :updated_at
            )
            ON CONFLICT(id) DO UPDATE SET
                name = excluded.name,
                last_employer = excluded.last_employer,
                last_day_of_work = excluded.last_day_of_work,
                contact_information = excluded.contact_information,
                notes = excluded.notes,
                updated_at = excluded.updated_at
            """,
            record,
        )
    saved = get_profile()
    assert saved is not None
    return saved


def require_profile() -> dict:
    profile = get_profile()
    if profile is None:
        raise PermissionError("Save a profile with your name first")
    return profile


def list_files() -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT id, original_name, content_type, size_bytes, uploaded_at
            FROM termination_files
            ORDER BY uploaded_at, original_name
            """
        ).fetchall()
    return [dict(row) for row in rows]


def get_file(file_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM termination_files WHERE id = ?",
            (file_id,),
        ).fetchone()
    return row_to_dict(row)


def insert_file(record: dict, content: bytes) -> dict:
    destination = uploads_dir() / record["stored_name"]
    destination.write_bytes(content)
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO termination_files (
                id, original_name, stored_name, content_type, size_bytes, uploaded_at
            ) VALUES (
                :id, :original_name, :stored_name, :content_type, :size_bytes, :uploaded_at
            )
            """,
            record,
        )
    stored = get_file(record["id"])
    assert stored is not None
    return stored


def delete_file(file_id: str) -> bool:
    record = get_file(file_id)
    if record is None:
        return False
    path = uploads_dir() / record["stored_name"]
    if path.exists():
        path.unlink()
    with connect() as connection:
        connection.execute("DELETE FROM termination_files WHERE id = ?", (file_id,))
    return True


def ensure_checklist() -> None:
    with connect() as connection:
        existing = connection.execute("SELECT id FROM checklist WHERE id = 1").fetchone()
        if existing is None:
            now = utc_now()
            connection.execute(
                "INSERT INTO checklist (id, created_at) VALUES (1, ?)",
                (now,),
            )
            for index, title in enumerate(DEFAULT_TASKS, start=1):
                connection.execute(
                    """
                    INSERT INTO checklist_tasks (
                        id, title, status, origin, sort_order, created_at, updated_at
                    ) VALUES (?, ?, 'not_started', 'default', ?, ?, ?)
                    """,
                    (f"default-{index}", title, index, now, now),
                )


def _notes_for(connection: sqlite3.Connection, task_id: str) -> list[dict]:
    rows = connection.execute(
        """
        SELECT id, body, created_at
        FROM checklist_task_notes
        WHERE task_id = ?
        ORDER BY id
        """,
        (task_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def _task_payload(connection: sqlite3.Connection, row: sqlite3.Row) -> dict:
    task = dict(row)
    task["notes"] = _notes_for(connection, task["id"])
    return task


def list_tasks() -> list[dict]:
    ensure_checklist()
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT id, title, status, origin, updated_at
            FROM checklist_tasks
            ORDER BY sort_order, created_at
            """
        ).fetchall()
        return [_task_payload(connection, row) for row in rows]


def add_task(title: str) -> dict:
    cleaned = title.strip()
    if not cleaned:
        raise ValueError("Task name is required")
    ensure_checklist()
    now = utc_now()
    task_id = uuid.uuid4().hex
    with connect() as connection:
        row = connection.execute(
            "SELECT COALESCE(MIN(sort_order), 1) AS min_order FROM checklist_tasks"
        ).fetchone()
        sort_order = int(row["min_order"]) - 1
        connection.execute(
            """
            INSERT INTO checklist_tasks (
                id, title, status, origin, sort_order, created_at, updated_at
                    ) VALUES (?, ?, 'not_started', 'custom', ?, ?, ?)
            """,
            (task_id, cleaned, sort_order, now, now),
        )
        saved = connection.execute(
            "SELECT id, title, status, origin, updated_at FROM checklist_tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
        return _task_payload(connection, saved)


def get_task(task_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT id, title, status, origin, updated_at FROM checklist_tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
        if row is None:
            return None
        return _task_payload(connection, row)


def update_task_status(task_id: str, status: str) -> dict | None:
    if status not in {"not_started", "in_progress", "done"}:
        raise ValueError("Status must be not_started, in_progress, or done")
    task = get_task(task_id)
    if task is None:
        return None
    if task["status"] == "done" and status == "in_progress":
        raise ValueError("A done task cannot be changed to in progress")
    with connect() as connection:
        connection.execute(
            "UPDATE checklist_tasks SET status = ?, updated_at = ? WHERE id = ?",
            (status, utc_now(), task_id),
        )
    return get_task(task_id)


def delete_task(task_id: str) -> str:
    task = get_task(task_id)
    if task is None:
        return "missing"
    if task["origin"] == "default":
        return "default"
    if task["status"] == "done":
        return "done"
    with connect() as connection:
        connection.execute("DELETE FROM checklist_task_notes WHERE task_id = ?", (task_id,))
        connection.execute("DELETE FROM checklist_tasks WHERE id = ?", (task_id,))
    return "deleted"


def append_note(task_id: str, body: str) -> dict | None:
    cleaned = body.strip()
    if not cleaned:
        raise ValueError("Note is required")
    task = get_task(task_id)
    if task is None:
        return None
    now = utc_now()
    with connect() as connection:
        connection.execute(
            "INSERT INTO checklist_task_notes (task_id, body, created_at) VALUES (?, ?, ?)",
            (task_id, cleaned, now),
        )
        connection.execute(
            "UPDATE checklist_tasks SET updated_at = ? WHERE id = ?",
            (now, task_id),
        )
    return get_task(task_id)


def get_journal_lock() -> dict | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM journal_lock WHERE id = 1").fetchone()
    return row_to_dict(row)


def create_journal_lock(salt: str, verifier: str) -> None:
    with connect() as connection:
        connection.execute(
            "INSERT INTO journal_lock (id, salt, verifier, updated_at) VALUES (1, ?, ?, ?)",
            (salt, verifier, utc_now()),
        )


def list_journal_rows() -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM journals ORDER BY entry_date DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def save_journal_row(entry: dict) -> None:
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO journals (entry_date, ciphertext, nonce, tag, word_count, updated_at)
            VALUES (:entry_date, :ciphertext, :nonce, :tag, :word_count, :updated_at)
            ON CONFLICT(entry_date) DO UPDATE SET
                ciphertext = excluded.ciphertext,
                nonce = excluded.nonce,
                tag = excluded.tag,
                word_count = excluded.word_count,
                updated_at = excluded.updated_at
            """,
            entry,
        )


def reset_journals() -> None:
    with connect() as connection:
        connection.execute("DELETE FROM journals")
        connection.execute("DELETE FROM journal_lock")

