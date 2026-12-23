from fastapi.testclient import TestClient

from backend.tests.conftest import save_profile


def test_root_points_to_frontend(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "http://127.0.0.1:5173" in response.text


def test_api_gets_are_not_cached(client: TestClient) -> None:
    save_profile(client)
    response = client.get("/api/checklist")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
