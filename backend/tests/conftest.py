import asyncio
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import accounts, current_user, emailer
from backend.app.main import app

BASE_URL = "http://127.0.0.1:8000"
OWNER_EMAIL = "alex@example.com"
OTHER_EMAIL = "blair@example.com"
PASSWORD = "a quiet river stone"
KEYS = (
    "OPENAI_API_KEY",
    "TAVILY_API_KEY",
    "RESEND_API_KEY",
    "LANGFUSE_PUBLIC_KEY",
    "LANGFUSE_SECRET_KEY",
)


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
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "data"
    monkeypatch.setenv("LAIDOFF_DATA_DIR", str(folder))
    for name in KEYS:  # An empty value keeps the real one in .env from being loaded
        monkeypatch.setenv(name, "")
    asyncio.run(accounts.prepare())
    return folder


@pytest.fixture()
def server(data_dir: Path, mailbox: FakeMailbox) -> Iterator[None]:
    """The app is running, and no keys are set."""
    with TestClient(app, base_url=BASE_URL):
        yield


def new_client() -> TestClient:
    return TestClient(app, base_url=BASE_URL)


def client_for(account: accounts.Account) -> TestClient:
    test_client = new_client()
    test_client.cookies.set(accounts.COOKIE_NAME, asyncio.run(accounts.open_session(account.id)))
    return test_client


@pytest.fixture()
def owner(data_dir: Path) -> Iterator[accounts.Account]:
    """User A. Also the current user inside the test, for tests that call db directly."""
    account = asyncio.run(accounts.create_account(OWNER_EMAIL, PASSWORD))
    with current_user.as_user(account.id):
        yield account


@pytest.fixture()
def other(data_dir: Path) -> accounts.Account:
    """User B."""
    return asyncio.run(accounts.create_account(OTHER_EMAIL, PASSWORD))


@pytest.fixture()
def client(owner: accounts.Account, server: None) -> TestClient:
    return client_for(owner)


@pytest.fixture()
def second_client(other: accounts.Account, server: None) -> TestClient:
    return client_for(other)


@pytest.fixture()
def signed_out_client(server: None) -> TestClient:
    return new_client()


def save_profile(client: TestClient, name: str = "Alex Rivera") -> None:
    response = client.put("/api/profile", json={"name": name})
    assert response.status_code == 200
