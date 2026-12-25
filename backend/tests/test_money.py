from datetime import date
from io import BytesIO

import pytest
from fastapi.testclient import TestClient

from backend.app import money_ai, money_calc
from backend.tests.conftest import save_profile

TODAY = date(2026, 12, 23)
MONDAY = "2026-12-21"


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(money_calc, "local_today", lambda: TODAY)
    monkeypatch.setattr("backend.app.api.money.local_today", lambda: TODAY)


@pytest.fixture()
def fake_model():
    calls: list[str] = []

    def complete(_system: str, user: str) -> str:
        calls.append(user)
        return fake_model.reply

    fake_model.reply = ""
    fake_model.calls = calls
    money_ai.set_completer(complete)
    yield fake_model
    money_ai.set_completer(None)


def ready(client: TestClient) -> None:
    save_profile(client)
    response = client.put("/api/money", json={"savings": 1000, "week_count": 4})
    assert response.status_code == 200


def add_bill(client: TestClient, **overrides) -> dict:
    payload = {
        "amount": 400,
        "due_date": MONDAY,
        "frequency": "weekly",
        "lender": "City Rent",
        "priority": "must_pay",
    }
    payload.update(overrides)
    response = client.post("/api/money/bills", json=payload)
    assert response.status_code == 201
    return response.json()


def test_money_requires_profile(client: TestClient) -> None:
    assert client.get("/api/money").status_code == 403


def test_save_and_reload_money_details(client: TestClient) -> None:
    ready(client)
    client.post("/api/money/severance", json={"amount": 200, "pay_date": "2026-12-28"})
    client.put(
        "/api/money/unemployment",
        json={"weekly_amount": 150, "start_date": MONDAY, "end_date": "2027-01-10"},
    )
    client.post("/api/money/income", json={"amount": 50, "arrives_on": "2026-12-24"})
    add_bill(client, priority="can_wait", lender="Card", amount=25)
    saved = client.get("/api/money").json()
    assert saved["settings"]["savings"] == 1000
    assert saved["settings"]["week_count"] == 4
    assert saved["severance"][0]["amount"] == 200
    assert saved["unemployment"]["weekly_amount"] == 150
    assert saved["income"][0]["arrives_on"] == "2026-12-24"
    assert saved["bills"][0]["priority"] == "can_wait"


def test_zero_income_known_runway(client: TestClient) -> None:
    ready(client)
    add_bill(client)
    result = client.post("/api/money/runway", json={}).json()
    without = result["without_unemployment"]
    assert without["weeks_covered"] == 2
    assert without["runs_out_on"] == "2027-01-03"
    assert [week["starts_on"] for week in without["short_weeks"]] == ["2027-01-04", "2027-01-11"]
    assert result["with_unemployment"] == {**without, "includes_unemployment": True}
    assert result["disclaimer"] == "Estimate only, not financial advice."
    again = client.post("/api/money/runway", json={}).json()
    assert again == result


def test_can_wait_bill_does_not_change_runway(client: TestClient) -> None:
    ready(client)
    add_bill(client)
    before = client.post("/api/money/runway", json={}).json()
    add_bill(client, amount=900, priority="can_wait", lender="Store card")
    after = client.post("/api/money/runway", json={}).json()
    assert after["without_unemployment"] == before["without_unemployment"]
    assert client.get("/api/money").json()["bills"][1]["priority"] == "can_wait"


def test_unemployment_ending_changes_later_weeks(client: TestClient) -> None:
    save_profile(client)
    client.put("/api/money", json={"savings": 100, "week_count": 3})
    add_bill(client, amount=250)
    client.put(
        "/api/money/unemployment",
        json={"weekly_amount": 200, "start_date": MONDAY, "end_date": "2026-12-27"},
    )
    result = client.post("/api/money/runway", json={}).json()
    assert result["with_unemployment"]["weeks_covered"] == 1
    assert result["with_unemployment"]["runs_out_on"] == "2026-12-27"
    assert result["without_unemployment"]["weeks_covered"] == 0
    assert result["without_unemployment"]["runs_out_on"] == "2026-12-20"


