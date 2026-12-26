from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from backend.tests.conftest import save_profile

TODAY = date(2026, 12, 25)


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("backend.app.db.local_today", lambda: TODAY.isoformat())
    monkeypatch.setattr("backend.app.api.people.local_today", lambda: TODAY)


def ready(client: TestClient) -> None:
    save_profile(client)


def add_person(client: TestClient, **fields: object) -> dict:
    payload = {"name": "Jordan Lee", **fields}
    response = client.post("/api/people", json=payload)
    assert response.status_code == 200, response.text
    return response.json()


def log_contact(client: TestClient, person_id: str, **fields: object) -> dict:
    payload = {
        "contacted_on": TODAY.isoformat(),
        "how": "Email",
        "result": "No reply yet",
        "notes": "Checking in",
        **fields,
    }
    response = client.post(f"/api/people/{person_id}/contacts", json=payload)
    assert response.status_code == 200, response.text
    return response.json()


def event_for(client: TestClient, event_id: str) -> dict:
    events = client.get("/api/events").json()["events"]
    match = next(item for item in events if item["id"] == event_id)
    return match


def test_people_requires_profile(client: TestClient) -> None:
    response = client.get("/api/people")
    assert response.status_code == 403


def test_save_edit_and_delete_person(client: TestClient) -> None:
    ready(client)
    created = add_person(
        client,
        email="jordan@example.com",
        phone="555-0100",
        company="Northwind",
        how_known="Former coworker",
        notes="Helpful",
    )
    assert created["name"] == "Jordan Lee"
    assert created["company"] == "Northwind"
    person_id = created["id"]

    updated = client.put(
        f"/api/people/{person_id}",
        json={
            "name": "Jordan Lee",
            "email": "jordan.lee@example.com",
            "phone": "(555) 0100",
            "company": "Contoso",
            "how_known": "Neighbor",
            "notes": "Updated",
        },
    )
    assert updated.status_code == 200
    body = updated.json()
    assert body["email"] == "jordan.lee@example.com"
    assert body["company"] == "Contoso"
    assert body["how_known"] == "Neighbor"
    assert body["notes"] == "Updated"

    deleted = client.delete(f"/api/people/{person_id}")
    assert deleted.status_code == 200
    assert client.get(f"/api/people/{person_id}").status_code == 404
    assert client.get("/api/people").json()["people"] == []


def test_blank_name_is_rejected(client: TestClient) -> None:
    ready(client)
    response = client.post("/api/people", json={"name": "   "})
    assert response.status_code == 400
    assert client.get("/api/people").json()["people"] == []


def test_duplicate_email_and_phone_are_blocked(client: TestClient) -> None:
    ready(client)
    first = add_person(client, email="  Ada@Example.com ", phone="555-0100")
    email_dup = client.post(
        "/api/people",
        json={"name": "Sam Ortiz", "email": "ada@example.com"},
    )
    assert email_dup.status_code == 409
    assert "email" in email_dup.json()["detail"].lower()
    phone_dup = client.post(
        "/api/people",
        json={"name": "Sam Ortiz", "phone": "(555) 0100"},
    )
    assert phone_dup.status_code == 409
    assert "phone" in phone_dup.json()["detail"].lower()
    names = [person["name"] for person in client.get("/api/people").json()["people"]]
    assert names == ["Jordan Lee"]

    empty = client.post("/api/people", json={"name": "Empty Contact"})
    assert empty.status_code == 200
    second_empty = client.post("/api/people", json={"name": "Also Empty", "email": "", "phone": ""})
    assert second_empty.status_code == 200

    keep_own = client.put(
        f"/api/people/{first['id']}",
        json={
            "name": "Jordan Lee",
            "email": "ada@example.com",
            "phone": "555 0100",
            "company": "Northwind",
        },
    )
    assert keep_own.status_code == 200


