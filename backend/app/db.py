from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import date, datetime, timezone
from pathlib import Path

from backend.app.current_user import require_current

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


def local_today() -> str:
    return date.today().isoformat()


def data_dir() -> Path:
    from backend.app.datadir import configured_data_dir

    return configured_data_dir()


def users_dir() -> Path:
    return data_dir() / "users"


def user_dir() -> Path:
    """The signed-in user's own folder. Raises NoCurrentUser when there is none."""
    return users_dir() / require_current().folder


def db_path() -> Path:
    return user_dir() / "laidoff.db"


def uploads_dir() -> Path:
    return user_dir() / "uploads"


def make_private_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.mkdir(mode=0o700, exist_ok=True)


def connect() -> sqlite3.Connection:
    """Open the current user's database. This is the ownership check for every record."""
    uploads = uploads_dir()
    if not uploads.is_dir():
        make_private_dir(users_dir())
        make_private_dir(user_dir())
        make_private_dir(uploads)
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

            CREATE TABLE IF NOT EXISTS calendar_events (
                id TEXT PRIMARY KEY,
                event_type TEXT NOT NULL,
                title TEXT NOT NULL,
                starts_at_utc TEXT NOT NULL,
                time_zone TEXT NOT NULL,
                notes TEXT,
                contact_name TEXT,
                contact_phone_or_link TEXT,
                company TEXT,
                role TEXT,
                interviewer TEXT,
                location_or_link TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS email_reminders (
                id TEXT PRIMARY KEY,
                event_id TEXT NOT NULL REFERENCES calendar_events(id) ON DELETE CASCADE,
                offset TEXT NOT NULL,
                send_at_utc TEXT NOT NULL,
                status TEXT NOT NULL,
                sent_at TEXT,
                UNIQUE (event_id, offset)
            );

            CREATE TABLE IF NOT EXISTS money_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                savings_cents INTEGER,
                week_count INTEGER,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS money_severance (
                id TEXT PRIMARY KEY,
                amount_cents INTEGER NOT NULL,
                pay_date TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS money_unemployment (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                weekly_amount_cents INTEGER NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS money_income (
                id TEXT PRIMARY KEY,
                amount_cents INTEGER NOT NULL,
                arrives_on TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS money_bills (
                id TEXT PRIMARY KEY,
                amount_cents INTEGER NOT NULL,
                due_date TEXT NOT NULL,
                frequency TEXT NOT NULL,
                lender TEXT NOT NULL,
                priority TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS money_spendings (
                id TEXT PRIMARY KEY,
                category TEXT NOT NULL,
                name TEXT NOT NULL,
                amount_cents INTEGER NOT NULL,
                frequency TEXT NOT NULL,
                paid_on TEXT NOT NULL,
                can_cut INTEGER NOT NULL,
                counts_in_runway INTEGER NOT NULL,
                cut_confirmed INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS money_documents (
                id TEXT PRIMARY KEY,
                original_name TEXT NOT NULL,
                stored_name TEXT NOT NULL UNIQUE,
                content_type TEXT,
                size_bytes INTEGER NOT NULL,
                uploaded_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS money_hardship_drafts (
                id TEXT PRIMARY KEY,
                bill_id TEXT NOT NULL,
                reason TEXT NOT NULL,
                request_kind TEXT NOT NULL,
                duration TEXT NOT NULL,
                body TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS people (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                company TEXT,
                how_known TEXT,
                notes TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS people_contacts (
                id TEXT PRIMARY KEY,
                person_id TEXT NOT NULL REFERENCES people(id) ON DELETE CASCADE,
                contacted_on TEXT NOT NULL,
                how TEXT NOT NULL,
                result TEXT NOT NULL,
                notes TEXT,
                follow_up_requested INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS people_follow_ups (
                id TEXT PRIMARY KEY,
                person_id TEXT NOT NULL REFERENCES people(id) ON DELETE CASCADE,
                contact_id TEXT REFERENCES people_contacts(id) ON DELETE CASCADE,
                follow_up_on TEXT NOT NULL,
                status TEXT NOT NULL,
                event_id TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS jobs_resumes (
                id TEXT PRIMARY KEY,
                original_name TEXT NOT NULL,
                stored_name TEXT NOT NULL UNIQUE,
                content_type TEXT,
                size_bytes INTEGER NOT NULL,
                is_main INTEGER NOT NULL,
                uploaded_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS jobs_applications (
                id TEXT PRIMARY KEY,
                company TEXT NOT NULL,
                company_address TEXT,
                position TEXT NOT NULL,
                type_of_work TEXT,
                job_id TEXT,
                found_at TEXT,
                link TEXT,
                description TEXT,
                person_contacted TEXT,
                notes TEXT,
                status TEXT NOT NULL,
                applied_on TEXT,
                resume_id TEXT REFERENCES jobs_resumes(id),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS jobs_status_changes (
                id TEXT PRIMARY KEY,
                application_id TEXT NOT NULL REFERENCES jobs_applications(id) ON DELETE CASCADE,
                status TEXT NOT NULL,
                changed_on TEXT NOT NULL,
                is_start INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS jobs_activities (
                id TEXT PRIMARY KEY,
                activity_on TEXT NOT NULL,
                company TEXT,
                company_address TEXT,
                person_contacted TEXT,
                type_of_work TEXT,
                result TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS jobs_certification (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                enabled INTEGER NOT NULL,
                first_on TEXT,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS jobs_certification_events (
                event_id TEXT PRIMARY KEY REFERENCES calendar_events(id) ON DELETE CASCADE,
                occurs_on TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS agent_runs (
                id TEXT PRIMARY KEY,
                application_id TEXT REFERENCES jobs_applications(id) ON DELETE CASCADE,
                kind TEXT NOT NULL,
                state TEXT NOT NULL,
                input_link TEXT,
                input_text TEXT,
                resume_id TEXT,
                resume_name TEXT,
                resume_text TEXT,
                result TEXT,
                incomplete TEXT NOT NULL DEFAULT '[]',
                searches_used INTEGER NOT NULL DEFAULT 0,
                cancel_requested INTEGER NOT NULL DEFAULT 0,
                error TEXT,
                started_at TEXT NOT NULL,
                ended_at TEXT
            );

            CREATE INDEX IF NOT EXISTS agent_runs_by_application
                ON agent_runs (application_id, started_at DESC);

            CREATE TABLE IF NOT EXISTS agent_run_steps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL REFERENCES agent_runs(id) ON DELETE CASCADE,
                at TEXT NOT NULL,
                kind TEXT NOT NULL,
                section TEXT,
                detail TEXT NOT NULL,
                link TEXT
            );

            CREATE TABLE IF NOT EXISTS agent_items (
                id TEXT PRIMARY KEY,
                application_id TEXT NOT NULL REFERENCES jobs_applications(id) ON DELETE CASCADE,
                run_id TEXT NOT NULL REFERENCES agent_runs(id) ON DELETE CASCADE,
                kind TEXT NOT NULL,
                state TEXT NOT NULL,
                payload TEXT NOT NULL DEFAULT '{}',
                text TEXT,
                edited INTEGER NOT NULL DEFAULT 0,
                person_id TEXT,
                person_name TEXT,
                resume_id TEXT,
                resume_name TEXT,
                check_message TEXT,
                sort_order INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                decided_at TEXT
            );

            CREATE TABLE IF NOT EXISTS agent_suggestions (
                id TEXT PRIMARY KEY,
                application_id TEXT NOT NULL REFERENCES jobs_applications(id) ON DELETE CASCADE,
                status_change_id TEXT NOT NULL REFERENCES jobs_status_changes(id) ON DELETE CASCADE,
                kind TEXT NOT NULL,
                proposed_on TEXT,
                note TEXT,
                state TEXT NOT NULL,
                event_id TEXT REFERENCES calendar_events(id) ON DELETE SET NULL,
                created_at TEXT NOT NULL,
                decided_at TEXT,
                UNIQUE (status_change_id, kind)
            );
            """
        )
        _make_follow_up_contact_optional(connection)
        connection.execute(
            "UPDATE checklist_tasks SET status = 'not_started' WHERE status = 'not_done'"
        )
        columns = {
            row[1] for row in connection.execute("PRAGMA table_info(profile)").fetchall()
        }
        if "email" not in columns:
            connection.execute("ALTER TABLE profile ADD COLUMN email TEXT")
        _add_agent_columns(connection)
        _add_columns(
            connection,
            "profile",
            {
                "career_goals": "TEXT",
                "preferred_locations": "TEXT",
                "remote_preference": "TEXT",
                "work_authorization": "TEXT",
            },
        )
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS jobs_fit_scores (
                id TEXT PRIMARY KEY,
                application_id TEXT NOT NULL UNIQUE REFERENCES jobs_applications(id) ON DELETE CASCADE,
                run_id TEXT NOT NULL,
                partial INTEGER NOT NULL,
                career_goals_used TEXT,
                profile_note TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS jobs_fit_checks (
                application_id TEXT PRIMARY KEY REFERENCES jobs_applications(id) ON DELETE CASCADE,
                location_result TEXT NOT NULL,
                location_quote TEXT NOT NULL DEFAULT '',
                remote_result TEXT NOT NULL,
                remote_quote TEXT NOT NULL DEFAULT '',
                authorization_result TEXT NOT NULL,
                authorization_quote TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS jobs_applied_copies (
                application_id TEXT PRIMARY KEY REFERENCES jobs_applications(id) ON DELETE CASCADE,
                applied_on TEXT NOT NULL,
                posting_text TEXT NOT NULL,
                resume_text TEXT NOT NULL DEFAULT '',
                letter_text TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS jobs_followup_suggestions (
                id TEXT PRIMARY KEY,
                application_id TEXT NOT NULL REFERENCES jobs_applications(id) ON DELETE CASCADE,
                sequence INTEGER NOT NULL,
                proposed_on TEXT NOT NULL,
                state TEXT NOT NULL,
                event_id TEXT,
                created_at TEXT NOT NULL,
                decided_at TEXT
            );
            """
        )
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS agent_questions (
                id TEXT PRIMARY KEY,
                application_id TEXT NOT NULL REFERENCES jobs_applications(id) ON DELETE CASCADE,
                run_id TEXT NOT NULL REFERENCES agent_runs(id) ON DELETE CASCADE,
                question TEXT NOT NULL,
                reason TEXT,
                state TEXT NOT NULL,
                answer TEXT,
                asked_at TEXT NOT NULL,
                answered_at TEXT,
                given_to TEXT NOT NULL DEFAULT '[]'
            );
            CREATE INDEX IF NOT EXISTS agent_questions_by_application
                ON agent_questions (application_id, asked_at DESC);
            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS search_cache (
                provider TEXT NOT NULL,
                query TEXT NOT NULL,
                kind TEXT NOT NULL,
                results_json TEXT NOT NULL,
                saved_at TEXT NOT NULL,
                PRIMARY KEY (provider, query, kind)
            );
            """
        )


def _add_columns(connection: sqlite3.Connection, table: str, columns: dict[str, str]) -> None:
    existing = {row[1] for row in connection.execute(f"PRAGMA table_info({table})").fetchall()}
    for name, declaration in columns.items():
        if name not in existing:
            connection.execute(f"ALTER TABLE {table} ADD COLUMN {name} {declaration}")


def _add_agent_columns(connection: sqlite3.Connection) -> None:
    _add_columns(
        connection,
        "agent_runs",
        {
            "research_mode": "TEXT",
            "agent_failure": "TEXT",
            "finish_reason": "TEXT",
            "actions_used": "INTEGER NOT NULL DEFAULT 0",
        },
    )
    _add_columns(
        connection,
        "agent_run_steps",
        {
            "action": "TEXT",
            "input": "TEXT",
            "reason": "TEXT",
            "outcome": "TEXT",
        },
    )


def _make_follow_up_contact_optional(connection: sqlite3.Connection) -> None:
    columns = {
        row[1]: row[3]
        for row in connection.execute("PRAGMA table_info(people_follow_ups)").fetchall()
    }
    if not columns.get("contact_id"):
        return
    connection.executescript(
        """
        BEGIN;
        CREATE TABLE people_follow_ups_rebuilt (
            id TEXT PRIMARY KEY,
            person_id TEXT NOT NULL REFERENCES people(id) ON DELETE CASCADE,
            contact_id TEXT REFERENCES people_contacts(id) ON DELETE CASCADE,
            follow_up_on TEXT NOT NULL,
            status TEXT NOT NULL,
            event_id TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        INSERT INTO people_follow_ups_rebuilt (
            id, person_id, contact_id, follow_up_on, status, event_id, created_at, updated_at
        )
        SELECT id, person_id, contact_id, follow_up_on, status, event_id, created_at, updated_at
        FROM people_follow_ups;
        DROP TABLE people_follow_ups;
        ALTER TABLE people_follow_ups_rebuilt RENAME TO people_follow_ups;
        COMMIT;
        """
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

    email = (payload.get("email") or "").strip() or None
    if email and ("@" not in email or "." not in email.split("@")[-1]):
        raise ValueError("Email address is not valid")

    record = {
        "id": 1,
        "name": name,
        "last_employer": (payload.get("last_employer") or "").strip() or None,
        "last_day_of_work": last_day,
        "contact_information": (payload.get("contact_information") or "").strip() or None,
        "email": email,
        "notes": (payload.get("notes") or "").strip() or None,
        "career_goals": (payload.get("career_goals") or "").strip() or None,
        "preferred_locations": (payload.get("preferred_locations") or "").strip() or None,
        "remote_preference": (payload.get("remote_preference") or "").strip() or None,
        "work_authorization": (payload.get("work_authorization") or "").strip() or None,
        "updated_at": utc_now(),
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO profile (
                id, name, last_employer, last_day_of_work,
                contact_information, email, notes, career_goals, preferred_locations,
                remote_preference, work_authorization, updated_at
            ) VALUES (
                :id, :name, :last_employer, :last_day_of_work,
                :contact_information, :email, :notes, :career_goals, :preferred_locations,
                :remote_preference, :work_authorization, :updated_at
            )
            ON CONFLICT(id) DO UPDATE SET
                name = excluded.name,
                last_employer = excluded.last_employer,
                last_day_of_work = excluded.last_day_of_work,
                contact_information = excluded.contact_information,
                email = excluded.email,
                notes = excluded.notes,
                career_goals = excluded.career_goals,
                preferred_locations = excluded.preferred_locations,
                remote_preference = excluded.remote_preference,
                work_authorization = excluded.work_authorization,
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


def delete_journal_row(entry_date: str) -> None:
    with connect() as connection:
        connection.execute("DELETE FROM journals WHERE entry_date = ?", (entry_date,))


def reset_journals() -> None:
    with connect() as connection:
        connection.execute("DELETE FROM journals")
        connection.execute("DELETE FROM journal_lock")


EVENT_TYPES = {"reminder", "call", "interview", "other"}
REMINDER_OFFSETS = {"at_time", "15_minutes", "1_hour", "1_day"}


def _event_with_reminders(connection: sqlite3.Connection, row: sqlite3.Row) -> dict:
    event = dict(row)
    reminders = connection.execute(
        """
        SELECT id, event_id, offset, send_at_utc, status, sent_at
        FROM email_reminders
        WHERE event_id = ? AND status != 'canceled'
        ORDER BY send_at_utc, offset
        """,
        (event["id"],),
    ).fetchall()
    event["reminders"] = [dict(item) for item in reminders]
    return event


def list_events() -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM calendar_events
            ORDER BY created_at, rowid
            """
        ).fetchall()
        return [_event_with_reminders(connection, row) for row in rows]


def get_event(event_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM calendar_events WHERE id = ?",
            (event_id,),
        ).fetchone()
        if row is None:
            return None
        return _event_with_reminders(connection, row)


def save_event(record: dict) -> dict:
    now = utc_now()
    event_id = record.get("id") or uuid.uuid4().hex
    existing = get_event(event_id)
    payload = {
        "id": event_id,
        "event_type": record["event_type"],
        "title": record["title"],
        "starts_at_utc": record["starts_at_utc"],
        "time_zone": record["time_zone"],
        "notes": record.get("notes"),
        "contact_name": record.get("contact_name"),
        "contact_phone_or_link": record.get("contact_phone_or_link"),
        "company": record.get("company"),
        "role": record.get("role"),
        "interviewer": record.get("interviewer"),
        "location_or_link": record.get("location_or_link"),
        "created_at": existing["created_at"] if existing else now,
        "updated_at": now,
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO calendar_events (
                id, event_type, title, starts_at_utc, time_zone, notes,
                contact_name, contact_phone_or_link, company, role, interviewer,
                location_or_link, created_at, updated_at
            ) VALUES (
                :id, :event_type, :title, :starts_at_utc, :time_zone, :notes,
                :contact_name, :contact_phone_or_link, :company, :role, :interviewer,
                :location_or_link, :created_at, :updated_at
            )
            ON CONFLICT(id) DO UPDATE SET
                event_type = excluded.event_type,
                title = excluded.title,
                starts_at_utc = excluded.starts_at_utc,
                time_zone = excluded.time_zone,
                notes = excluded.notes,
                contact_name = excluded.contact_name,
                contact_phone_or_link = excluded.contact_phone_or_link,
                company = excluded.company,
                role = excluded.role,
                interviewer = excluded.interviewer,
                location_or_link = excluded.location_or_link,
                updated_at = excluded.updated_at
            """,
            payload,
        )
    saved = get_event(event_id)
    assert saved is not None
    return saved


def delete_event(event_id: str) -> bool:
    event = get_event(event_id)
    if event is None:
        return False
    with connect() as connection:
        connection.execute(
            "UPDATE email_reminders SET status = 'canceled' WHERE event_id = ?",
            (event_id,),
        )
        connection.execute("DELETE FROM email_reminders WHERE event_id = ?", (event_id,))
        connection.execute("DELETE FROM calendar_events WHERE id = ?", (event_id,))
    return True


def get_money_settings() -> dict:
    with connect() as connection:
        row = connection.execute("SELECT * FROM money_settings WHERE id = 1").fetchone()
    if row is None:
        return {"savings_cents": None, "week_count": None, "updated_at": None}
    return dict(row)


def save_money_settings(savings_cents: int | None, week_count: int | None) -> dict:
    current = get_money_settings()
    record = {
        "id": 1,
        "savings_cents": current["savings_cents"] if savings_cents is None else savings_cents,
        "week_count": current["week_count"] if week_count is None else week_count,
        "updated_at": utc_now(),
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO money_settings (id, savings_cents, week_count, updated_at)
            VALUES (:id, :savings_cents, :week_count, :updated_at)
            ON CONFLICT(id) DO UPDATE SET
                savings_cents = excluded.savings_cents,
                week_count = excluded.week_count,
                updated_at = excluded.updated_at
            """,
            record,
        )
    return get_money_settings()


def list_money_rows(table: str) -> list[dict]:
    with connect() as connection:
        rows = connection.execute(f"SELECT * FROM {table} ORDER BY rowid").fetchall()
    return [dict(row) for row in rows]


def get_money_row(table: str, row_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(f"SELECT * FROM {table} WHERE id = ?", (row_id,)).fetchone()
    return row_to_dict(row)


def insert_money_row(table: str, record: dict) -> dict:
    columns = ", ".join(record)
    placeholders = ", ".join(f":{key}" for key in record)
    with connect() as connection:
        connection.execute(
            f"INSERT INTO {table} ({columns}) VALUES ({placeholders})",
            record,
        )
    saved = get_money_row(table, record["id"])
    assert saved is not None
    return saved


def update_money_row(table: str, row_id: str, record: dict) -> dict | None:
    if get_money_row(table, row_id) is None:
        return None
    assignments = ", ".join(f"{key} = :{key}" for key in record)
    payload = {**record, "id": row_id}
    with connect() as connection:
        connection.execute(f"UPDATE {table} SET {assignments} WHERE id = :id", payload)
    return get_money_row(table, row_id)


def delete_money_row(table: str, row_id: str) -> bool:
    if get_money_row(table, row_id) is None:
        return False
    with connect() as connection:
        connection.execute(f"DELETE FROM {table} WHERE id = ?", (row_id,))
    return True


def get_unemployment() -> dict | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM money_unemployment WHERE id = 1").fetchone()
    return row_to_dict(row)


def save_unemployment(record: dict) -> dict:
    payload = {"id": 1, **record}
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO money_unemployment (id, weekly_amount_cents, start_date, end_date)
            VALUES (:id, :weekly_amount_cents, :start_date, :end_date)
            ON CONFLICT(id) DO UPDATE SET
                weekly_amount_cents = excluded.weekly_amount_cents,
                start_date = excluded.start_date,
                end_date = excluded.end_date
            """,
            payload,
        )
    saved = get_unemployment()
    assert saved is not None
    return saved


def delete_unemployment() -> None:
    with connect() as connection:
        connection.execute("DELETE FROM money_unemployment WHERE id = 1")


def insert_money_document(record: dict, content: bytes) -> dict:
    destination = uploads_dir() / record["stored_name"]
    destination.write_bytes(content)
    return insert_money_row("money_documents", record)


def money_snapshot() -> dict:
    return {
        "settings": get_money_settings(),
        "severance": list_money_rows("money_severance"),
        "unemployment": get_unemployment(),
        "income": list_money_rows("money_income"),
        "bills": list_money_rows("money_bills"),
        "spendings": list_money_rows("money_spendings"),
        "documents": list_money_rows("money_documents"),
        "hardship_drafts": list_money_rows("money_hardship_drafts"),
    }


def _optional_text(value: str | None) -> str | None:
    cleaned = (value or "").strip()
    return cleaned or None


def normalize_email(value: str | None) -> str | None:
    cleaned = _optional_text(value)
    return cleaned.casefold() if cleaned else None


def normalize_phone(value: str | None) -> str | None:
    cleaned = _optional_text(value)
    if not cleaned:
        return None
    return (
        cleaned.replace(" ", "")
        .replace("-", "")
        .replace("(", "")
        .replace(")", "")
    )


def _person_row(row: sqlite3.Row | dict) -> dict:
    return dict(row)


def list_people() -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM people ORDER BY name COLLATE NOCASE, created_at, rowid"
        ).fetchall()
    return [_person_row(row) for row in rows]


def get_person(person_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM people WHERE id = ?", (person_id,)).fetchone()
    return _person_row(row) if row else None


def person_conflict(email: str | None, phone: str | None, exclude_id: str | None = None) -> str | None:
    email_key = normalize_email(email)
    phone_key = normalize_phone(phone)
    for person in list_people():
        if exclude_id and person["id"] == exclude_id:
            continue
        if email_key and normalize_email(person.get("email")) == email_key:
            return "email"
        if phone_key and normalize_phone(person.get("phone")) == phone_key:
            return "phone"
    return None


def save_person(record: dict) -> dict:
    now = utc_now()
    person_id = record.get("id") or uuid.uuid4().hex
    existing = get_person(person_id)
    payload = {
        "id": person_id,
        "name": record["name"],
        "email": _optional_text(record.get("email")),
        "phone": _optional_text(record.get("phone")),
        "company": _optional_text(record.get("company")),
        "how_known": _optional_text(record.get("how_known")),
        "notes": _optional_text(record.get("notes")),
        "created_at": existing["created_at"] if existing else now,
        "updated_at": now,
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO people (
                id, name, email, phone, company, how_known, notes, created_at, updated_at
            ) VALUES (
                :id, :name, :email, :phone, :company, :how_known, :notes, :created_at, :updated_at
            )
            ON CONFLICT(id) DO UPDATE SET
                name = excluded.name,
                email = excluded.email,
                phone = excluded.phone,
                company = excluded.company,
                how_known = excluded.how_known,
                notes = excluded.notes,
                updated_at = excluded.updated_at
            """,
            payload,
        )
    saved = get_person(person_id)
    assert saved is not None
    return saved


def list_contacts(person_id: str) -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT * FROM people_contacts
            WHERE person_id = ?
            ORDER BY contacted_on DESC, created_at DESC, rowid DESC
            """,
            (person_id,),
        ).fetchall()
    contacts = []
    for row in rows:
        item = dict(row)
        item["follow_up_requested"] = bool(item["follow_up_requested"])
        contacts.append(item)
    return contacts


def get_contact(contact_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM people_contacts WHERE id = ?",
            (contact_id,),
        ).fetchone()
    if row is None:
        return None
    item = dict(row)
    item["follow_up_requested"] = bool(item["follow_up_requested"])
    return item


def save_contact(record: dict) -> dict:
    now = utc_now()
    contact_id = record.get("id") or uuid.uuid4().hex
    existing = get_contact(contact_id)
    payload = {
        "id": contact_id,
        "person_id": record["person_id"],
        "contacted_on": record["contacted_on"],
        "how": record["how"],
        "result": record["result"],
        "notes": _optional_text(record.get("notes")),
        "follow_up_requested": 1 if record.get("follow_up_requested") else 0,
        "created_at": existing["created_at"] if existing else now,
        "updated_at": now,
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO people_contacts (
                id, person_id, contacted_on, how, result, notes,
                follow_up_requested, created_at, updated_at
            ) VALUES (
                :id, :person_id, :contacted_on, :how, :result, :notes,
                :follow_up_requested, :created_at, :updated_at
            )
            ON CONFLICT(id) DO UPDATE SET
                contacted_on = excluded.contacted_on,
                how = excluded.how,
                result = excluded.result,
                notes = excluded.notes,
                follow_up_requested = excluded.follow_up_requested,
                updated_at = excluded.updated_at
            """,
            payload,
        )
    saved = get_contact(contact_id)
    assert saved is not None
    return saved


def _follow_up_row(row: sqlite3.Row) -> dict:
    return dict(row)


def get_follow_up(follow_up_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM people_follow_ups WHERE id = ?",
            (follow_up_id,),
        ).fetchone()
    return _follow_up_row(row) if row else None


def open_follow_up(person_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            """
            SELECT * FROM people_follow_ups
            WHERE person_id = ? AND status = 'open'
            ORDER BY created_at DESC, rowid DESC
            """,
            (person_id,),
        ).fetchone()
    return _follow_up_row(row) if row else None


def follow_up_for_event(event_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM people_follow_ups WHERE event_id = ?",
            (event_id,),
        ).fetchone()
    return _follow_up_row(row) if row else None


def follow_up_for_contact(contact_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM people_follow_ups WHERE contact_id = ?",
            (contact_id,),
        ).fetchone()
    return _follow_up_row(row) if row else None


def list_follow_ups(person_id: str) -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM people_follow_ups WHERE person_id = ?",
            (person_id,),
        ).fetchall()
    return [_follow_up_row(row) for row in rows]


def save_follow_up(record: dict) -> dict:
    now = utc_now()
    follow_up_id = record.get("id") or uuid.uuid4().hex
    existing = get_follow_up(follow_up_id)
    payload = {
        "id": follow_up_id,
        "person_id": record["person_id"],
        "contact_id": record.get("contact_id"),
        "follow_up_on": record["follow_up_on"],
        "status": record["status"],
        "event_id": record.get("event_id"),
        "created_at": existing["created_at"] if existing else now,
        "updated_at": now,
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO people_follow_ups (
                id, person_id, contact_id, follow_up_on, status, event_id,
                created_at, updated_at
            ) VALUES (
                :id, :person_id, :contact_id, :follow_up_on, :status, :event_id,
                :created_at, :updated_at
            )
            ON CONFLICT(id) DO UPDATE SET
                follow_up_on = excluded.follow_up_on,
                status = excluded.status,
                event_id = excluded.event_id,
                updated_at = excluded.updated_at
            """,
            payload,
        )
    saved = get_follow_up(follow_up_id)
    assert saved is not None
    return saved


def delete_follow_up(follow_up_id: str) -> None:
    follow_up = get_follow_up(follow_up_id)
    if follow_up is None:
        return
    if follow_up.get("event_id"):
        delete_event(follow_up["event_id"])
    with connect() as connection:
        connection.execute("DELETE FROM people_follow_ups WHERE id = ?", (follow_up_id,))


def delete_contact(contact_id: str) -> bool:
    contact = get_contact(contact_id)
    if contact is None:
        return False
    follow_up = follow_up_for_contact(contact_id)
    if follow_up is not None:
        delete_follow_up(follow_up["id"])
    with connect() as connection:
        connection.execute("DELETE FROM people_contacts WHERE id = ?", (contact_id,))
    return True


def delete_person(person_id: str) -> bool:
    person = get_person(person_id)
    if person is None:
        return False
    for follow_up in list_follow_ups(person_id):
        if follow_up.get("event_id"):
            delete_event(follow_up["event_id"])
    with connect() as connection:
        connection.execute("DELETE FROM people_follow_ups WHERE person_id = ?", (person_id,))
        connection.execute("DELETE FROM people_contacts WHERE person_id = ?", (person_id,))
        connection.execute("DELETE FROM people WHERE id = ?", (person_id,))
    return True



JOB_STATUSES = ("Saved", "Applied", "Interview", "Offer", "Rejected", "No response")


def normalize_key(value: str | None) -> str:
    return (value or "").strip().casefold()


def company_key(value: str | None) -> str:
    return " ".join((value or "").split()).casefold()


def _application_row(row: sqlite3.Row | dict) -> dict:
    item = dict(row)
    item.pop("resume_original_name", None)
    item["resume_name"] = dict(row).get("resume_original_name")
    return item


_APPLICATION_SELECT = """
    SELECT jobs_applications.*, jobs_resumes.original_name AS resume_original_name
    FROM jobs_applications
    LEFT JOIN jobs_resumes ON jobs_resumes.id = jobs_applications.resume_id
"""


def list_applications() -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            _APPLICATION_SELECT
            + """
            ORDER BY jobs_applications.applied_on IS NULL,
                     jobs_applications.applied_on DESC,
                     jobs_applications.created_at DESC,
                     jobs_applications.rowid DESC
            """
        ).fetchall()
    return [_application_row(row) for row in rows]


def get_application(application_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            _APPLICATION_SELECT + " WHERE jobs_applications.id = ?",
            (application_id,),
        ).fetchone()
    return _application_row(row) if row else None


def application_conflict(company: str, position: str, exclude_id: str | None = None) -> dict | None:
    key = (normalize_key(company), normalize_key(position))
    with connect() as connection:
        rows = connection.execute("SELECT id, company, position FROM jobs_applications").fetchall()
    for row in rows:
        if row["id"] != exclude_id and (normalize_key(row["company"]), normalize_key(row["position"])) == key:
            return dict(row)
    return None


_APPLICATION_FIELDS = (
    "company",
    "company_address",
    "position",
    "type_of_work",
    "job_id",
    "found_at",
    "link",
    "description",
    "person_contacted",
    "notes",
)


def save_application(record: dict) -> dict:
    now = utc_now()
    application_id = record.get("id") or uuid.uuid4().hex
    existing = get_application(application_id)
    payload = {
        "id": application_id,
        **{field: _optional_text(record.get(field)) for field in _APPLICATION_FIELDS},
        "status": record["status"],
        "applied_on": record.get("applied_on"),
        "resume_id": record.get("resume_id") or None,
        "created_at": existing["created_at"] if existing else now,
        "updated_at": now,
    }
    if payload["description"] is not None:
        payload["description"] = record["description"]
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO jobs_applications (
                id, company, company_address, position, type_of_work, job_id, found_at, link,
                description, person_contacted, notes, status, applied_on, resume_id,
                created_at, updated_at
            ) VALUES (
                :id, :company, :company_address, :position, :type_of_work, :job_id, :found_at, :link,
                :description, :person_contacted, :notes, :status, :applied_on, :resume_id,
                :created_at, :updated_at
            )
            ON CONFLICT(id) DO UPDATE SET
                company = excluded.company,
                company_address = excluded.company_address,
                position = excluded.position,
                type_of_work = excluded.type_of_work,
                job_id = excluded.job_id,
                found_at = excluded.found_at,
                link = excluded.link,
                description = excluded.description,
                person_contacted = excluded.person_contacted,
                notes = excluded.notes,
                status = excluded.status,
                applied_on = excluded.applied_on,
                resume_id = excluded.resume_id,
                updated_at = excluded.updated_at
            """,
            payload,
        )
    saved = get_application(application_id)
    assert saved is not None
    return saved


def delete_application(application_id: str) -> None:
    with connect() as connection:
        connection.execute("DELETE FROM jobs_applications WHERE id = ?", (application_id,))


def _status_row(row: sqlite3.Row) -> dict:
    item = dict(row)
    item["is_start"] = bool(item["is_start"])
    return item


def list_status_changes(application_id: str, newest_first: bool = True) -> list[dict]:
    order = "created_at DESC, rowid DESC" if newest_first else "changed_on, created_at, rowid"
    with connect() as connection:
        rows = connection.execute(
            f"""
            SELECT * FROM jobs_status_changes
            WHERE application_id = ?
            ORDER BY {order}
            """,
            (application_id,),
        ).fetchall()
    return [_status_row(row) for row in rows]


def add_status_change(application_id: str, status: str, changed_on: str, is_start: bool) -> dict:
    record = {
        "id": uuid.uuid4().hex,
        "application_id": application_id,
        "status": status,
        "changed_on": changed_on,
        "is_start": 1 if is_start else 0,
        "created_at": utc_now(),
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO jobs_status_changes (id, application_id, status, changed_on, is_start, created_at)
            VALUES (:id, :application_id, :status, :changed_on, :is_start, :created_at)
            """,
            record,
        )
    return {**record, "is_start": is_start}


def has_start_change(application_id: str) -> bool:
    with connect() as connection:
        row = connection.execute(
            "SELECT 1 FROM jobs_status_changes WHERE application_id = ? AND is_start = 1",
            (application_id,),
        ).fetchone()
    return row is not None


def move_start_change(application_id: str, changed_on: str) -> None:
    with connect() as connection:
        connection.execute(
            "UPDATE jobs_status_changes SET changed_on = ? WHERE application_id = ? AND is_start = 1",
            (changed_on, application_id),
        )


def _resume_row(row: sqlite3.Row) -> dict:
    item = dict(row)
    item["is_main"] = bool(item["is_main"])
    return item


def list_resumes() -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT jobs_resumes.*,
                   (SELECT COUNT(*) FROM jobs_applications
                    WHERE jobs_applications.resume_id = jobs_resumes.id) AS used_by
            FROM jobs_resumes
            ORDER BY uploaded_at DESC, rowid DESC
            """
        ).fetchall()
    return [_resume_row(row) for row in rows]


def get_resume(resume_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM jobs_resumes WHERE id = ?", (resume_id,)).fetchone()
    return _resume_row(row) if row else None


def insert_resume(record: dict, content: bytes) -> dict:
    (uploads_dir() / record["stored_name"]).write_bytes(content)
    with connect() as connection:
        has_main = connection.execute("SELECT 1 FROM jobs_resumes WHERE is_main = 1").fetchone()
        connection.execute(
            """
            INSERT INTO jobs_resumes (
                id, original_name, stored_name, content_type, size_bytes, is_main, uploaded_at
            ) VALUES (
                :id, :original_name, :stored_name, :content_type, :size_bytes, :is_main, :uploaded_at
            )
            """,
            {**record, "is_main": 0 if has_main else 1},
        )
    saved = get_resume(record["id"])
    assert saved is not None
    return saved


def set_main_resume(resume_id: str) -> None:
    with connect() as connection:
        connection.execute("UPDATE jobs_resumes SET is_main = 0")
        connection.execute("UPDATE jobs_resumes SET is_main = 1 WHERE id = ?", (resume_id,))


def applications_using_resume(resume_id: str) -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT id, company, position FROM jobs_applications
            WHERE resume_id = ?
            ORDER BY company COLLATE NOCASE, position COLLATE NOCASE
            """,
            (resume_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def delete_resume(resume_id: str) -> None:
    record = get_resume(resume_id)
    if record is None:
        return
    path = uploads_dir() / record["stored_name"]
    if path.exists():
        path.unlink()
    with connect() as connection:
        connection.execute("DELETE FROM jobs_resumes WHERE id = ?", (resume_id,))


def unlink_resume(resume_id: str) -> None:
    with connect() as connection:
        connection.execute(
            "UPDATE jobs_applications SET resume_id = NULL WHERE resume_id = ?",
            (resume_id,),
        )


def clear_run_resume_text(run_id: str) -> None:
    with connect() as connection:
        connection.execute("UPDATE agent_runs SET resume_text = NULL WHERE id = ?", (run_id,))


def delete_agent_item(item_id: str) -> None:
    with connect() as connection:
        connection.execute("DELETE FROM agent_items WHERE id = ?", (item_id,))


def clear_applied_resume_text(application_id: str) -> None:
    with connect() as connection:
        connection.execute(
            "UPDATE jobs_applied_copies SET resume_text = '' WHERE application_id = ?",
            (application_id,),
        )


_ACTIVITY_FIELDS = ("company", "company_address", "person_contacted", "type_of_work", "result")


def list_activities() -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM jobs_activities ORDER BY activity_on, created_at, rowid"
        ).fetchall()
    return [dict(row) for row in rows]


def get_activity(activity_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM jobs_activities WHERE id = ?", (activity_id,)).fetchone()
    return row_to_dict(row)


def save_activity(record: dict) -> dict:
    now = utc_now()
    activity_id = record.get("id") or uuid.uuid4().hex
    existing = get_activity(activity_id)
    payload = {
        "id": activity_id,
        "activity_on": record["activity_on"],
        **{field: _optional_text(record.get(field)) for field in _ACTIVITY_FIELDS},
        "created_at": existing["created_at"] if existing else now,
        "updated_at": now,
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO jobs_activities (
                id, activity_on, company, company_address, person_contacted, type_of_work, result,
                created_at, updated_at
            ) VALUES (
                :id, :activity_on, :company, :company_address, :person_contacted, :type_of_work, :result,
                :created_at, :updated_at
            )
            ON CONFLICT(id) DO UPDATE SET
                activity_on = excluded.activity_on,
                company = excluded.company,
                company_address = excluded.company_address,
                person_contacted = excluded.person_contacted,
                type_of_work = excluded.type_of_work,
                result = excluded.result,
                updated_at = excluded.updated_at
            """,
            payload,
        )
    saved = get_activity(activity_id)
    assert saved is not None
    return saved


def delete_activity(activity_id: str) -> bool:
    with connect() as connection:
        cursor = connection.execute("DELETE FROM jobs_activities WHERE id = ?", (activity_id,))
    return cursor.rowcount > 0


def get_certification() -> dict:
    with connect() as connection:
        row = connection.execute("SELECT * FROM jobs_certification WHERE id = 1").fetchone()
    if row is None:
        return {"enabled": False, "first_on": None, "updated_at": None}
    item = dict(row)
    item["enabled"] = bool(item["enabled"])
    item.pop("id", None)
    return item


def save_certification(enabled: bool, first_on: str | None) -> dict:
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO jobs_certification (id, enabled, first_on, updated_at)
            VALUES (1, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                enabled = excluded.enabled,
                first_on = excluded.first_on,
                updated_at = excluded.updated_at
            """,
            (1 if enabled else 0, first_on, utc_now()),
        )
    return get_certification()


def list_certification_events() -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT jobs_certification_events.event_id, jobs_certification_events.occurs_on,
                   calendar_events.starts_at_utc
            FROM jobs_certification_events
            JOIN calendar_events ON calendar_events.id = jobs_certification_events.event_id
            ORDER BY calendar_events.starts_at_utc
            """
        ).fetchall()
    return [dict(row) for row in rows]


def add_certification_event(event_id: str, occurs_on: str) -> None:
    with connect() as connection:
        connection.execute(
            "INSERT INTO jobs_certification_events (event_id, occurs_on) VALUES (?, ?)",
            (event_id, occurs_on),
        )


def is_certification_event(event_id: str) -> bool:
    with connect() as connection:
        row = connection.execute(
            "SELECT 1 FROM jobs_certification_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()
    return row is not None


AGENT_RESEARCH_KINDS = (
    "people_known",
    "referral_request",
    "comparison",
    "cover_letter",
    "research",
    "interview_reports",
    "recruiter",
)
FIT_KINDS = ("fit_skills", "fit_experience", "fit_goals")


def _agent_run_row(row: sqlite3.Row) -> dict:
    item = dict(row)
    item["result"] = json.loads(item["result"]) if item["result"] else None
    item["incomplete"] = json.loads(item["incomplete"] or "[]")
    item["cancel_requested"] = bool(item["cancel_requested"])
    return item


def create_agent_run(record: dict) -> dict:
    payload = {
        "id": uuid.uuid4().hex,
        "application_id": None,
        "input_link": None,
        "input_text": None,
        "resume_id": None,
        "resume_name": None,
        "resume_text": None,
        "state": "running",
        "started_at": utc_now(),
        **record,
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO agent_runs (
                id, application_id, kind, state, input_link, input_text,
                resume_id, resume_name, resume_text, started_at
            ) VALUES (
                :id, :application_id, :kind, :state, :input_link, :input_text,
                :resume_id, :resume_name, :resume_text, :started_at
            )
            """,
            payload,
        )
    saved = get_agent_run(payload["id"])
    assert saved is not None
    return saved


def get_agent_run(run_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM agent_runs WHERE id = ?", (run_id,)).fetchone()
    return _agent_run_row(row) if row else None


_AGENT_RUN_COLUMNS = {
    "application_id",
    "state",
    "input_text",
    "result",
    "incomplete",
    "searches_used",
    "cancel_requested",
    "error",
    "ended_at",
    "research_mode",
    "agent_failure",
    "finish_reason",
    "actions_used",
}


def update_agent_run(run_id: str, **fields: object) -> dict:
    values = {}
    for key, value in fields.items():
        if key not in _AGENT_RUN_COLUMNS:
            raise ValueError(f"Unknown run field {key}")
        if key in {"result", "incomplete"}:
            value = json.dumps(value) if value is not None else None
        if key == "cancel_requested":
            value = 1 if value else 0
        values[key] = value
    if values:
        assignments = ", ".join(f"{key} = :{key}" for key in values)
        with connect() as connection:
            connection.execute(
                f"UPDATE agent_runs SET {assignments} WHERE id = :run_id",
                {**values, "run_id": run_id},
            )
    saved = get_agent_run(run_id)
    assert saved is not None
    return saved


def list_agent_runs(application_id: str) -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM agent_runs WHERE application_id = ? ORDER BY started_at DESC, rowid DESC",
            (application_id,),
        ).fetchall()
    return [_agent_run_row(row) for row in rows]


def list_finished_research_runs() -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT * FROM agent_runs
            WHERE kind = 'research' AND state = 'finished'
            ORDER BY ended_at DESC, rowid DESC
            """
        ).fetchall()
    return [_agent_run_row(row) for row in rows]


def running_agent_run(application_id: str, kind: str | None = None) -> dict | None:
    query = "SELECT * FROM agent_runs WHERE application_id = ? AND state = 'running'"
    params: list[object] = [application_id]
    if kind:
        query += " AND kind = ?"
        params.append(kind)
    with connect() as connection:
        row = connection.execute(query + " ORDER BY started_at DESC LIMIT 1", params).fetchone()
    return _agent_run_row(row) if row else None


def fail_running_agent_runs(message: str) -> int:
    with connect() as connection:
        cursor = connection.execute(
            "UPDATE agent_runs SET state = 'failed', error = ?, ended_at = ? WHERE state = 'running'",
            (message, utc_now()),
        )
    return cursor.rowcount


def add_agent_step(
    run_id: str,
    at: str,
    kind: str,
    detail: str,
    section: str | None = None,
    link: str | None = None,
    action: str | None = None,
    input: str | None = None,
    reason: str | None = None,
    outcome: str | None = None,
) -> dict:
    with connect() as connection:
        cursor = connection.execute(
            """
            INSERT INTO agent_run_steps (run_id, at, kind, section, detail, link, action, input, reason, outcome)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (run_id, at, kind, section, detail, link, action, input, reason, outcome),
        )
    return {
        "id": cursor.lastrowid,
        "run_id": run_id,
        "at": at,
        "kind": kind,
        "section": section,
        "detail": detail,
        "link": link,
        "action": action,
        "input": input,
        "reason": reason,
        "outcome": outcome,
    }


def list_agent_steps(run_id: str) -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM agent_run_steps WHERE run_id = ? ORDER BY id",
            (run_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def _agent_item_row(row: sqlite3.Row) -> dict:
    item = dict(row)
    item["payload"] = json.loads(item["payload"] or "{}")
    item["edited"] = bool(item["edited"])
    return item


def insert_agent_item(record: dict) -> dict:
    payload = {
        "id": uuid.uuid4().hex,
        "state": "waiting",
        "text": None,
        "person_id": None,
        "person_name": None,
        "resume_id": None,
        "resume_name": None,
        "check_message": None,
        "sort_order": 0,
        "created_at": utc_now(),
        **record,
    }
    payload["payload"] = json.dumps(record.get("payload") or {})
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO agent_items (
                id, application_id, run_id, kind, state, payload, text, person_id, person_name,
                resume_id, resume_name, check_message, sort_order, created_at
            ) VALUES (
                :id, :application_id, :run_id, :kind, :state, :payload, :text, :person_id, :person_name,
                :resume_id, :resume_name, :check_message, :sort_order, :created_at
            )
            """,
            payload,
        )
    saved = get_agent_item(payload["id"])
    assert saved is not None
    return saved


def get_agent_item(item_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM agent_items WHERE id = ?", (item_id,)).fetchone()
    return _agent_item_row(row) if row else None


def list_company_research_items() -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT * FROM agent_items
            WHERE kind IN ('research', 'people_known')
            ORDER BY created_at, rowid
            """
        ).fetchall()
    return [_agent_item_row(row) for row in rows]


def list_agent_items(application_id: str, include_discarded: bool = False) -> list[dict]:
    query = "SELECT * FROM agent_items WHERE application_id = ?"
    if not include_discarded:
        query += " AND state != 'discarded'"
    with connect() as connection:
        rows = connection.execute(
            query + " ORDER BY sort_order, created_at, rowid",
            (application_id,),
        ).fetchall()
    return [_agent_item_row(row) for row in rows]


def update_agent_item(item_id: str, **fields: object) -> dict:
    allowed = {"state", "text", "edited", "decided_at", "payload"}
    values = {}
    for key, value in fields.items():
        if key not in allowed:
            raise ValueError(f"Unknown item field {key}")
        if key == "edited":
            values[key] = 1 if value else 0
        elif key == "payload":
            values[key] = json.dumps(value or {})
        else:
            values[key] = value
    assignments = ", ".join(f"{key} = :{key}" for key in values)
    with connect() as connection:
        connection.execute(
            f"UPDATE agent_items SET {assignments} WHERE id = :item_id",
            {**values, "item_id": item_id},
        )
    saved = get_agent_item(item_id)
    assert saved is not None
    return saved


def delete_open_agent_items(application_id: str, kinds: tuple[str, ...]) -> int:
    marks = ", ".join("?" for _ in kinds)
    with connect() as connection:
        cursor = connection.execute(
            f"""
            DELETE FROM agent_items
            WHERE application_id = ? AND kind IN ({marks}) AND state IN ('waiting', 'check_failed')
            """,
            (application_id, *kinds),
        )
    return cursor.rowcount


def _question_row(row: sqlite3.Row) -> dict:
    item = dict(row)
    item["given_to"] = json.loads(item["given_to"] or "[]")
    return item


def insert_agent_question(record: dict) -> dict:
    payload = {
        "id": uuid.uuid4().hex,
        "reason": None,
        "state": "waiting",
        "answer": None,
        "asked_at": utc_now(),
        "answered_at": None,
        "given_to": "[]",
        **record,
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO agent_questions (
                id, application_id, run_id, question, reason, state, answer, asked_at, answered_at, given_to
            ) VALUES (
                :id, :application_id, :run_id, :question, :reason, :state, :answer, :asked_at, :answered_at, :given_to
            )
            """,
            payload,
        )
    saved = get_agent_question(payload["id"])
    assert saved is not None
    return saved


def get_agent_question(question_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM agent_questions WHERE id = ?", (question_id,)).fetchone()
    return _question_row(row) if row else None


def list_agent_questions(application_id: str, states: tuple[str, ...] = ("waiting", "answered")) -> list[dict]:
    placeholders = ", ".join("?" for _ in states)
    with connect() as connection:
        rows = connection.execute(
            f"""
            SELECT * FROM agent_questions
            WHERE application_id = ? AND state IN ({placeholders})
            ORDER BY asked_at DESC, rowid DESC
            """,
            (application_id, *states),
        ).fetchall()
    return [_question_row(row) for row in rows]


def update_agent_question(question_id: str, **fields: object) -> dict:
    allowed = {"state", "answer", "answered_at", "given_to"}
    values = {}
    for key, value in fields.items():
        if key not in allowed:
            raise ValueError(f"Unknown question field {key}")
        if key == "given_to":
            value = json.dumps(value)
        values[key] = value
    if values:
        assignments = ", ".join(f"{key} = :{key}" for key in values)
        with connect() as connection:
            connection.execute(
                f"UPDATE agent_questions SET {assignments} WHERE id = :question_id",
                {**values, "question_id": question_id},
            )
    saved = get_agent_question(question_id)
    assert saved is not None
    return saved


def count_waiting_agent_items(application_id: str, kinds: tuple[str, ...] = AGENT_RESEARCH_KINDS) -> int:
    marks = ", ".join("?" for _ in kinds)
    with connect() as connection:
        row = connection.execute(
            f"""
            SELECT COUNT(*) FROM agent_items
            WHERE application_id = ? AND kind IN ({marks}) AND state = 'waiting'
            """,
            (application_id, *kinds),
        ).fetchone()
    return int(row[0])


def insert_agent_suggestion(record: dict) -> dict | None:
    payload = {
        "id": uuid.uuid4().hex,
        "proposed_on": None,
        "note": None,
        "state": "waiting",
        "created_at": utc_now(),
        **record,
    }
    with connect() as connection:
        cursor = connection.execute(
            """
            INSERT OR IGNORE INTO agent_suggestions (
                id, application_id, status_change_id, kind, proposed_on, note, state, created_at
            ) VALUES (
                :id, :application_id, :status_change_id, :kind, :proposed_on, :note, :state, :created_at
            )
            """,
            payload,
        )
    if cursor.rowcount == 0:
        return None
    return get_agent_suggestion(payload["id"])


def get_agent_suggestion(suggestion_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM agent_suggestions WHERE id = ?",
            (suggestion_id,),
        ).fetchone()
    return row_to_dict(row)


def list_agent_suggestions(application_id: str, state: str | None = "waiting") -> list[dict]:
    query = "SELECT * FROM agent_suggestions WHERE application_id = ?"
    params: list[object] = [application_id]
    if state:
        query += " AND state = ?"
        params.append(state)
    with connect() as connection:
        rows = connection.execute(query + " ORDER BY created_at, rowid", params).fetchall()
    return [dict(row) for row in rows]


def update_agent_suggestion(suggestion_id: str, **fields: object) -> dict:
    allowed = {"state", "proposed_on", "event_id", "decided_at"}
    for key in fields:
        if key not in allowed:
            raise ValueError(f"Unknown suggestion field {key}")
    assignments = ", ".join(f"{key} = :{key}" for key in fields)
    with connect() as connection:
        connection.execute(
            f"UPDATE agent_suggestions SET {assignments} WHERE id = :suggestion_id",
            {**fields, "suggestion_id": suggestion_id},
        )
    saved = get_agent_suggestion(suggestion_id)
    assert saved is not None
    return saved


def get_fit_score(application_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM jobs_fit_scores WHERE application_id = ?",
            (application_id,),
        ).fetchone()
    if row is None:
        return None
    saved = dict(row)
    saved["partial"] = bool(saved["partial"])
    return saved


def save_fit_score(record: dict) -> dict:
    payload = {
        "id": uuid.uuid4().hex,
        "career_goals_used": None,
        "profile_note": None,
        "created_at": utc_now(),
        **record,
        "partial": 1 if record.get("partial") else 0,
    }
    with connect() as connection:
        connection.execute("DELETE FROM jobs_fit_scores WHERE application_id = ?", (payload["application_id"],))
        connection.execute(
            """
            INSERT INTO jobs_fit_scores (
                id, application_id, run_id, partial, career_goals_used, profile_note, created_at
            ) VALUES (
                :id, :application_id, :run_id, :partial, :career_goals_used, :profile_note, :created_at
            )
            """,
            payload,
        )
    saved = get_fit_score(payload["application_id"])
    assert saved is not None
    return saved


def update_fit_score_note(application_id: str, profile_note: str | None) -> None:
    with connect() as connection:
        connection.execute(
            "UPDATE jobs_fit_scores SET profile_note = ? WHERE application_id = ?",
            (profile_note, application_id),
        )


def get_fit_checks(application_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM jobs_fit_checks WHERE application_id = ?",
            (application_id,),
        ).fetchone()
    return dict(row) if row else None


def save_fit_checks(application_id: str, checks: dict) -> dict:
    payload = {
        "application_id": application_id,
        "location_result": checks["location_result"],
        "location_quote": checks.get("location_quote") or "",
        "remote_result": checks["remote_result"],
        "remote_quote": checks.get("remote_quote") or "",
        "authorization_result": checks["authorization_result"],
        "authorization_quote": checks.get("authorization_quote") or "",
    }
    with connect() as connection:
        connection.execute("DELETE FROM jobs_fit_checks WHERE application_id = ?", (application_id,))
        connection.execute(
            """
            INSERT INTO jobs_fit_checks (
                application_id, location_result, location_quote, remote_result, remote_quote,
                authorization_result, authorization_quote
            ) VALUES (
                :application_id, :location_result, :location_quote, :remote_result, :remote_quote,
                :authorization_result, :authorization_quote
            )
            """,
            payload,
        )
    saved = get_fit_checks(application_id)
    assert saved is not None
    return saved


def get_applied_copy(application_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM jobs_applied_copies WHERE application_id = ?",
            (application_id,),
        ).fetchone()
    return dict(row) if row else None


def insert_applied_copy(record: dict) -> dict | None:
    existing = get_applied_copy(record["application_id"])
    if existing:
        return None
    payload = {
        "posting_text": "",
        "resume_text": "",
        "letter_text": "",
        "created_at": utc_now(),
        **record,
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT OR IGNORE INTO jobs_applied_copies (
                application_id, applied_on, posting_text, resume_text, letter_text, created_at
            ) VALUES (
                :application_id, :applied_on, :posting_text, :resume_text, :letter_text, :created_at
            )
            """,
            payload,
        )
    return get_applied_copy(record["application_id"])


def list_followup_suggestions(application_id: str, state: str | None = None) -> list[dict]:
    query = "SELECT * FROM jobs_followup_suggestions WHERE application_id = ?"
    params: list[object] = [application_id]
    if state:
        query += " AND state = ?"
        params.append(state)
    with connect() as connection:
        rows = connection.execute(query + " ORDER BY created_at, rowid", params).fetchall()
    return [dict(row) for row in rows]


def get_followup_suggestion(suggestion_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM jobs_followup_suggestions WHERE id = ?",
            (suggestion_id,),
        ).fetchone()
    return dict(row) if row else None


def insert_followup_suggestion(record: dict) -> dict:
    payload = {
        "id": uuid.uuid4().hex,
        "state": "waiting",
        "event_id": None,
        "created_at": utc_now(),
        "decided_at": None,
        **record,
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO jobs_followup_suggestions (
                id, application_id, sequence, proposed_on, state, event_id, created_at, decided_at
            ) VALUES (
                :id, :application_id, :sequence, :proposed_on, :state, :event_id, :created_at, :decided_at
            )
            """,
            payload,
        )
    saved = get_followup_suggestion(payload["id"])
    assert saved is not None
    return saved


def get_app_setting(key: str) -> str | None:
    with connect() as connection:
        row = connection.execute("SELECT value FROM app_settings WHERE key = ?", (key,)).fetchone()
    return None if row is None else str(row["value"])


def save_app_setting(key: str, value: str) -> None:
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO app_settings (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )


def get_search_cache(provider: str, query: str, kind: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            """
            SELECT results_json, saved_at FROM search_cache
            WHERE provider = ? AND query = ? AND kind = ?
            """,
            (provider, query, kind),
        ).fetchone()
    if row is None:
        return None
    return {"results_json": row["results_json"], "saved_at": row["saved_at"]}


def save_search_cache(provider: str, query: str, kind: str, results_json: str, saved_at: str) -> None:
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO search_cache (provider, query, kind, results_json, saved_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(provider, query, kind) DO UPDATE SET
                results_json = excluded.results_json,
                saved_at = excluded.saved_at
            """,
            (provider, query, kind, results_json, saved_at),
        )


def update_followup_suggestion(suggestion_id: str, **fields: object) -> dict:
    allowed = {"state", "proposed_on", "event_id", "decided_at"}
    for key in fields:
        if key not in allowed:
            raise ValueError(f"Unknown follow-up field {key}")
    assignments = ", ".join(f"{key} = :{key}" for key in fields)
    with connect() as connection:
        connection.execute(
            f"UPDATE jobs_followup_suggestions SET {assignments} WHERE id = :suggestion_id",
            {**fields, "suggestion_id": suggestion_id},
        )
    saved = get_followup_suggestion(suggestion_id)
    assert saved is not None
    return saved
