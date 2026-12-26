from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, HTTPException

from backend.app import db
from backend.app.emailer import send_to_saved_email
from backend.app.models import (
    EventIn,
    EventListOut,
    EventOut,
    FailedReminderListOut,
)
from backend.app.reminder_job import list_failed_reminders, sync_reminders

router = APIRouter()


def _gate() -> None:
    try:
        db.require_profile()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


def _clean(value: str | None) -> str | None:
    cleaned = (value or "").strip()
    return cleaned or None


def local_parts(starts_at_utc: str, time_zone: str) -> tuple[str, str]:
    instant = datetime.fromisoformat(starts_at_utc)
    if instant.tzinfo is None:
        instant = instant.replace(tzinfo=timezone.utc)
    local = instant.astimezone(ZoneInfo(time_zone))
    return local.strftime("%Y-%m-%d"), local.strftime("%H:%M")


def to_utc(date_value: str, time_value: str, time_zone: str) -> str:
    try:
        zone = ZoneInfo(time_zone)
    except ZoneInfoNotFoundError as exc:
        raise ValueError("Time zone is not valid") from exc
    try:
        local = datetime.strptime(f"{date_value} {time_value}", "%Y-%m-%d %H:%M").replace(
            tzinfo=zone
        )
    except ValueError as exc:
        raise ValueError("Date and time must use YYYY-MM-DD and HH:MM") from exc
    return local.astimezone(timezone.utc).replace(microsecond=0).isoformat()


def event_out(event: dict) -> dict:
    date_value, time_value = local_parts(event["starts_at_utc"], event["time_zone"])
    return {
        **event,
        "date": date_value,
        "time": time_value,
        "reminders": event.get("reminders") or [],
    }


def validated_event(payload: EventIn) -> dict:
    event_type = payload.event_type.strip().lower()
    if event_type not in db.EVENT_TYPES:
        raise ValueError("Event type must be reminder, call, interview, or other")
    title = payload.title.strip()
    if not title:
        raise ValueError("Title is required")
    time_zone = payload.time_zone.strip()
    if not payload.date.strip() or not payload.time.strip() or not time_zone:
        raise ValueError("Date, time, and time zone are required")
    record = {
        "event_type": event_type,
        "title": title,
        "starts_at_utc": to_utc(payload.date.strip(), payload.time.strip(), time_zone),
        "time_zone": time_zone,
        "notes": _clean(payload.notes),
        "contact_name": _clean(payload.contact_name),
        "contact_phone_or_link": _clean(payload.contact_phone_or_link),
        "company": _clean(payload.company),
        "role": _clean(payload.role),
        "interviewer": _clean(payload.interviewer),
        "location_or_link": _clean(payload.location_or_link),
    }
    if event_type == "call":
        if not record["contact_name"] or not record["contact_phone_or_link"]:
            raise ValueError("A call needs a contact name and a phone number or link")
    if event_type == "interview":
        if not all(
            [
                record["company"],
                record["role"],
                record["interviewer"],
                record["location_or_link"],
            ]
        ):
            raise ValueError(
                "An interview needs a company, role, interviewer, and location or link"
            )
    return record


@router.get("/events", response_model=EventListOut)
def read_events() -> dict:
    _gate()
    return {"events": [event_out(event) for event in db.list_events()]}


@router.post("/events", response_model=EventOut)
def create_event(payload: EventIn) -> dict:
    _gate()
    try:
        saved = db.save_event(validated_event(payload))
        sync_reminders(saved, payload.reminders)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    saved = db.get_event(saved["id"])
    assert saved is not None
    return event_out(saved)


@router.put("/events/{event_id}", response_model=EventOut)
def update_event(event_id: str, payload: EventIn) -> dict:
    _gate()
    existing = db.get_event(event_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Event not found")
    try:
        record = validated_event(payload)
        from backend.app.api.people import reject_past_follow_up_date, sync_follow_up_from_event

        reject_past_follow_up_date(event_id, payload.date.strip())
        record["id"] = event_id
        saved = db.save_event(record)
        sync_reminders(saved, payload.reminders, previous_start=existing["starts_at_utc"])
        sync_follow_up_from_event(saved)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    updated = db.get_event(event_id)
    assert updated is not None
    return event_out(updated)


@router.delete("/events/{event_id}")
def remove_event(event_id: str) -> dict:
    _gate()
    if db.get_event(event_id) is None:
        raise HTTPException(status_code=404, detail="Event not found")
    from backend.app.api.people import close_follow_up_for_event

    close_follow_up_for_event(event_id)
    db.delete_event(event_id)
    return {"ok": True}


@router.post("/email/test")
def send_test_email() -> dict:
    _gate()
    try:
        recipient = send_to_saved_email(
            "LaidOff Helper test email",
            "This is a test email from LaidOff Helper.",
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return {"ok": True, "to": recipient}


@router.get("/reminders/failed", response_model=FailedReminderListOut)
def read_failed_reminders() -> dict:
    _gate()
    return {"reminders": list_failed_reminders()}
