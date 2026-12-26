from __future__ import annotations

import os
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from backend.app import db
from backend.app.api.events import local_parts, to_utc
from backend.app.models import ContactIn, FollowUpCreateIn, FollowUpMoveIn, PersonIn
from backend.app.reminder_job import sync_reminders

router = APIRouter()

HOW_CHOICES = {
    "Email",
    "Phone call",
    "Text",
    "LinkedIn",
    "In person",
    "Video call",
    "Other",
}
RESULT_CHOICES = {
    "No reply yet",
    "Replied",
    "Meeting scheduled",
    "Referred me",
    "Not able to help",
    "Other",
}
QUICK_CHOICES = {"3_days": 3, "1_week": 7, "2_weeks": 14}
TABS = {"all", "today", "overdue", "not_contacted"}


def local_today() -> date:
    return date.fromisoformat(db.local_today())


def local_time_zone() -> str:
    tzinfo = datetime_tzinfo()
    key = getattr(tzinfo, "key", None)
    if isinstance(key, str) and _valid_zone(key):
        return key
    localtime = Path("/etc/localtime")
    if localtime.exists():
        resolved = str(localtime.resolve())
        marker = "/zoneinfo/"
        if marker in resolved:
            zone = resolved.split(marker, 1)[1]
            if _valid_zone(zone):
                return zone
    env_zone = os.environ.get("TZ")
    if env_zone and _valid_zone(env_zone):
        return env_zone
    return "UTC"


def datetime_tzinfo():
    from datetime import datetime

    return datetime.now().astimezone().tzinfo


def _valid_zone(value: str) -> bool:
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError):
        return False
    return True


def _gate() -> None:
    try:
        db.require_profile()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


def _day(value: str | None, label: str) -> date:
    try:
        return date.fromisoformat((value or "").strip())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"{label} must use YYYY-MM-DD") from exc


def _person_out(person: dict) -> dict:
    contacts = db.list_contacts(person["id"])
    latest = contacts[0] if contacts else None
    follow_up = db.open_follow_up(person["id"])
    return {
        **person,
        "last_contacted": latest["contacted_on"] if latest else None,
        "how": latest["how"] if latest else None,
        "result": latest["result"] if latest else None,
        "next_follow_up": follow_up["follow_up_on"] if follow_up else None,
    }


def _validated_person(payload: PersonIn, exclude_id: str | None = None) -> dict:
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Name is required")
    conflict = db.person_conflict(payload.email, payload.phone, exclude_id)
    if conflict == "email":
        raise HTTPException(status_code=409, detail="That email already exists.")
    if conflict == "phone":
        raise HTTPException(status_code=409, detail="That phone already exists.")
    return {
        "name": name,
        "email": payload.email,
        "phone": payload.phone,
        "company": payload.company,
        "how_known": payload.how_known,
        "notes": payload.notes,
    }


def _create_follow_up_event(person: dict, follow_up_on: str) -> dict:
    time_zone = local_time_zone()
    saved = db.save_event(
        {
            "event_type": "reminder",
            "title": f"Follow up: {person['name']}",
            "starts_at_utc": to_utc(follow_up_on, "09:00", time_zone),
            "time_zone": time_zone,
            "notes": None,
            "contact_name": person["name"],
            "contact_phone_or_link": person.get("phone"),
            "company": person.get("company"),
            "role": None,
            "interviewer": None,
            "location_or_link": person.get("email"),
        }
    )
    sync_reminders(saved, ["1_hour"])
    refreshed = db.get_event(saved["id"])
    assert refreshed is not None
    return refreshed


def _close_follow_up(follow_up: dict, status: str) -> None:
    event_id = follow_up.get("event_id")
    db.save_follow_up({**follow_up, "status": status, "event_id": None})
    if event_id:
        db.delete_event(event_id)


def _move_follow_up_event(follow_up: dict, follow_up_on: str) -> dict:
    event = db.get_event(follow_up["event_id"]) if follow_up.get("event_id") else None
    if event is None:
        person = db.get_person(follow_up["person_id"])
        assert person is not None
        event = _create_follow_up_event(person, follow_up_on)
        return db.save_follow_up({**follow_up, "follow_up_on": follow_up_on, "event_id": event["id"]})
    _date, time_value = local_parts(event["starts_at_utc"], event["time_zone"])
    updated = db.save_event(
        {
            **event,
            "starts_at_utc": to_utc(follow_up_on, time_value, event["time_zone"]),
        }
    )
    offsets = [item["offset"] for item in event.get("reminders") or []]
    sync_reminders(updated, offsets, previous_start=event["starts_at_utc"])
    return db.save_follow_up({**follow_up, "follow_up_on": follow_up_on, "event_id": event["id"]})