def test_log_contact_rules_and_history(client: TestClient) -> None:
    ready(client)
    person = add_person(client)
    person_id = person["id"]

    missing = client.post(
        f"/api/people/{person_id}/contacts",
        json={"contacted_on": TODAY.isoformat(), "notes": "No how or result"},
    )
    assert missing.status_code == 400

    future = client.post(
        f"/api/people/{person_id}/contacts",
        json={
            "contacted_on": (TODAY + timedelta(days=1)).isoformat(),
            "how": "Email",
            "result": "Replied",
        },
    )
    assert future.status_code == 400

    first = log_contact(
        client,
        person_id,
        contacted_on=(TODAY - timedelta(days=10)).isoformat(),
        how="Phone call",
        result="Replied",
        notes="First call",
    )
    assert first["contact"]["follow_up_requested"] is False
    assert first["follow_up"] is None

    second = log_contact(
        client,
        person_id,
        contacted_on=(TODAY - timedelta(days=2)).isoformat(),
        how="LinkedIn",
        result="Meeting scheduled",
        notes="Later note",
    )
    detail = client.get(f"/api/people/{person_id}").json()
    assert [item["notes"] for item in detail["contacts"]] == ["Later note", "First call"]
    assert detail["contacts"][0]["id"] == second["contact"]["id"]

    same_day = log_contact(
        client,
        person_id,
        contacted_on=(TODAY - timedelta(days=2)).isoformat(),
        how="Text",
        result="Other",
        notes="Same day later",
    )
    detail = client.get(f"/api/people/{person_id}").json()
    assert detail["contacts"][0]["id"] == same_day["contact"]["id"]


def test_follow_up_date_rules(client: TestClient) -> None:
    ready(client)
    person = add_person(client)
    person_id = person["id"]
    contacted_on = (TODAY - timedelta(days=5)).isoformat()

    missing = client.post(
        f"/api/people/{person_id}/contacts",
        json={
            "contacted_on": TODAY.isoformat(),
            "how": "Email",
            "result": "Replied",
            "follow_up": True,
        },
    )
    assert missing.status_code == 400

    past_choice = client.post(
        f"/api/people/{person_id}/contacts",
        json={
            "contacted_on": contacted_on,
            "how": "Email",
            "result": "Replied",
            "follow_up": True,
            "follow_up_choice": "3_days",
        },
    )
    assert past_choice.status_code == 400
    assert client.get(f"/api/people/{person_id}").json()["contacts"] == []

    saved = log_contact(
        client,
        person_id,
        contacted_on=(TODAY - timedelta(days=2)).isoformat(),
        follow_up=True,
        follow_up_choice="3_days",
    )
    expected = (TODAY - timedelta(days=2) + timedelta(days=3)).isoformat()
    assert saved["follow_up"]["follow_up_on"] == expected
    assert saved["follow_up"]["status"] == "open"

    week = add_person(client, name="Week Person")
    week_saved = log_contact(
        client,
        week["id"],
        contacted_on=TODAY.isoformat(),
        follow_up=True,
        follow_up_choice="1_week",
    )
    assert week_saved["follow_up"]["follow_up_on"] == (TODAY + timedelta(days=7)).isoformat()

    two_weeks = add_person(client, name="Two Week Person")
    two_saved = log_contact(
        client,
        two_weeks["id"],
        contacted_on=TODAY.isoformat(),
        follow_up=True,
        follow_up_choice="2_weeks",
    )
    assert two_saved["follow_up"]["follow_up_on"] == (TODAY + timedelta(days=14)).isoformat()


