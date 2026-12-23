from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.db import init_db
from backend.app.main import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("LAIDOFF_DATA_DIR", str(tmp_path / "data"))
    init_db()
    with TestClient(app) as test_client:
        yield test_client


def save_profile(client: TestClient, name: str = "Alex Rivera") -> None:
    response = client.put("/api/profile", json={"name": name})
    assert response.status_code == 200