def _follow_up_date(payload: ContactIn, contacted_on: date) -> str:
    if payload.follow_up_on:
        follow_up_on = _day(payload.follow_up_on, "Follow-up date")
    elif payload.follow_up_choice:
        days = QUICK_CHOICES.get(payload.follow_up_choice)
        if days is None:
            raise HTTPException(status_code=400, detail="Follow-up choice is not valid")
        follow_up_on = contacted_on + timedelta(days=days)
    else:
        raise HTTPException(status_code=400, detail="A follow-up date is required")
    if follow_up_on < local_today():
        raise HTTPException(status_code=400, detail="The follow-up date must be today or later")
    return follow_up_on.isoformat()


def _validated_contact(payload: ContactIn, *, creating: bool) -> tuple[str, str, str, str | None, bool]:
    contacted_on = local_today() if creating and not payload.contacted_on else _day(
        payload.contacted_on, "Contact date"
    )
    if contacted_on > local_today():
        raise HTTPException(status_code=400, detail="The contact date cannot be in the future")
    how = payload.how.strip()
    result = payload.result.strip()
    if how not in HOW_CHOICES or result not in RESULT_CHOICES:
        raise HTTPException(status_code=400, detail="How and Result are required")
    return contacted_on.isoformat(), how, result, payload.notes, bool(payload.follow_up)


@router.get("/people")
def list_people(search: str = "", tab: str = "all", sort: str = "follow_up") -> dict:
    _gate()
    if tab not in TABS:
        raise HTTPException(status_code=400, detail="Tab is not valid")
    today = local_today().isoformat()
    needle = search.strip().casefold()
    people = [_person_out(person) for person in db.list_people()]
    if needle:
        people = [
            person
            for person in people
            if needle in person["name"].casefold()
            or needle in (person.get("company") or "").casefold()
        ]
    if tab == "today":
        people = [person for person in people if person["next_follow_up"] == today]
    elif tab == "overdue":
        people = [
            person
            for person in people
            if person["next_follow_up"] and person["next_follow_up"] < today
        ]
    elif tab == "not_contacted":
        people = [person for person in people if not person["last_contacted"]]
    if sort == "follow_up":
        people.sort(
            key=lambda person: (
                person["next_follow_up"] is None,
                person["next_follow_up"] or "",
                person["name"].casefold(),
            )
        )
    return {"people": people}


@router.post("/people")
def create_person(payload: PersonIn) -> dict:
    _gate()
    saved = db.save_person(_validated_person(payload))
    return _person_out(saved)


@router.get("/people/{person_id}")
def read_person(person_id: str) -> dict:
    _gate()
    person = db.get_person(person_id)
    if person is None:
        raise HTTPException(status_code=404, detail="Person not found")
    return {
        **_person_out(person),
        "contacts": db.list_contacts(person_id),
        "follow_up": db.open_follow_up(person_id),
    }