def test_edit_contact_keeps_follow_up_and_delete_removes_it(client: TestClient) -> None:
    ready(client)
    person = add_person(client)
    saved = log_contact(
        client,
        person["id"],
        contacted_on=(TODAY - timedelta(days=1)).isoformat(),
        follow_up=True,
        follow_up_on=(TODAY + timedelta(days=4)).isoformat(),
        notes="Original",
    )
    contact_id = saved["contact"]["id"]
    follow_up = saved["follow_up"]
    event_id = follow_up["event_id"]

    edited = client.put(
        f"/api/contacts/{contact_id}",
        json={
            "contacted_on": (TODAY - timedelta(days=3)).isoformat(),
            "how": "Video call",
            "result": "Referred me",
            "notes": "Edited",
            "follow_up": False,
        },
    )
    assert edited.status_code == 200
    assert edited.json()["notes"] == "Edited"
    detail = client.get(f"/api/people/{person['id']}").json()
    assert detail["follow_up"]["id"] == follow_up["id"]
    assert detail["follow_up"]["follow_up_on"] == follow_up["follow_up_on"]
    assert event_for(client, event_id)["id"] == event_id

    deleted = client.delete(f"/api/contacts/{contact_id}")
    assert deleted.status_code == 200
    detail = client.get(f"/api/people/{person['id']}").json()
    assert detail["contacts"] == []
    assert detail["follow_up"] is None
    assert all(event["id"] != event_id for event in client.get("/api/events").json()["events"])


def test_list_search_sort_and_tabs(client: TestClient) -> None:
    ready(client)
    overdue = add_person(client, name="Overdue Person", company="Acme Labs")
    today_person = add_person(client, name="Today Person", company="Bright Co")
    later = add_person(client, name="Later Person", company="Northwind")
    fresh = add_person(client, name="Fresh Person", company="Quiet Inc")

    log_contact(
        client,
        overdue["id"],
        follow_up=True,
        follow_up_on=TODAY.isoformat(),
        how="Email",
        result="No reply yet",
    )
    log_contact(
        client,
        today_person["id"],
        follow_up=True,
        follow_up_on=TODAY.isoformat(),
        how="Text",
        result="Replied",
    )
    log_contact(
        client,
        later["id"],
        follow_up=True,
        follow_up_on=(TODAY + timedelta(days=5)).isoformat(),
        how="In person",
        result="Meeting scheduled",
    )

    from backend.app import db

    with db.connect() as connection:
        connection.execute(
            "UPDATE people_follow_ups SET follow_up_on = ? WHERE person_id = ?",
            ((TODAY - timedelta(days=1)).isoformat(), overdue["id"]),
        )

    listed = client.get("/api/people").json()["people"]
    by_name = {person["name"]: person for person in listed}
    assert by_name["Later Person"]["last_contacted"] == TODAY.isoformat()
    assert by_name["Later Person"]["how"] == "In person"
    assert by_name["Later Person"]["result"] == "Meeting scheduled"
    assert by_name["Later Person"]["next_follow_up"] == (TODAY + timedelta(days=5)).isoformat()
    assert by_name["Fresh Person"]["last_contacted"] is None
    assert by_name["Fresh Person"]["next_follow_up"] is None

    names = [person["name"] for person in listed]
    assert names.index("Today Person") < names.index("Later Person")
    assert names.index("Later Person") < names.index("Fresh Person")

    search = client.get("/api/people", params={"search": "acme"}).json()["people"]
    assert [person["name"] for person in search] == ["Overdue Person"]
    company = client.get("/api/people", params={"search": "quiet"}).json()["people"]
    assert [person["name"] for person in company] == ["Fresh Person"]

    today_tab = client.get("/api/people", params={"tab": "today"}).json()["people"]
    assert [person["name"] for person in today_tab] == ["Today Person"]
    overdue_tab = client.get("/api/people", params={"tab": "overdue"}).json()["people"]
    assert [person["name"] for person in overdue_tab] == ["Overdue Person"]
    fresh_tab = client.get("/api/people", params={"tab": "not_contacted"}).json()["people"]
    assert [person["name"] for person in fresh_tab] == ["Fresh Person"]
    all_tab = client.get("/api/people", params={"tab": "all"}).json()["people"]
    assert {person["name"] for person in all_tab} == {
        "Overdue Person",
        "Today Person",
        "Later Person",
        "Fresh Person",
    }


