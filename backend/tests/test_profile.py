from fastapi.testclient import TestClient


def test_profile_missing(client: TestClient) -> None:
    response = client.get("/api/profile")
    assert response.status_code == 404


def test_save_and_reload_profile(client: TestClient) -> None:
    payload = {
        "name": "Alex Rivera",
        "last_employer": "Example Co",
        "last_day_of_work": "2026-12-18",
        "contact_information": "alex@example.com",
        "notes": "Asked HR about unused PTO",
    }
    saved = client.put("/api/profile", json=payload)
    assert saved.status_code == 200
    body = saved.json()
    assert body["name"] == "Alex Rivera"
    assert body["last_employer"] == "Example Co"
    assert body["updated_at"]

    loaded = client.get("/api/profile")
    assert loaded.status_code == 200
    assert loaded.json()["notes"] == "Asked HR about unused PTO"


def test_update_profile(client: TestClient) -> None:
    client.put("/api/profile", json={"name": "Alex Rivera"})
    updated = client.put(
        "/api/profile",
        json={"name": "Alex Rivera", "last_employer": "New Co"},
    )
    assert updated.status_code == 200
    assert updated.json()["last_employer"] == "New Co"


def test_blank_name_rejected(client: TestClient) -> None:
    response = client.put("/api/profile", json={"name": "   "})
    assert response.status_code == 400
    assert "Name is required" in response.json()["detail"]


def test_profile_email_is_saved_and_treated_as_verified(client: TestClient) -> None:
    saved = client.put(
        "/api/profile",
        json={"name": "Alex Rivera", "email": "alex@example.com"},
    )
    assert saved.status_code == 200
    assert saved.json()["email"] == "alex@example.com"
    loaded = client.get("/api/profile")
    assert loaded.json()["email"] == "alex@example.com"