def test_late_severance_does_not_help_earlier_weeks(client: TestClient) -> None:
    save_profile(client)
    client.put("/api/money", json={"savings": 100, "week_count": 3})
    add_bill(client, amount=150)
    client.post("/api/money/severance", json={"amount": 300, "pay_date": "2027-01-04"})
    late = client.post("/api/money/runway", json={}).json()["without_unemployment"]
    assert late["weeks_covered"] == 0
    assert late["runs_out_on"] == "2026-12-20"

    client.put("/api/money", json={"savings": 100, "week_count": 3})
    payments = client.get("/api/money").json()["severance"]
    client.delete(f"/api/money/severance/{payments[0]['id']}")
    client.post("/api/money/severance", json={"amount": 300, "pay_date": MONDAY})
    early = client.post("/api/money/runway", json={}).json()["without_unemployment"]
    assert early["weeks_covered"] > late["weeks_covered"]


def test_week_count_required(client: TestClient) -> None:
    save_profile(client)
    missing = client.post("/api/money/runway", json={})
    assert missing.status_code == 400
    invalid = client.put("/api/money", json={"savings": 10, "week_count": 0})
    assert invalid.status_code == 400


def test_money_lasts_through_chosen_weeks(client: TestClient) -> None:
    save_profile(client)
    client.put("/api/money", json={"savings": 5000, "week_count": 2})
    result = client.post("/api/money/runway", json={}).json()["without_unemployment"]
    assert result["weeks_covered"] == 2
    assert result["runs_out_on"] is None
    assert result["message"] == "Money does not run out in these weeks."


def test_what_if_does_not_change_saved_bills(client: TestClient) -> None:
    ready(client)
    bill = add_bill(client)
    paused = client.post(
        "/api/money/runway",
        json={"what_if": [{"bill_id": bill["id"], "action": "pause"}]},
    ).json()
    assert paused["without_unemployment"]["weeks_covered"] == 4
    changed = client.post(
        "/api/money/runway",
        json={"what_if": [{"bill_id": bill["id"], "action": "change", "amount": 100}]},
    ).json()
    assert changed["without_unemployment"]["weeks_covered"] == 4
    removed = client.post(
        "/api/money/runway",
        json={"what_if": [{"bill_id": bill["id"], "action": "remove"}]},
    ).json()
    assert removed["without_unemployment"]["message"] == "Money does not run out in these weeks."
    saved = client.get("/api/money").json()["bills"][0]
    assert saved["amount"] == 400
    assert saved["priority"] == "must_pay"


def test_spending_cut_and_monthly_savings(client: TestClient) -> None:
    ready(client)
    created = client.post(
        "/api/money/spendings",
        json={
            "category": "subscriptions",
            "name": "Music",
            "amount": 400,
            "frequency": "weekly",
            "paid_on": MONDAY,
            "can_cut": True,
            "counts_in_runway": True,
        },
    )
    assert created.status_code == 201
    spending_id = created.json()["id"]
    savings = client.get("/api/money/savings").json()
    assert savings["items"][0]["monthly"] == 1733.33
    before = client.post("/api/money/runway", json={}).json()["without_unemployment"]
    assert before["weeks_covered"] < 4
    client.post(f"/api/money/spendings/{spending_id}/cut")
    after = client.post("/api/money/runway", json={}).json()["without_unemployment"]
    assert after["weeks_covered"] == 4
    assert client.get("/api/money").json()["spendings"][0]["cut_confirmed"] is True


def test_uncounted_cut_leaves_runway_unchanged(client: TestClient) -> None:
    ready(client)
    add_bill(client)
    created = client.post(
        "/api/money/spendings",
        json={
            "category": "dining_out",
            "name": "Lunch",
            "amount": 40,
            "frequency": "weekly",
            "paid_on": MONDAY,
            "can_cut": True,
            "counts_in_runway": False,
        },
    ).json()
    before = client.post("/api/money/runway", json={}).json()
    client.post(f"/api/money/spendings/{created['id']}/cut")
    after = client.post("/api/money/runway", json={}).json()
    assert after == before


