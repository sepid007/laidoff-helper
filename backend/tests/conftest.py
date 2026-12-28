from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import emailer
from backend.app.db import init_db
from backend.app.main import app


class FakeMailbox:
    def __init__(self) -> None:
        self.messages: list[dict[str, str]] = []
        self.fail_next = False

    def send(self, to_address: str, subject: str, text: str) -> None:
        if self.fail_next:
            self.fail_next = False
            raise RuntimeError("Email send failed")
        self.messages.append({"to": to_address, "subject": subject, "text": text})


@pytest.fixture()
def mailbox() -> FakeMailbox:
    box = FakeMailbox()
    emailer.set_sender(box.send)
    yield box
    emailer.set_sender(None)


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mailbox: FakeMailbox) -> TestClient:
    monkeypatch.setenv("LAIDOFF_DATA_DIR", str(tmp_path / "data"))
    init_db()
    with TestClient(app, base_url="http://127.0.0.1:8000") as test_client:
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("BRAVE_SEARCH_API_KEY", raising=False)
        monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
        monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)
        yield test_client


def save_profile(client: TestClient, name: str = "Alex Rivera") -> None:
    response = client.put("/api/profile", json={"name": name})
    assert response.status_code == 200
