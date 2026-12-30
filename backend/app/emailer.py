from __future__ import annotations

import json
import logging
import os
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field

from backend.app import db
from backend.app.current_user import require_current

log = logging.getLogger(__name__)

Sender = Callable[[str, str, str], None]

# Resend's shared test sender. It delivers only to the address of the Resend account that owns the key.
DEFAULT_FROM = "Dorood <onboarding@resend.dev>"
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
        raise RuntimeError("Email is not set up. Add RESEND_API_KEY to .env and restart Dorood.")
    from_email = os.environ.get("RESEND_FROM_EMAIL", "").strip() or DEFAULT_FROM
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


APP_URL = "http://127.0.0.1:5173"
ONLY_THIS_COMPUTER = "This link opens only on the computer where Dorood is running."


@dataclass(frozen=True)
class Message:
    to: str
    subject: str
    text: str = field(repr=False)


def email_enabled() -> bool:
    return bool(os.environ.get("RESEND_API_KEY", "").strip())


def confirm_message(to_address: str, token: str) -> Message:
    return Message(
        to_address,
        "Confirm your email for Dorood",
        "Open this link and enter your password to finish creating your account:\n"
        f"{APP_URL}/#confirm?token={token}\n\n"
        f"It works once, for 24 hours. {ONLY_THIS_COMPUTER}\n"
        "If you did not sign up, ignore this email.",
    )


def reset_message(to_address: str, token: str) -> Message:
    return Message(
        to_address,
        "Reset your Dorood password",
        "Open this link to choose a new password:\n"
        f"{APP_URL}/#reset?token={token}\n\n"
        f"It works once, for 1 hour. {ONLY_THIS_COMPUTER}\n"
        "If you did not ask for this, ignore this email. Your password has not changed.",
    )


def already_registered_message(to_address: str) -> Message:
    return Message(
        to_address,
        "You already have a Dorood account",
        "Someone tried to sign up with this address, which already has an account.\n"
        f"Log in here: {APP_URL}/#login\n"
        f"If you forgot your password, choose \"Forgot password?\" there. {ONLY_THIS_COMPUTER}",
    )


def send_account_emails(messages: list[Message]) -> None:
    """Runs after the response. A failure is logged without the address or the link."""
    for message in messages:
        try:
            send_email(message.to, message.subject, message.text)
        except Exception as exc:
            log.warning("An account email could not be sent (%s)", type(exc).__name__)


def send_to_saved_email(subject: str, text: str, requested_to: str | None = None) -> str:
    if require_current().is_demo:
        raise ValueError("The demo account does not send email.")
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