def test_suggestions_stay_unsaved_until_confirm(client: TestClient, fake_model) -> None:
    ready(client)
    fake_model.reply = (
        '{"suggestions":[{"target":"savings","amount":1500,'
        '"source_line":"Savings balance is $1,500.00"}]}'
    )
    upload = client.post(
        "/api/money/documents",
        files={"file": ("savings.txt", BytesIO(b"Savings balance is $1,500.00\nAccount 123456789"), "text/plain")},
    )
    assert upload.status_code == 201
    suggested = client.post(
        "/api/money/suggestions",
        json={"source": "money", "document_id": upload.json()["id"]},
    ).json()
    assert suggested["suggestions"][0]["source_line"] == "Savings balance is $1,500.00"
    assert "123456789" not in fake_model.calls[0]
    assert client.get("/api/money").json()["settings"]["savings"] == 1000

    termination = client.post(
        "/api/files",
        files={"file": ("letter.txt", BytesIO(b"Severance after tax is $800.00"), "text/plain")},
    )
    fake_model.reply = (
        '{"suggestions":[{"target":"severance_amount","amount":800,'
        '"source_line":"Severance after tax is $800.00"}]}'
    )
    from_file = client.post(
        "/api/money/suggestions",
        json={"source": "termination", "document_id": termination.json()["id"]},
    ).json()
    assert from_file["suggestions"][0]["source_line"] == "Severance after tax is $800.00"
    assert client.get("/api/money").json()["severance"] == []

    confirmed = client.post(
        "/api/money/suggestions/confirm",
        json={"target": "savings", "amount": 1500},
    )
    assert confirmed.status_code == 200
    assert client.get("/api/money").json()["settings"]["savings"] == 1500


def test_no_text_and_missing_key(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    ready(client)
    upload = client.post(
        "/api/money/documents",
        files={"file": ("scan.png", BytesIO(b"not-an-image"), "image/png")},
    )
    empty = client.post(
        "/api/money/suggestions",
        json={"source": "money", "document_id": upload.json()["id"]},
    ).json()
    assert empty["suggestions"] == []
    assert empty["message"] == "No amounts were found to suggest."

    text_file = client.post(
        "/api/money/documents",
        files={"file": ("note.txt", BytesIO(b"Savings balance is $20.00"), "text/plain")},
    )
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    missing = client.post(
        "/api/money/suggestions",
        json={"source": "money", "document_id": text_file.json()["id"]},
    )
    assert missing.status_code == 503
    assert client.post("/api/money/runway", json={}).status_code == 200


def test_explanation_uses_only_calculated_numbers(client: TestClient, fake_model) -> None:
    ready(client)
    add_bill(client)
    result = client.post("/api/money/runway", json={}).json()["without_unemployment"]
    fake_model.reply = (
        f"Weeks covered: {result['weeks_covered']}. "
        f"Money runs out on {result['runs_out_on']}."
    )
    explained = client.post("/api/money/explain")
    assert explained.status_code == 200
    assert str(result["weeks_covered"]) in explained.json()["explanation"]
    assert "123456789" not in fake_model.calls[0]

    fake_model.reply = "You will receive $9999 on 2028-01-01."
    rejected = client.post("/api/money/explain")
    assert rejected.status_code == 400


def test_hardship_draft_is_not_sent(client: TestClient, fake_model) -> None:
    ready(client)
    bill = add_bill(client, lender="City Rent account 123456789")
    fake_model.reply = (
        "Alex Rivera asks City Rent to pause payments of 400.0 due 2026-12-21 "
        "for 2 months because of a layoff."
    )
    created = client.post(
        "/api/money/hardship",
        json={
            "bill_id": bill["id"],
            "reason": "layoff",
            "request_kind": "pause",
            "duration": "2 months",
        },
    )
    assert created.status_code == 200
    body = created.json()["body"]
    assert "layoff" in body
    assert "pause" in body
    assert "2 months" in body
    assert "City Rent" in body
    assert "123456789" not in fake_model.calls[0]

    fake_model.reply = "Please waive a $5000 fee."
    rejected = client.post(
        "/api/money/hardship",
        json={
            "bill_id": bill["id"],
            "reason": "layoff",
            "request_kind": "waive_fee",
            "duration": "2 months",
        },
    )
    assert rejected.status_code == 400

    edited = client.put(
        f"/api/money/hardship/{created.json()['id']}",
        json={"body": "Edited draft the user will send."},
    )
    assert edited.json()["body"] == "Edited draft the user will send."
    assert client.post("/api/money/hardship/send").status_code in {404, 405}