def test_one_open_follow_up_calendar_sync_and_done(client: TestClient) -> None:
    ready(client)
    person = add_person(client, name="Riley Chen")
    first = log_contact(
        client,
        person["id"],
        follow_up=True,
        follow_up_on=(TODAY + timedelta(days=2)).isoformat(),
    )
    event = event_for(client, first["follow_up"]["event_id"])
    assert event["event_type"] == "reminder"
    assert event["title"] == "Follow up: Riley Chen"
    assert event["date"] == (TODAY + timedelta(days=2)).isoformat()
    assert event["time"] == "09:00"
    assert [item["offset"] for item in event["reminders"]] == ["1_hour"]

    changed = client.put(
        f"/api/events/{event['id']}",
        json={
            "event_type": "reminder",
            "title": event["title"],
            "date": event["date"],
            "time": "10:30",
            "time_zone": event["time_zone"],
            "reminders": ["15_minutes", "1_day"],
        },
    )
    assert changed.status_code == 200
    assert {item["offset"] for item in changed.json()["reminders"]} == {"15_minutes", "1_day"}

    past_edit = client.put(
        f"/api/events/{event['id']}",
        json={
            "event_type": "reminder",
            "title": event["title"],
            "date": (TODAY - timedelta(days=1)).isoformat(),
            "time": "10:30",
            "time_zone": event["time_zone"],
            "reminders": ["15_minutes"],
        },
    )
    assert past_edit.status_code == 400
    assert event_for(client, event["id"])["date"] == event["date"]

    second = log_contact(
        client,
        person["id"],
        follow_up=True,
        follow_up_on=(TODAY + timedelta(days=6)).isoformat(),
        how="Phone call",
        result="Replied",
    )
    detail = client.get(f"/api/people/{person['id']}").json()
    assert detail["follow_up"]["id"] == second["follow_up"]["id"]
    events = client.get("/api/events").json()["events"]
    assert all(item["id"] != event["id"] for item in events)
    assert any(item["id"] == second["follow_up"]["event_id"] for item in events)

    moved = client.put(
        f"/api/follow-ups/{second['follow_up']['id']}",
        json={"follow_up_on": (TODAY + timedelta(days=8)).isoformat()},
    )
    assert moved.status_code == 200
    assert moved.json()["follow_up_on"] == (TODAY + timedelta(days=8)).isoformat()
    assert event_for(client, second["follow_up"]["event_id"])["date"] == (
        TODAY + timedelta(days=8)
    ).isoformat()

    past_move = client.put(
        f"/api/follow-ups/{second['follow_up']['id']}",
        json={"follow_up_on": (TODAY - timedelta(days=1)).isoformat()},
    )
    assert past_move.status_code == 400

    done = client.post(f"/api/follow-ups/{second['follow_up']['id']}/done")
    assert done.status_code == 200
    detail = client.get(f"/api/people/{person['id']}").json()
    assert detail["follow_up"] is None
    assert detail["contacts"]
    assert all(
        item["id"] != second["follow_up"]["event_id"]
        for item in client.get("/api/events").json()["events"]
    )


def test_calendar_delete_closes_follow_up(client: TestClient) -> None:
    ready(client)
    person = add_person(client)
    saved = log_contact(
        client,
        person["id"],
        follow_up=True,
        follow_up_on=TODAY.isoformat(),
    )
    event_id = saved["follow_up"]["event_id"]
    deleted = client.delete(f"/api/events/{event_id}")
    assert deleted.status_code == 200
    detail = client.get(f"/api/people/{person['id']}").json()
    assert detail["name"] == "Jordan Lee"
    assert len(detail["contacts"]) == 1
    assert detail["follow_up"] is None
    assert client.get("/api/events").json()["events"] == []


