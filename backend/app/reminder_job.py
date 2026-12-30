from __future__ import annotations

from datetime import datetime, timedelta, timezone

from backend.app import db
from backend.app.current_user import require_current
from backend.app.emailer import reminder_message, saved_profile_email, send_to_saved_email

OFFSET_DELTAS = {
    "at_time": timedelta(0),
    "15_minutes": timedelta(minutes=15),
    "1_hour": timedelta(hours=1),
    "1_day": timedelta(days=1),
}


def parse_utc(value: str) -> datetime:
    instant = datetime.fromisoformat(value)
    if instant.tzinfo is None:
        instant = instant.replace(tzinfo=timezone.utc)
    return instant.astimezone(timezone.utc)


def send_at_for(starts_at_utc: str, offset: str) -> str:
    if offset not in OFFSET_DELTAS:
        raise ValueError("Reminder time is not valid")
    send_at = parse_utc(starts_at_utc) - OFFSET_DELTAS[offset]
    return send_at.replace(microsecond=0).isoformat()


def chosen_offsets(reminders: list[str] | None) -> list[str]:
    if reminders is None:
        return ["1_hour"]
    cleaned: list[str] = []
    for offset in reminders:
        if offset not in db.REMINDER_OFFSETS:
            raise ValueError("Reminder time is not valid")
        if offset not in cleaned:
            cleaned.append(offset)
    return cleaned


def sync_reminders(event: dict, reminders: list[str] | None, previous_start: str | None = None) -> None:
    offsets = chosen_offsets(reminders)
    start_changed = previous_start is not None and previous_start != event["starts_at_utc"]
    with db.connect() as connection:
        existing = connection.execute(
            "SELECT * FROM email_reminders WHERE event_id = ?",
            (event["id"],),
        ).fetchall()
        by_offset = {row["offset"]: dict(row) for row in existing}
        for offset, row in by_offset.items():
            if offset not in offsets:
                connection.execute(
                    "UPDATE email_reminders SET status = 'canceled' WHERE id = ?",
                    (row["id"],),
                )
        for offset in offsets:
            send_at = send_at_for(event["starts_at_utc"], offset)
            current = by_offset.get(offset)
            if current is None or current["status"] == "canceled":
                connection.execute(
                    """
                    INSERT INTO email_reminders (
                        id, event_id, offset, send_at_utc, status, sent_at
                    ) VALUES (?, ?, ?, ?, 'pending', NULL)
                    ON CONFLICT(event_id, offset) DO UPDATE SET
                        send_at_utc = excluded.send_at_utc,
                        status = 'pending',
                        sent_at = NULL
                    """,
                    (db.uuid.uuid4().hex, event["id"], offset, send_at),
                )
                continue
            status = current["status"]
            sent_at = current["sent_at"]
            if start_changed:
                status = "pending"
                sent_at = None
            connection.execute(
                """
                UPDATE email_reminders
                SET send_at_utc = ?, status = ?, sent_at = ?
                WHERE id = ?
                """,
                (send_at, status, sent_at, current["id"]),
            )


def list_failed_reminders() -> list[dict]:
    with db.connect() as connection:
        rows = connection.execute(
            """
            SELECT email_reminders.id, email_reminders.event_id, calendar_events.title,
                   email_reminders.offset, email_reminders.send_at_utc, email_reminders.status
            FROM email_reminders
            JOIN calendar_events ON calendar_events.id = email_reminders.event_id
            WHERE email_reminders.status = 'failed'
            ORDER BY email_reminders.send_at_utc
            """
        ).fetchall()
    return [dict(row) for row in rows]


def process_due_reminders(now: datetime | None = None) -> None:
    if require_current().is_demo:
        return
    current = now or datetime.now(timezone.utc)
    email = saved_profile_email()
    with db.connect() as connection:
        rows = connection.execute(
            """
            SELECT email_reminders.*, calendar_events.starts_at_utc, calendar_events.title,
                   calendar_events.time_zone, calendar_events.id AS calendar_event_id
            FROM email_reminders
            JOIN calendar_events ON calendar_events.id = email_reminders.event_id
            WHERE email_reminders.status IN ('pending', 'failed')
            """
        ).fetchall()
        due = [dict(row) for row in rows]

    for reminder in due:
        send_at = parse_utc(reminder["send_at_utc"])
        starts_at = parse_utc(reminder["starts_at_utc"])
        if send_at > current:
            continue
        if starts_at <= current:
            with db.connect() as connection:
                connection.execute(
                    "UPDATE email_reminders SET status = 'canceled' WHERE id = ? AND status != 'sent'",
                    (reminder["id"],),
                )
            continue
        if not email:
            continue
        event = db.get_event(reminder["event_id"])
        if event is None:
            continue
        subject, text = reminder_message(event)
        try:
            send_to_saved_email(subject, text)
        except Exception:
            with db.connect() as connection:
                connection.execute(
                    "UPDATE email_reminders SET status = 'failed' WHERE id = ? AND status != 'sent'",
                    (reminder["id"],),
                )
            continue
        with db.connect() as connection:
            connection.execute(
                """
                UPDATE email_reminders
                SET status = 'sent', sent_at = ?
                WHERE id = ? AND status != 'sent'
                """,
                (db.utc_now(), reminder["id"]),
            )
