from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from collections.abc import Callable

from backend.app import db

Sender = Callable[[str, str, str], None]

MYEDD_URL = "https://myedd.edd.ca.gov/"

_sender: Sender | None = None


def set_sender(sender: Sender | None) -> None:
    global _sender
    _sender = sender


def saved_profile_email() -> str | None:
    profile = db.get_profile()
    email = ((profile or {}).get("email") or "").strip()
    return email or None


def send_email(to_address: str, subject: str, text: str) -> None:
    if _sender is not None:
        _sender(to_address, subject, text)
        return

    api_key = os.environ.get("RESEND_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Email is not configured")
    from_email = os.environ.get(
        "RESEND_FROM_EMAIL",
        "LaidOff Helper <beth.t@example.com>",
    )
    payload = json.dumps(
        {
            "from": from_email,
            "to": [to_address],
            "subject": subject,
            "text": text,
        }
    ).encode()
    request = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            if response.status >= 300:
                raise RuntimeError("Email send failed")
    except urllib.error.URLError as exc:
        raise RuntimeError("Email send failed") from exc


def send_to_saved_email(subject: str, text: str, requested_to: str | None = None) -> str:
    saved = saved_profile_email()
    if not saved:
        raise ValueError("Save an email address in Profile first")
    if requested_to and requested_to.strip().lower() != saved.lower():
        raise ValueError("Email can only be sent to the saved profile address")
    send_email(saved, subject, text)
    return saved


def reminder_message(event: dict) -> tuple[str, str]:
    from backend.app.api.events import local_parts

    date_value, time_value = local_parts(event["starts_at_utc"], event["time_zone"])
    link = f"http://127.0.0.1:5173/#calendar?event={event['id']}"
    subject = f"Reminder: {event['title']}"
    text = (
        f"{event['title']}\n"
        f"{date_value} {time_value} {event['time_zone']}\n"
        f"Open the event: {link}"
    )
    if db.is_certification_event(event["id"]):
        text += f"\nmyEDD: {MYEDD_URL}"
    return subject, text
