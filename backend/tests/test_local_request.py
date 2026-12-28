from fastapi.testclient import TestClient

from backend.app.local_request import host_allowed, origin_allowed, request_allowed
from backend.app.main import app
from backend.tests.conftest import save_profile


def test_local_hosts_and_origins_are_allowed() -> None:
    assert host_allowed("127.0.0.1:8000")
    assert host_allowed("localhost:5173")
    assert host_allowed("[::1]:8000")
    assert origin_allowed(None)
    assert origin_allowed("http://127.0.0.1:5173")
    assert origin_allowed("http://localhost:8000")
    assert request_allowed("127.0.0.1:8000", "http://127.0.0.1:5173")


def test_foreign_hosts_and_origins_are_rejected() -> None:
    assert not host_allowed("evil.example")
    assert not host_allowed("192.168.1.10:8000")
    assert not host_allowed("127.0.0.1:9999")
    assert not origin_allowed("https://evil.example")
    assert not origin_allowed("http://evil.example")
    assert not origin_allowed("http://127.0.0.1:9999")


def test_app_rejects_foreign_host_and_origin(client: TestClient) -> None:
    save_profile(client)
    foreign_host = client.get("/", headers={"Host": "evil.example"})
    assert foreign_host.status_code == 403
    assert "local address" in foreign_host.json()["detail"]

    foreign_origin = client.get("/api/checklist", headers={"Origin": "https://evil.example"})
    assert foreign_origin.status_code == 403

    local = client.get("/api/checklist", headers={"Origin": "http://127.0.0.1:5173"})
    assert local.status_code == 200

    bare = TestClient(app, base_url="http://127.0.0.1:8000")
    assert bare.get("/").status_code == 200
