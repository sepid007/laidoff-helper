from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from backend.app import db
from backend.app.reminder_job import process_due_reminders
from backend.tests.conftest import FakeMailbox, save_profile


def event_payload(**overrides: object) -> dict:
    payload: dict = {
        "event_type": "reminder",
        "title": "Call EDD",
        "date": "2026-12-30",
        "time": "10:00",
        "time_zone": "America/Los_Angeles",
        "notes": "Private note",
    }
    payload.update(overrides)
    return payload


def test_create_and_list_each_event_type(client: TestClient) -> None:
    save_profile(client)
    reminder = client.post("/api/events", json=event_payload())
    assert reminder.status_code == 200
    assert reminder.json()["title"] == "Call EDD"
    assert reminder.json()["starts_at_utc"]
    assert reminder.json()["time_zone"] == "America/Los_Angeles"
    assert reminder.json()["notes"] == "Private note"

    call = client.post(
        "/api/events",
        json=event_payload(
            event_type="call",
            title="Recruiter call",
            contact_name="Jordan Lee",
            contact_phone_or_link="https://meet.example.com/jordan",
        ),
    )
    assert call.status_code == 200
    assert call.json()["contact_name"] == "Jordan Lee"
    assert call.json()["contact_phone_or_link"] == "https://meet.example.com/jordan"

    interview = client.post(
        "/api/events",
        json=event_payload(
            event_type="interview",
            title="Onsite interview",
            company="Example Co",
            role="Engineer",
            interviewer="Sam Patel",
            location_or_link="Room 4",
        ),
    )
    assert interview.status_code == 200
    assert interview.json()["company"] == "Example Co"
    assert interview.json()["role"] == "Engineer"
    assert interview.json()["interviewer"] == "Sam Patel"
    assert interview.json()["location_or_link"] == "Room 4"

    other = client.post(
        "/api/events",
        json=event_payload(event_type="other", title="Benefits appointment"),
    )
    assert other.status_code == 200

    listed = client.get("/api/events")
    assert listed.status_code == 200
    titles = [item["title"] for item in listed.json()["events"]]
    assert titles == [
        "Call EDD",
        "Recruiter call",
        "Onsite interview",
        "Benefits appointment",
    ]


