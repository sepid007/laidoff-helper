from __future__ import annotations

from datetime import date

from backend.app import db

QUIET_DAYS = 10


def _day(value: str | None) -> date | None:
    if not value:
        return None
    return date.fromisoformat(value[:10])


def _today() -> date:
    return date.fromisoformat(db.local_today())


def followup_rows(application_id: str) -> list[dict]:
    old = [
        {**row, "source": "legacy"}
        for row in db.list_agent_suggestions(application_id, state=None)
        if row["kind"] == "follow_up"
    ]
    new = [{**row, "kind": "follow_up", "source": "followup"} for row in db.list_followup_suggestions(application_id)]
    return sorted(old + new, key=lambda row: (row.get("created_at") or "", row["id"]))


def summary_followups(application_id: str) -> list[dict]:
    rows = []
    for row in followup_rows(application_id):
        if row["state"] != "waiting":
            continue
        rows.append(
            {
                "id": row["id"],
                "application_id": row["application_id"],
                "status_change_id": row.get("status_change_id"),
                "kind": "follow_up",
                "proposed_on": row.get("proposed_on"),
                "note": row.get("note"),
                "state": row["state"],
                "event_id": row.get("event_id"),
                "created_at": row["created_at"],
                "decided_at": row.get("decided_at"),
            }
        )
    return rows


def maybe_create(application: dict) -> dict | None:
    if application.get("status") != "Applied":
        return None
    rows = followup_rows(application["id"])
    if any(row["state"] == "waiting" for row in rows):
        return None
    if len(rows) >= 2:
        return None
    changes = db.list_status_changes(application["id"])
    if not changes:
        return None
    latest = changes[0]
    if latest["status"] != "Applied":
        return None
    latest_day = _day(latest["changed_on"])
    today = _today()
    if latest_day is None:
        return None
    if not rows:
        if (today - latest_day).days < QUIET_DAYS:
            return None
        sequence = 1
    else:
        first = rows[0]
        if first["state"] not in {"approved", "dismissed"}:
            return None
        decided = _day(first.get("decided_at"))
        if decided is None:
            return None
        start = max(decided, latest_day)
        if (today - start).days < QUIET_DAYS:
            return None
        sequence = 2
    return db.insert_followup_suggestion(
        {
            "application_id": application["id"],
            "sequence": sequence,
            "proposed_on": today.isoformat(),
        }
    )
