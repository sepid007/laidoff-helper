from fastapi.testclient import TestClient

from backend.app import db
from backend.app.accounts import Account
from backend.tests.conftest import OWNER_EMAIL, PASSWORD, client_for, save_profile


def test_journals_require_a_profile(client: TestClient) -> None:
    response = client.get("/api/journals/status")
    assert response.status_code == 403


def test_journal_password_and_daily_entry(client: TestClient) -> None:
    save_profile(client)
    status = client.get("/api/journals/status")
    assert status.status_code == 200
    assert status.json() == {"configured": False}

    blank = client.post("/api/journals/setup", json={"password": "   "})
    assert blank.status_code == 400

    created = client.post("/api/journals/setup", json={"password": "quiet-harbor"})
    assert created.status_code == 201
    assert "quiet-harbor" not in created.text

    again = client.post("/api/journals/setup", json={"password": "other-secret"})
    assert again.status_code == 409

    locked = client.get("/api/journals")
    assert locked.status_code == 401

    wrong = client.post("/api/journals/unlock", json={"password": "wrong-secret"})
    assert wrong.status_code == 401

    unlocked = client.post("/api/journals/unlock", json={"password": "quiet-harbor"})
    assert unlocked.status_code == 200
    token = unlocked.json()["token"]
    headers = {"X-Journal-Token": token}

    saved = client.put(
        "/api/journals/2026-12-23",
        json={"body": "Called references today"},
        headers=headers,
    )
    assert saved.status_code == 200
    assert saved.json()["entry_date"] == "2026-12-23"
    assert saved.json()["body"] == "Called references today"
    assert saved.json()["word_count"] == 3

    listed = client.get("/api/journals", headers=headers)
    assert listed.status_code == 200
    assert listed.json()["journals"][0]["body"] == "Called references today"

    with db.connect() as connection:
        row = connection.execute("SELECT * FROM journals WHERE entry_date = '2026-12-23'").fetchone()
        lock = connection.execute("SELECT * FROM journal_lock WHERE id = 1").fetchone()
    assert row is not None
    assert "Called references today" not in row["ciphertext"]
    assert row["nonce"]
    assert row["tag"]
    assert row["word_count"] == 3
    assert row["updated_at"]
    assert lock is not None
    assert lock["salt"]
    assert lock["verifier"]
    assert lock["updated_at"]
    assert "quiet-harbor" not in lock["verifier"]


def test_journal_word_limit_and_reset(client: TestClient) -> None:
    save_profile(client)
    client.post("/api/journals/setup", json={"password": "quiet-harbor"})
    token = client.post("/api/journals/unlock", json={"password": "quiet-harbor"}).json()["token"]
    headers = {"X-Journal-Token": token}

    ok = client.put(
        "/api/journals/2026-12-23",
        json={"body": " ".join(["word"] * 1000)},
        headers=headers,
    )
    assert ok.status_code == 200
    assert ok.json()["word_count"] == 1000

    too_long = client.put(
        "/api/journals/2026-12-22",
        json={"body": " ".join(["word"] * 1001), "local_today": "2026-12-23"},
        headers=headers,
    )
    assert too_long.status_code == 400

    blank = client.put(
        "/api/journals/2026-12-23",
        json={"body": "  ", "local_today": "2026-12-23"},
        headers=headers,
    )
    assert blank.status_code == 204
    assert client.get("/api/journals", headers=headers).json()["journals"] == []

    reset = client.post("/api/journals/reset")
    assert reset.status_code == 204
    status = client.get("/api/journals/status")
    assert status.json() == {"configured": False}
    with db.connect() as connection:
        count = connection.execute("SELECT COUNT(*) AS count FROM journals").fetchone()
    assert count["count"] == 0


def _headers(client: TestClient) -> dict:
    save_profile(client)
    client.post("/api/journals/setup", json={"password": "quiet-harbor"})
    token = client.post("/api/journals/unlock", json={"password": "quiet-harbor"}).json()["token"]
    return {"X-Journal-Token": token}


