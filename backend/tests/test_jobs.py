from datetime import date, datetime, timedelta, timezone
from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader

from backend.app import db
from backend.app.emailer import reminder_message
from backend.tests.conftest import save_profile

TODAY = date(2026, 12, 25)


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("backend.app.db.local_today", lambda: TODAY.isoformat())
    monkeypatch.setattr("backend.app.api.people.local_today", lambda: TODAY)
    monkeypatch.setattr(
        "backend.app.api.jobs.now_utc",
        lambda: datetime(2026, 12, 25, 0, 0, tzinfo=timezone.utc),
    )


def ready(client: TestClient) -> None:
    save_profile(client)


def add_app(client: TestClient, **fields: object) -> dict:
    payload = {"company": "Northwind", "position": "Analyst", **fields}
    response = client.post("/api/jobs/applications", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def change_status(client: TestClient, app_id: str, status: str, changed_on: str | None = None) -> dict:
    payload: dict = {"status": status}
    if changed_on:
        payload["changed_on"] = changed_on
    response = client.post(f"/api/jobs/applications/{app_id}/status", json=payload)
    assert response.status_code == 200, response.text
    return response.json()


def edd_weeks(client: TestClient) -> list[dict]:
    response = client.get("/api/jobs/edd")
    assert response.status_code == 200, response.text
    return response.json()["weeks"]


def week(weeks: list[dict], start: str) -> dict:
    return next(item for item in weeks if item["week_start"] == start)


def rows_for(weeks: list[dict], company: str) -> list[dict]:
    return [row for item in weeks for row in item["rows"] if row["company"] == company]


def test_jobs_requires_profile(client: TestClient) -> None:
    assert client.get("/api/jobs/applications").status_code == 403
    assert client.get("/api/jobs/edd").status_code == 403


def test_saved_application_has_no_date_applied(client: TestClient) -> None:
    ready(client)
    created = add_app(client, applied_on="2026-12-20")
    assert created["status"] == "Saved"
    assert created["applied_on"] is None
    detail = client.get(f"/api/jobs/applications/{created['id']}").json()
    assert [(item["status"], item["changed_on"]) for item in detail["history"]] == [
        ("Saved", TODAY.isoformat())
    ]


def test_applied_application_dates(client: TestClient) -> None:
    ready(client)
    today_app = add_app(client, status="Applied")
    assert today_app["applied_on"] == TODAY.isoformat()
    earlier = add_app(client, position="Engineer", status="Applied", applied_on="2026-12-10")
    assert earlier["applied_on"] == "2026-12-10"
    detail = client.get(f"/api/jobs/applications/{earlier['id']}").json()
    assert detail["history"][0]["changed_on"] == "2026-12-10"
    assert detail["history"][0]["is_start"] is True
    future = client.post(
        "/api/jobs/applications",
        json={"company": "Contoso", "position": "Analyst", "status": "Applied", "applied_on": "2026-12-26"},
    )
    assert future.status_code == 400
    assert "future" in future.json()["detail"]


def test_company_and_position_are_required(client: TestClient) -> None:
    ready(client)
    assert client.post("/api/jobs/applications", json={"company": " ", "position": "Analyst"}).status_code == 400
    assert client.post("/api/jobs/applications", json={"company": "Northwind", "position": ""}).status_code == 400
    bad_status = client.post(
        "/api/jobs/applications",
        json={"company": "Northwind", "position": "Analyst", "status": "Ghosted"},
    )
    assert bad_status.status_code == 400


def test_duplicate_company_and_position_is_blocked(client: TestClient) -> None:
    ready(client)
    first = add_app(client, company="Northwind", position="Data Analyst")
    duplicate = client.post(
        "/api/jobs/applications",
        json={"company": "  northwind ", "position": "DATA ANALYST  "},
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"] == "An application for Data Analyst at Northwind already exists."
    other = add_app(client, company="Northwind", position="Engineer")
    add_app(client, company="Contoso", position="Data Analyst")

    keep_own = client.put(
        f"/api/jobs/applications/{first['id']}",
        json={"company": "Northwind", "position": "Data Analyst", "notes": "Updated"},
    )
    assert keep_own.status_code == 200
    assert keep_own.json()["notes"] == "Updated"
    clash = client.put(
        f"/api/jobs/applications/{other['id']}",
        json={"company": "NORTHWIND", "position": "data analyst"},
    )
    assert clash.status_code == 409
    assert len(client.get("/api/jobs/applications").json()["applications"]) == 3


def test_full_description_and_fields_are_kept(client: TestClient) -> None:
    ready(client)
    description = "Responsibilities:\n" + ("Build reports. " * 600)
    created = add_app(
        client,
        company_address="1 Main St, Oakland, CA",
        type_of_work="Data analysis",
        job_id="R-123",
        found_at="LinkedIn",
        link="https://example.com/job",
        description=description,
        person_contacted="Sam Ortiz",
        notes="Referral",
    )
    detail = client.get(f"/api/jobs/applications/{created['id']}").json()
    assert detail["description"] == description
    assert detail["company_address"] == "1 Main St, Oakland, CA"
    assert detail["job_id"] == "R-123"
    assert detail["found_at"] == "LinkedIn"
    assert detail["person_contacted"] == "Sam Ortiz"


def test_status_changes_keep_dated_history(client: TestClient) -> None:
    ready(client)
    created = add_app(client)
    applied = change_status(client, created["id"], "Applied", "2026-12-21")
    assert applied["applied_on"] == "2026-12-21"
    interview = change_status(client, created["id"], "Interview")
    assert interview["status"] == "Interview"
    assert [(item["status"], item["changed_on"]) for item in interview["history"]] == [
        ("Interview", TODAY.isoformat()),
        ("Applied", "2026-12-21"),
        ("Saved", TODAY.isoformat()),
    ]
    assert interview["applied_on"] == "2026-12-21"

    future = client.post(
        f"/api/jobs/applications/{created['id']}/status",
        json={"status": "Offer", "changed_on": "2026-12-26"},
    )
    assert future.status_code == 400
    same = client.post(f"/api/jobs/applications/{created['id']}/status", json={"status": "Interview"})
    assert same.status_code == 400
    invalid = client.post(f"/api/jobs/applications/{created['id']}/status", json={"status": "Hired"})
    assert invalid.status_code == 400
    missing = client.post("/api/jobs/applications/nope/status", json={"status": "Offer"})
    assert missing.status_code == 404


def test_editing_date_applied_moves_the_start_change(client: TestClient) -> None:
    ready(client)
    created = add_app(client, status="Applied", applied_on="2026-12-21")
    change_status(client, created["id"], "Interview", "2026-12-23")
    edited = client.put(
        f"/api/jobs/applications/{created['id']}",
        json={"company": "Northwind", "position": "Analyst", "applied_on": "2026-12-14"},
    )
    assert edited.status_code == 200
    detail = client.get(f"/api/jobs/applications/{created['id']}").json()
    start = next(item for item in detail["history"] if item["is_start"])
    assert start["changed_on"] == "2026-12-14"
    assert detail["status"] == "Interview"

    cleared = client.put(
        f"/api/jobs/applications/{created['id']}",
        json={"company": "Northwind", "position": "Analyst", "applied_on": ""},
    )
    assert cleared.status_code == 400
    future = client.put(
        f"/api/jobs/applications/{created['id']}",
        json={"company": "Northwind", "position": "Analyst", "applied_on": "2026-12-30"},
    )
    assert future.status_code == 400


def test_only_saved_applications_can_be_deleted(client: TestClient) -> None:
    ready(client)
    saved = add_app(client)
    assert client.delete(f"/api/jobs/applications/{saved['id']}").status_code == 200
    assert client.get(f"/api/jobs/applications/{saved['id']}").status_code == 404

    applied = add_app(client, position="Engineer", status="Applied")
    blocked = client.delete(f"/api/jobs/applications/{applied['id']}")
    assert blocked.status_code == 409
    assert "EDD record" in blocked.json()["detail"]
    change_status(client, applied["id"], "Saved")
    assert client.delete(f"/api/jobs/applications/{applied['id']}").status_code == 200
    assert client.delete("/api/jobs/applications/nope").status_code == 404


def test_application_lists_people_at_the_company(client: TestClient) -> None:
    ready(client)
    jordan = client.post("/api/people", json={"name": "Jordan Lee", "company": "  northwind "}).json()
    client.post("/api/people", json={"name": "Riley Park", "company": "Contoso"})
    client.post(f"/api/people/{jordan['id']}/follow-ups", json={"follow_up_choice": "3_days"})
    created = add_app(client, company="Northwind")
    detail = client.get(f"/api/jobs/applications/{created['id']}").json()
    assert [person["name"] for person in detail["people"]] == ["Jordan Lee"]
    assert detail["people"][0]["next_follow_up"] == (TODAY + timedelta(days=3)).isoformat()

    other = add_app(client, company="Fabrikam")
    assert client.get(f"/api/jobs/applications/{other['id']}").json()["people"] == []


def upload_resume(client: TestClient, name: str = "resume.pdf", content: bytes = b"%PDF-1.4 resume") -> dict:
    response = client.post("/api/jobs/resumes", files={"file": (name, content, "application/pdf")})
    assert response.status_code == 201, response.text
    return response.json()


def test_resume_versions_and_main(client: TestClient) -> None:
    ready(client)
    first = upload_resume(client, "resume-v1.pdf", b"%PDF-1.4 version one")
    second = upload_resume(client, "resume-v2.pdf", b"%PDF-1.4 version two")
    assert first["is_main"] is True
    assert second["is_main"] is False

    assert client.post(f"/api/jobs/resumes/{second['id']}/main").status_code == 200
    resumes = {item["original_name"]: item for item in client.get("/api/jobs/resumes").json()["resumes"]}
    assert resumes["resume-v2.pdf"]["is_main"] is True
    assert resumes["resume-v1.pdf"]["is_main"] is False

    download = client.get(f"/api/jobs/resumes/{first['id']}")
    assert download.status_code == 200
    assert download.content == b"%PDF-1.4 version one"

    bad_type = client.post("/api/jobs/resumes", files={"file": ("resume.exe", b"x", "application/octet-stream")})
    assert bad_type.status_code == 400
    assert "can only read" in bad_type.json()["detail"]
    empty = client.post("/api/jobs/resumes", files={"file": ("resume.pdf", b"", "application/pdf")})
    assert empty.status_code == 400
    large = client.post(
        "/api/jobs/resumes",
        files={"file": ("resume.pdf", b"x" * (db.MAX_FILE_BYTES + 1), "application/pdf")},
    )
    assert large.status_code == 400


def test_resume_used_by_an_application_cannot_be_deleted(client: TestClient) -> None:
    ready(client)
    main = upload_resume(client, "main.pdf")
    spare = upload_resume(client, "spare.pdf")
    created = add_app(client, company="Northwind", position="Analyst", resume_id=spare["id"])
    detail = client.get(f"/api/jobs/applications/{created['id']}").json()
    assert detail["resume_id"] == spare["id"]
    assert detail["resume_name"] == "spare.pdf"

    unknown = client.post(
        "/api/jobs/applications",
        json={"company": "Contoso", "position": "Analyst", "resume_id": "missing"},
    )
    assert unknown.status_code == 400

    blocked = client.delete(f"/api/jobs/resumes/{spare['id']}")
    assert blocked.status_code == 409
    assert "Northwind" in blocked.json()["detail"]
    assert "Analyst" in blocked.json()["detail"]
    assert len(client.get("/api/jobs/resumes").json()["resumes"]) == 2

    assert client.delete(f"/api/jobs/resumes/{main['id']}").status_code == 200
    remaining = client.get("/api/jobs/resumes").json()["resumes"]
    assert [item["original_name"] for item in remaining] == ["spare.pdf"]
    assert remaining[0]["is_main"] is False
    assert remaining[0]["used_by"] == 1

    client.put(
        f"/api/jobs/applications/{created['id']}",
        json={"company": "Northwind", "position": "Analyst", "resume_id": None},
    )
    assert client.delete(f"/api/jobs/resumes/{spare['id']}").status_code == 200


def test_edd_weeks_and_rows(client: TestClient) -> None:
    ready(client)
    later = add_app(
        client,
        company="Northwind",
        company_address="1 Main St",
        person_contacted="Sam Ortiz",
        type_of_work="Analyst",
        status="Applied",
        applied_on="2026-12-08",
    )
    change_status(client, later["id"], "Interview", "2026-12-16")
    change_status(client, later["id"], "Rejected", "2026-12-17")

    same_week = add_app(client, company="Contoso", status="Applied", applied_on="2026-12-21")
    change_status(client, same_week["id"], "Interview", "2026-12-23")

    add_app(client, company="Saved Co")
    back_to_saved = add_app(client, company="Paused Co", status="Applied", applied_on="2026-12-01")
    change_status(client, back_to_saved["id"], "Saved", "2026-12-10")

    returned = add_app(client, company="Return Co", status="Applied", applied_on="2026-12-01")
    change_status(client, returned["id"], "Saved", "2026-12-09")
    change_status(client, returned["id"], "Offer", "2026-12-15")

    backdated = add_app(client, company="Backdated Co", status="Applied", applied_on="2026-12-02")

    activity = client.post(
        "/api/jobs/activities",
        json={"activity_on": "2026-12-22", "company": "Job fair", "type_of_work": "Networking", "result": "Met recruiters"},
    )
    assert activity.status_code == 201, activity.text

    weeks = edd_weeks(client)
    assert [item["week_start"] for item in weeks] == [
        "2026-12-20",
        "2026-12-13",
        "2026-12-06",
        "2026-11-29",
    ]
    assert weeks[0]["week_end"] == "2026-12-26"

    northwind = rows_for(weeks, "Northwind")
    assert [(row["week_start"], row["date"], row["result"]) for row in northwind] == [
        ("2026-12-13", "2026-12-17", "Rejected"),
        ("2026-12-06", "2026-12-08", "Applied"),
    ]
    assert northwind[0]["missing"] == []

    contoso = rows_for(weeks, "Contoso")
    assert [(row["week_start"], row["date"], row["result"]) for row in contoso] == [
        ("2026-12-20", "2026-12-21", "Interview"),
    ]
    assert set(contoso[0]["missing"]) == {"company_address", "person_contacted", "type_of_work"}

    assert rows_for(weeks, "Saved Co") == []
    assert rows_for(weeks, "Paused Co") == []

    returned_rows = rows_for(weeks, "Return Co")
    assert [(row["week_start"], row["result"]) for row in returned_rows] == [
        ("2026-12-13", "Offer"),
        ("2026-11-29", "Applied"),
    ]

    assert [(row["week_start"], row["date"]) for row in rows_for(weeks, "Backdated Co")] == [
        ("2026-11-29", "2026-12-02")
    ]
    assert backdated["applied_on"] == "2026-12-02"

    fair = rows_for(weeks, "Job fair")[0]
    assert fair["source"] == "activity"
    assert fair["result"] == "Met recruiters"
    assert set(fair["missing"]) == {"company_address", "person_contacted"}

    change_status(client, same_week["id"], "Offer")
    change_status(client, later["id"], "Offer")
    refreshed = edd_weeks(client)
    assert [(row["date"], row["result"]) for row in rows_for(refreshed, "Contoso")] == [("2026-12-21", "Offer")]
    assert [(row["week_start"], row["result"]) for row in rows_for(refreshed, "Northwind")] == [
        ("2026-12-20", "Offer"),
        ("2026-12-13", "Rejected"),
        ("2026-12-06", "Applied"),
    ]


def test_activities_can_be_edited_and_deleted(client: TestClient) -> None:
    ready(client)
    assert client.post("/api/jobs/activities", json={"activity_on": ""}).status_code == 400
    created = client.post("/api/jobs/activities", json={"activity_on": "2026-12-22", "company": "Fabrikam"}).json()
    updated = client.put(
        f"/api/jobs/activities/{created['id']}",
        json={"activity_on": "2026-12-23", "company": "Fabrikam", "result": "Sent resume"},
    )
    assert updated.status_code == 200
    assert updated.json()["result"] == "Sent resume"
    assert client.delete(f"/api/jobs/activities/{created['id']}").status_code == 200
    assert client.delete(f"/api/jobs/activities/{created['id']}").status_code == 404
    assert edd_weeks(client) == []


def build_export_data(client: TestClient) -> None:
    ready(client)
    add_app(client, company="Saved Only", position="Analyst")
    add_app(
        client,
        company="Zoë Labs",
        position="Analyst",
        company_address="9 Elm St",
        person_contacted="Kim",
        type_of_work="Analysis",
        status="Applied",
        applied_on="2026-12-21",
    )
    client.post(
        "/api/jobs/activities",
        json={"activity_on": "2026-12-22", "company": "شرکت تهران", "result": "Visited"},
    )
    add_app(client, company="Older Co", position="Analyst", status="Applied", applied_on="2026-12-08")


def test_csv_export(client: TestClient) -> None:
    build_export_data(client)
    response = client.get("/api/jobs/edd/export.csv", params={"weeks": ["2026-12-20"]})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "attachment" in response.headers["content-disposition"]
    text = response.content.decode("utf-8")
    assert text.startswith("\ufeff")
    lines = text.lstrip("\ufeff").splitlines()
    assert lines[0] == "Week,Date,Company,Company address,Person contacted,Type of work,Result,Missing fields"
    body = "\n".join(lines[1:])
    assert "Zoë Labs" in body
    assert "شرکت تهران" in body
    assert "Saved Only" not in body
    assert "Older Co" not in body
    assert "Company address; Person contacted; Type of work" in body

    assert client.get("/api/jobs/edd/export.csv").status_code == 400
    assert client.get("/api/jobs/edd/export.csv", params={"weeks": ["2026-12-21"]}).status_code == 400


def test_pdf_export(client: TestClient) -> None:
    build_export_data(client)
    response = client.get("/api/jobs/edd/export.pdf", params={"weeks": ["2026-12-20", "2026-12-06"]})
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF-")
    reader = PdfReader(BytesIO(response.content))
    text = "\n".join(page.extract_text() for page in reader.pages)
    assert "Work search record" in text
    assert "Dec 20, 2026" in text
    assert "Zoë Labs" in text
    assert "Older Co" in text
    assert "Missing" in text
    assert "Saved Only" not in text
    assert "?" in text
    assert "تهران" not in text
    assert client.get("/api/jobs/edd/export.pdf", params={"weeks": ["bad"]}).status_code == 400


def test_pdf_export_breaks_long_weeks_across_pages(client: TestClient) -> None:
    ready(client)
    for index in range(60):
        client.post(
            "/api/jobs/activities",
            json={"activity_on": "2026-12-21", "company": f"Company {index:02d}", "result": "Applied online " * 6},
        )
    response = client.get("/api/jobs/edd/export.pdf", params={"weeks": ["2026-12-20"]})
    reader = PdfReader(BytesIO(response.content))
    assert len(reader.pages) > 1
    text = "\n".join(page.extract_text() for page in reader.pages)
    assert "Company 00" in text
    assert "Company 59" in text


def test_certification_reminder(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    ready(client)
    setting = client.get("/api/jobs/certification").json()
    assert setting["enabled"] is False
    assert setting["upcoming"] == []
    assert setting["myedd_url"] == "https://myedd.edd.ca.gov/"
    assert client.get("/api/events").json()["events"] == []

    assert client.put("/api/jobs/certification", json={"enabled": True}).status_code == 400
    past = client.put("/api/jobs/certification", json={"enabled": True, "first_on": "2026-12-24"})
    assert past.status_code == 400

    first = TODAY + timedelta(days=1)
    turned_on = client.put("/api/jobs/certification", json={"enabled": True, "first_on": first.isoformat()})
    assert turned_on.status_code == 200, turned_on.text
    body = turned_on.json()
    assert body["enabled"] is True
    expected = [(first + timedelta(days=14 * index)).isoformat() for index in range(26)]
    assert body["upcoming"] == expected

    events = client.get("/api/events").json()["events"]
    assert len(events) == 26
    assert sorted(event["date"] for event in events) == expected
    sample = events[0]
    assert sample["title"] == "Certify for unemployment benefits"
    assert sample["event_type"] == "reminder"
    assert sample["time"] == "09:00"
    assert [item["offset"] for item in sample["reminders"]] == ["1_hour"]
    assert "https://myedd.edd.ca.gov/" in sample["notes"]

    stored = db.get_event(sample["id"])
    _subject, text = reminder_message(stored)
    assert "myEDD: https://myedd.edd.ca.gov/" in text

    moved_first = TODAY + timedelta(days=3)
    moved = client.put("/api/jobs/certification", json={"enabled": True, "first_on": moved_first.isoformat()})
    assert moved.status_code == 200
    events = client.get("/api/events").json()["events"]
    assert len(events) == 26
    assert min(event["date"] for event in events) == moved_first.isoformat()

    monkeypatch.setattr(
        "backend.app.api.jobs.now_utc",
        lambda: datetime(2027, 1, 20, 0, 0, tzinfo=timezone.utc),
    )
    off = client.put("/api/jobs/certification", json={"enabled": False})
    assert off.status_code == 200
    assert off.json()["enabled"] is False
    assert off.json()["upcoming"] == []
    remaining = sorted(event["date"] for event in client.get("/api/events").json()["events"])
    assert remaining == [moved_first.isoformat(), (moved_first + timedelta(days=14)).isoformat()]


def test_other_event_emails_have_no_myedd_line(client: TestClient) -> None:
    ready(client)
    created = client.post(
        "/api/events",
        json={"event_type": "reminder", "title": "Call bank", "date": "2026-12-28", "time": "10:00", "time_zone": "UTC"},
    ).json()
    _subject, text = reminder_message(db.get_event(created["id"]))
    assert "myEDD" not in text