def test_update_event_keeps_new_details(client: TestClient) -> None:
    save_profile(client)
    created = client.post("/api/events", json=event_payload()).json()
    updated = client.put(
        f"/api/events/{created['id']}",
        json=event_payload(title="Call EDD again", time="11:30", notes="Updated note"),
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Call EDD again"
    assert updated.json()["time"] == "11:30"
    assert updated.json()["notes"] == "Updated note"
    loaded = client.get("/api/events").json()["events"][0]
    assert loaded["title"] == "Call EDD again"


def test_delete_event_removes_it(client: TestClient) -> None:
    save_profile(client)
    created = client.post("/api/events", json=event_payload()).json()
    deleted = client.delete(f"/api/events/{created['id']}")
    assert deleted.status_code == 200
    assert client.get("/api/events").json()["events"] == []


def test_call_and_interview_require_their_details(client: TestClient) -> None:
    save_profile(client)
    call = client.post("/api/events", json=event_payload(event_type="call", title="Call"))
    assert call.status_code == 400
    interview = client.post(
        "/api/events",
        json=event_payload(event_type="interview", title="Interview"),
    )
    assert interview.status_code == 400


def test_blank_title_rejected(client: TestClient) -> None:
    save_profile(client)
    response = client.post("/api/events", json=event_payload(title="  "))
    assert response.status_code == 400


def save_email_profile(client: TestClient) -> None:
    response = client.put(
        "/api/profile",
        json={"name": "Alex Rivera", "email": "alex@example.com"},
    )
    assert response.status_code == 200


def make_reminder_due(event_id: str, *, event_started: bool = False) -> None:
    now = datetime.now(timezone.utc).replace(microsecond=0)
    starts = now - timedelta(minutes=5) if event_started else now + timedelta(hours=2)
    send_at = now - timedelta(minutes=1)
    with db.connect() as connection:
        connection.execute(
            "UPDATE calendar_events SET starts_at_utc = ? WHERE id = ?",
            (starts.isoformat(), event_id),
        )
        connection.execute(
            "UPDATE email_reminders SET send_at_utc = ?, status = 'pending' WHERE event_id = ?",
            (send_at.isoformat(), event_id),
        )


def test_new_event_defaults_to_one_hour_reminder(client: TestClient) -> None:
    save_profile(client)
    created = client.post("/api/events", json=event_payload()).json()
    assert [item["offset"] for item in created["reminders"]] == ["1_hour"]


def test_chosen_reminders_are_kept(client: TestClient) -> None:
    save_profile(client)
    created = client.post(
        "/api/events",
        json=event_payload(reminders=["at_time", "1_day"]),
    ).json()
    assert sorted(item["offset"] for item in created["reminders"]) == ["1_day", "at_time"]


def test_due_reminder_goes_only_to_profile_email(
    client: TestClient,
    mailbox: FakeMailbox,
) -> None:
    save_email_profile(client)
    created = client.post("/api/events", json=event_payload()).json()
    make_reminder_due(created["id"])
    process_due_reminders()
    assert len(mailbox.messages) == 1
    message = mailbox.messages[0]
    assert message["to"] == "alex@example.com"
    assert created["title"] in message["text"]
    assert "America/Los_Angeles" in message["text"]
    assert created["id"] in message["text"]
    assert "Private note" not in message["text"]
    assert "Private note" not in message["subject"]


def test_reminder_is_not_sent_without_profile_email(
    client: TestClient,
    mailbox: FakeMailbox,
) -> None:
    save_profile(client)
    created = client.post("/api/events", json=event_payload()).json()
    make_reminder_due(created["id"])
    process_due_reminders()
    assert mailbox.messages == []


def test_test_email_requires_profile_email(client: TestClient, mailbox: FakeMailbox) -> None:
    save_profile(client)
    missing = client.post("/api/email/test")
    assert missing.status_code == 400
    save_email_profile(client)
    sent = client.post("/api/email/test")
    assert sent.status_code == 200
    assert mailbox.messages[-1]["to"] == "alex@example.com"


def test_edit_reschedules_reminder(client: TestClient) -> None:
    save_profile(client)
    created = client.post("/api/events", json=event_payload()).json()
    original = created["reminders"][0]["send_at_utc"]
    updated = client.put(
        f"/api/events/{created['id']}",
        json=event_payload(time="12:00", reminders=["1_hour"]),
    ).json()
    assert updated["reminders"][0]["send_at_utc"] != original


def test_delete_cancels_reminder(client: TestClient, mailbox: FakeMailbox) -> None:
    save_email_profile(client)
    created = client.post("/api/events", json=event_payload()).json()
    make_reminder_due(created["id"])
    deleted = client.delete(f"/api/events/{created['id']}")
    assert deleted.status_code == 200
    process_due_reminders()
    assert mailbox.messages == []


def test_sent_reminder_is_not_sent_twice(client: TestClient, mailbox: FakeMailbox) -> None:
    save_email_profile(client)
    created = client.post("/api/events", json=event_payload()).json()
    make_reminder_due(created["id"])
    process_due_reminders()
    process_due_reminders()
    assert len(mailbox.messages) == 1


def test_failed_reminder_is_retried_and_listed(
    client: TestClient,
    mailbox: FakeMailbox,
) -> None:
    save_email_profile(client)
    created = client.post("/api/events", json=event_payload()).json()
    make_reminder_due(created["id"])
    mailbox.fail_next = True
    process_due_reminders()
    failed = client.get("/api/reminders/failed")
    assert failed.status_code == 200
    assert failed.json()["reminders"][0]["event_id"] == created["id"]
    process_due_reminders()
    assert len(mailbox.messages) == 1
    assert client.get("/api/reminders/failed").json()["reminders"] == []


def test_missed_reminder_sends_only_before_event_starts(
    client: TestClient,
    mailbox: FakeMailbox,
) -> None:
    save_email_profile(client)
    upcoming = client.post("/api/events", json=event_payload(title="Soon")).json()
    make_reminder_due(upcoming["id"])
    process_due_reminders()
    assert len(mailbox.messages) == 1

    started = client.post("/api/events", json=event_payload(title="Started")).json()
    make_reminder_due(started["id"], event_started=True)
    process_due_reminders()
    assert len(mailbox.messages) == 1