@router.put("/people/{person_id}")
def update_person(person_id: str, payload: PersonIn) -> dict:
    _gate()
    existing = db.get_person(person_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Person not found")
    saved = db.save_person({"id": person_id, **_validated_person(payload, person_id)})
    follow_up = db.open_follow_up(person_id)
    if follow_up and follow_up.get("event_id"):
        event = db.get_event(follow_up["event_id"])
        if event is not None:
            db.save_event({**event, "title": f"Follow up: {saved['name']}", "contact_name": saved["name"]})
    return _person_out(saved)


@router.delete("/people/{person_id}")
def remove_person(person_id: str) -> dict:
    _gate()
    if not db.delete_person(person_id):
        raise HTTPException(status_code=404, detail="Person not found")
    return {"ok": True}


@router.post("/people/{person_id}/contacts")
def create_contact(person_id: str, payload: ContactIn) -> dict:
    _gate()
    person = db.get_person(person_id)
    if person is None:
        raise HTTPException(status_code=404, detail="Person not found")
    contacted_on, how, result, notes, follow_up_requested = _validated_contact(payload, creating=True)
    follow_up_on = None
    if follow_up_requested:
        follow_up_on = _follow_up_date(payload, date.fromisoformat(contacted_on))
    open_item = db.open_follow_up(person_id)
    if open_item is not None:
        _close_follow_up(open_item, "closed")
    contact = db.save_contact(
        {
            "person_id": person_id,
            "contacted_on": contacted_on,
            "how": how,
            "result": result,
            "notes": notes,
            "follow_up_requested": follow_up_requested,
        }
    )
    follow_up = None
    if follow_up_requested and follow_up_on:
        event = _create_follow_up_event(person, follow_up_on)
        follow_up = db.save_follow_up(
            {
                "person_id": person_id,
                "contact_id": contact["id"],
                "follow_up_on": follow_up_on,
                "status": "open",
                "event_id": event["id"],
            }
        )
    return {"contact": contact, "follow_up": follow_up}


@router.put("/contacts/{contact_id}")
def update_contact(contact_id: str, payload: ContactIn) -> dict:
    _gate()
    existing = db.get_contact(contact_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    contacted_on, how, result, notes, follow_up_requested = _validated_contact(payload, creating=False)
    return db.save_contact(
        {
            **existing,
            "contacted_on": contacted_on,
            "how": how,
            "result": result,
            "notes": notes,
            "follow_up_requested": follow_up_requested,
        }
    )


@router.delete("/contacts/{contact_id}")
def remove_contact(contact_id: str) -> dict:
    _gate()
    if not db.delete_contact(contact_id):
        raise HTTPException(status_code=404, detail="Contact not found")
    return {"ok": True}


@router.post("/people/{person_id}/follow-ups", response_model=None)
def create_follow_up(person_id: str, payload: FollowUpCreateIn) -> dict | JSONResponse:
    _gate()
    person = db.get_person(person_id)
    if person is None:
        raise HTTPException(status_code=404, detail="Person not found")
    if payload.follow_up_on:
        follow_up_on = _day(payload.follow_up_on, "Follow-up date")
    elif payload.follow_up_choice:
        days = QUICK_CHOICES.get(payload.follow_up_choice)
        if days is None:
            raise HTTPException(status_code=400, detail="Follow-up choice is not valid")
        follow_up_on = local_today() + timedelta(days=days)
    else:
        raise HTTPException(status_code=400, detail="A follow-up date is required")
    if follow_up_on < local_today():
        raise HTTPException(status_code=400, detail="The follow-up date must be today or later")
    open_item = db.open_follow_up(person_id)
    if open_item is not None:
        return JSONResponse(
            status_code=409,
            content={
                "detail": f"{person['name']} already has an open follow-up on {open_item['follow_up_on']}.",
                "follow_up": open_item,
            },
        )
    event = _create_follow_up_event(person, follow_up_on.isoformat())
    return db.save_follow_up(
        {
            "person_id": person_id,
            "contact_id": None,
            "follow_up_on": follow_up_on.isoformat(),
            "status": "open",
            "event_id": event["id"],
        }
    )


@router.post("/follow-ups/{follow_up_id}/done")
def mark_follow_up_done(follow_up_id: str) -> dict:
    _gate()
    follow_up = db.get_follow_up(follow_up_id)
    if follow_up is None or follow_up["status"] != "open":
        raise HTTPException(status_code=404, detail="Follow-up not found")
    _close_follow_up(follow_up, "done")
    return {"ok": True}


@router.put("/follow-ups/{follow_up_id}")
def move_follow_up(follow_up_id: str, payload: FollowUpMoveIn) -> dict:
    _gate()
    follow_up = db.get_follow_up(follow_up_id)
    if follow_up is None or follow_up["status"] != "open":
        raise HTTPException(status_code=404, detail="Follow-up not found")
    follow_up_on = _day(payload.follow_up_on, "Follow-up date")
    if follow_up_on < local_today():
        raise HTTPException(status_code=400, detail="The follow-up date must be today or later")
    return _move_follow_up_event(follow_up, follow_up_on.isoformat())


def sync_follow_up_from_event(event: dict) -> None:
    follow_up = db.follow_up_for_event(event["id"])
    if follow_up is None or follow_up["status"] != "open":
        return
    event_date, _time = local_parts(event["starts_at_utc"], event["time_zone"])
    db.save_follow_up({**follow_up, "follow_up_on": event_date})


def reject_past_follow_up_date(event_id: str, event_date: str) -> None:
    follow_up = db.follow_up_for_event(event_id)
    if follow_up is None or follow_up["status"] != "open":
        return
    if date.fromisoformat(event_date) < local_today():
        raise HTTPException(status_code=400, detail="The follow-up date must be today or later")


def close_follow_up_for_event(event_id: str) -> None:
    follow_up = db.follow_up_for_event(event_id)
    if follow_up is None or follow_up["status"] != "open":
        return
    db.save_follow_up({**follow_up, "status": "done", "event_id": None})