def test_each_day_keeps_its_own_entry(client: TestClient) -> None:
    headers = _headers(client)
    first = client.put(
        "/api/journals/2026-12-22",
        json={"body": "Earlier day", "local_today": "2026-12-23"},
        headers=headers,
    )
    second = client.put(
        "/api/journals/2026-12-23",
        json={"body": "Today", "local_today": "2026-12-23"},
        headers=headers,
    )
    assert first.status_code == 200
    assert second.status_code == 200
    listed = client.get("/api/journals", headers=headers).json()["journals"]
    assert [(item["entry_date"], item["body"]) for item in listed] == [
        ("2026-12-23", "Today"),
        ("2026-12-22", "Earlier day"),
    ]


def test_update_delete_and_refuse_future_dates(client: TestClient) -> None:
    headers = _headers(client)
    client.put(
        "/api/journals/2026-12-22",
        json={"body": "Earlier day", "local_today": "2026-12-23"},
        headers=headers,
    )
    updated = client.put(
        "/api/journals/2026-12-22",
        json={"body": "Earlier day, revised", "local_today": "2026-12-23"},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["body"] == "Earlier day, revised"

    future = client.put(
        "/api/journals/2026-12-24",
        json={"body": "Tomorrow", "local_today": "2026-12-23"},
        headers=headers,
    )
    assert future.status_code == 400

    locked = client.delete("/api/journals/2026-12-22")
    assert locked.status_code == 401

    deleted = client.delete("/api/journals/2026-12-22", headers=headers)
    assert deleted.status_code == 204
    assert client.get("/api/journals", headers=headers).json()["journals"] == []


def test_existing_journal_text_keeps_its_date(client: TestClient) -> None:
    headers = _headers(client)
    saved = client.put(
        "/api/journals/2026-12-20",
        json={"body": "Already written", "local_today": "2026-12-23"},
        headers=headers,
    )
    assert saved.status_code == 200
    listed = client.get("/api/journals", headers=headers).json()["journals"]
    assert listed[0]["entry_date"] == "2026-12-20"
    assert listed[0]["body"] == "Already written"


def test_existing_undated_journal_text_is_assigned_a_date(client: TestClient) -> None:
    headers = _headers(client)
    from backend.app.api.journals import _sessions
    from backend.app.journal_crypto import encrypt

    ciphertext, nonce, tag = encrypt(_sessions[headers["X-Journal-Token"]].key, "unknown", "Already written")
    db.save_journal_row(
        {
            "entry_date": "unknown",
            "ciphertext": ciphertext,
            "nonce": nonce,
            "tag": tag,
            "word_count": 2,
            "updated_at": "2026-12-20T12:00:00+00:00",
        }
    )
    listed = client.get("/api/journals", headers=headers)
    assert listed.status_code == 200
    journals = listed.json()["journals"]
    assert len(journals) == 1
    assert journals[0]["body"] == "Already written"
    assert journals[0]["entry_date"] == "2026-12-20"


def test_a_journal_token_works_only_for_its_login(client: TestClient, second_client: TestClient, owner: Account) -> None:
    headers = _headers(client)
    other_browser = client_for(owner)
    locked = {"detail": "Journals are locked"}
    for browser in (second_client, other_browser):
        if browser is second_client:
            save_profile(browser)
        answer = browser.get("/api/journals", headers=headers)
        assert (answer.status_code, answer.json()) == (401, locked)
    assert client.get("/api/journals", headers=headers).status_code == 200

    client.post("/api/auth/login", json={"email": OWNER_EMAIL, "password": PASSWORD})
    assert client.get("/api/journals", headers=headers).json() == locked


def test_logging_out_locks_the_journals(client: TestClient) -> None:
    from backend.app.api import journals

    token = _headers(client)["X-Journal-Token"]
    assert token in journals._sessions
    client.post("/api/auth/logout")
    assert token not in journals._sessions


def test_resetting_journals_leaves_other_people_unlocked(client: TestClient, second_client: TestClient) -> None:
    mine, theirs = _headers(client), _headers(second_client)
    assert client.post("/api/journals/reset").status_code == 204
    assert client.get("/api/journals", headers=mine).status_code == 401
    assert second_client.get("/api/journals", headers=theirs).status_code == 200