def test_deleting_person_removes_history_and_calendar(client: TestClient) -> None:
    ready(client)
    person = add_person(client)
    saved = log_contact(
        client,
        person["id"],
        follow_up=True,
        follow_up_on=TODAY.isoformat(),
    )
    event_id = saved["follow_up"]["event_id"]
    response = client.delete(f"/api/people/{person['id']}")
    assert response.status_code == 200
    assert client.get("/api/people").json()["people"] == []
    assert all(event["id"] != event_id for event in client.get("/api/events").json()["events"])


def test_add_follow_up_without_contact(client: TestClient) -> None:
    ready(client)
    person = add_person(client, company="Northwind")
    created = client.post(f"/api/people/{person['id']}/follow-ups", json={"follow_up_choice": "1_week"})
    assert created.status_code == 200, created.text
    follow_up = created.json()
    assert follow_up["follow_up_on"] == (TODAY + timedelta(days=7)).isoformat()
    assert follow_up["contact_id"] is None
    assert follow_up["status"] == "open"
    event = event_for(client, follow_up["event_id"])
    assert event["title"] == "Follow up: Jordan Lee"
    assert event["time"] == "09:00"
    assert [item["offset"] for item in event["reminders"]] == ["1_hour"]

    detail = client.get(f"/api/people/{person['id']}").json()
    assert detail["contacts"] == []
    assert detail["follow_up"]["id"] == follow_up["id"]

    again = client.post(
        f"/api/people/{person['id']}/follow-ups",
        json={"follow_up_on": (TODAY + timedelta(days=2)).isoformat()},
    )
    assert again.status_code == 409
    assert again.json()["follow_up"]["id"] == follow_up["id"]
    assert "already has an open follow-up" in again.json()["detail"]

    log_contact(client, person["id"])
    assert client.get(f"/api/people/{person['id']}").json()["follow_up"] is None


def test_add_follow_up_date_rules(client: TestClient) -> None:
    ready(client)
    person = add_person(client)
    missing = client.post(f"/api/people/{person['id']}/follow-ups", json={})
    assert missing.status_code == 400
    past = client.post(
        f"/api/people/{person['id']}/follow-ups",
        json={"follow_up_on": (TODAY - timedelta(days=1)).isoformat()},
    )
    assert past.status_code == 400
    assert past.json()["detail"] == "The follow-up date must be today or later"
    picked = client.post(f"/api/people/{person['id']}/follow-ups", json={"follow_up_on": TODAY.isoformat()})
    assert picked.status_code == 200
    assert client.post("/api/people/nope/follow-ups", json={"follow_up_choice": "3_days"}).status_code == 404


def test_follow_up_contact_becomes_optional_on_startup(client: TestClient) -> None:
    from backend.app import db

    ready(client)
    person = add_person(client)
    saved = log_contact(client, person["id"], follow_up=True, follow_up_on=TODAY.isoformat())
    with db.connect() as connection:
        rows = [dict(row) for row in connection.execute("SELECT * FROM people_follow_ups").fetchall()]
        connection.executescript(
            """
            DROP TABLE people_follow_ups;
            CREATE TABLE people_follow_ups (
                id TEXT PRIMARY KEY,
                person_id TEXT NOT NULL REFERENCES people(id) ON DELETE CASCADE,
                contact_id TEXT NOT NULL REFERENCES people_contacts(id) ON DELETE CASCADE,
                follow_up_on TEXT NOT NULL,
                status TEXT NOT NULL,
                event_id TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        for row in rows:
            connection.execute(
                """
                INSERT INTO people_follow_ups VALUES (
                    :id, :person_id, :contact_id, :follow_up_on, :status, :event_id, :created_at, :updated_at
                )
                """,
                row,
            )

    db.init_db()
    with db.connect() as connection:
        columns = {row[1]: row[3] for row in connection.execute("PRAGMA table_info(people_follow_ups)")}
    assert columns["contact_id"] == 0
    detail = client.get(f"/api/people/{person['id']}").json()
    assert detail["follow_up"]["id"] == saved["follow_up"]["id"]
    assert detail["follow_up"]["contact_id"] == saved["contact"]["id"]
