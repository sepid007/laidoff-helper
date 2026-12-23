from fastapi.testclient import TestClient

from backend.app import db
from backend.tests.conftest import save_profile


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
        "/api/journals/2026-12-24",
        json={"body": " ".join(["word"] * 1001)},
        headers=headers,
    )
    assert too_long.status_code == 400

    blank = client.put("/api/journals/2026-12-24", json={"body": "  "}, headers=headers)
    assert blank.status_code == 400

    reset = client.post("/api/journals/reset")
    assert reset.status_code == 204
    status = client.get("/api/journals/status")
    assert status.json() == {"configured": False}
    with db.connect() as connection:
        count = connection.execute("SELECT COUNT(*) AS count FROM journals").fetchone()
    assert count["count"] == 0
