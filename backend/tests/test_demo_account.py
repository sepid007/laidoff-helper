import asyncio
import re
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from backend.app import accounts, accounts_cli, agent_web, db, demo_account, demo_data, jobs_agent, money_ai, reminder_job
from backend.app.current_user import as_user
from backend.app.main import app
from backend.tests.conftest import BASE_URL, PASSWORD, FakeMailbox, client_for
from backend.tests.filled_user import fill, snapshot


def run(monkeypatch: pytest.MonkeyPatch, *arguments: str, passwords: tuple[str, ...] = (PASSWORD, PASSWORD)) -> int:
    answers = iter(passwords)
    monkeypatch.setattr("getpass.getpass", lambda _prompt="": next(answers))
    return accounts_cli.main(["demo", *arguments])


@pytest.fixture()
def demo(data_dir, monkeypatch: pytest.MonkeyPatch, mailbox: FakeMailbox) -> accounts.Account:
    def no_credits(*_arguments, **_options):
        raise AssertionError("The demo must not use AI or web search")

    monkeypatch.setattr(money_ai, "complete", no_credits)
    monkeypatch.setattr(agent_web, "search_call", no_credits)
    monkeypatch.setattr(jobs_agent, "start_background", no_credits)
    monkeypatch.setenv("OPENAI_API_KEY", "made-up")
    assert run(monkeypatch, "create") == 0
    account = asyncio.run(demo_account.find())
    assert account is not None
    return account


def test_there_is_no_demo_until_it_is_created(data_dir, monkeypatch, capsys) -> None:
    assert asyncio.run(accounts.list_accounts()) == []
    assert run(monkeypatch, "reset") == 1
    assert "There is no demo account yet." in capsys.readouterr().err


def test_every_section_has_content(demo: accounts.Account) -> None:
    with TestClient(app, base_url=BASE_URL):
        client = client_for(demo)
        assert client.get("/api/auth/session").json()["is_demo"] is True
        assert client.get("/api/profile").json()["name"] == demo_data.NAME
        assert len(client.get("/api/files").json()["files"]) == 2
        assert len(client.get("/api/checklist").json()["tasks"]) == 6
        unlocked = client.post("/api/journals/unlock", json={"password": PASSWORD}).json()
        entries = client.get("/api/journals", headers={"X-Journal-Token": unlocked["token"]}).json()["journals"]
        assert len(entries) == 3
        assert len(client.get("/api/events").json()["events"]) >= 4
        assert len(client.get("/api/people").json()["people"]) == 4
        assert client.post("/api/money/runway", json={}).json()["with_unemployment"]["weeks_covered"] > 0
        jobs = {job["company"]: job for job in client.get("/api/jobs/applications").json()["applications"]}
        assert {job["status"] for job in jobs.values()} == {"Saved", "Applied", "Interview", "Rejected"}
        agent = client.get(f"/api/jobs/applications/{jobs['Fernwick Transit']['id']}/agent").json()
        assert agent["running"] is None
        assert agent["fit"]["total"] == 90
        assert {result["result"] for result in agent["fit_checks"].values()} == {"no_conflict"}
        kinds = {item["kind"] for item in agent["items"]}
        assert {"research", "cover_letter", "comparison", "people_known", "recruiter", "practice_questions"} <= kinds
        letter = next(item for item in agent["items"] if item["kind"] == "cover_letter")
        assert letter["text"].endswith("Oakland, CA")
        assert demo_data.NAME in letter["text"]
        assert len(client.get("/api/jobs/resumes").json()["resumes"]) == 1
        assert client.get("/api/jobs/edd").json()["weeks"]


def test_the_cover_letter_can_be_approved_and_downloaded(demo: accounts.Account) -> None:
    with TestClient(app, base_url=BASE_URL):
        client = client_for(demo)
        with as_user(demo.id):
            letter = next(
                item
                for job in db.list_applications()
                for item in db.list_agent_items(job["id"])
                if item["kind"] == "cover_letter"
            )
        assert client.patch(f"/api/jobs/agent/items/{letter['id']}", json={"action": "approve"}).status_code == 200
        assert client.get(f"/api/jobs/agent/items/{letter['id']}/cover-letter.pdf").content.startswith(b"%PDF")


def test_everything_in_it_is_made_up(demo: accounts.Account) -> None:
    text = repr(snapshot(demo.id)[0])
    for address in re.findall(r"[\w.+-]+@[\w.-]+", text):
        assert address.endswith("@example.com"), address
    for host in re.findall(r"https?://([^/\s'\"]+)", text):
        if host == "myedd.edd.ca.gov":  # The official site the app adds to certification reminders
            continue
        assert host == "example.com" or host.endswith(".example.com"), host
    for phone in re.findall(r"\b\d{3}-\d{3}-\d{4}\b", text):
        assert re.fullmatch(r"\d{3}-555-01\d\d", phone), phone


def test_the_demo_sends_no_email(demo: accounts.Account, mailbox: FakeMailbox, monkeypatch) -> None:
    monkeypatch.setenv("RESEND_API_KEY", "made-up")
    with as_user(demo.id, is_demo=True):
        reminder_job.process_due_reminders(datetime.now(timezone.utc) + timedelta(days=3, hours=-2))
    with TestClient(app, base_url=BASE_URL):
        answer = client_for(demo).post("/api/email/test")
        assert answer.status_code == 400
        assert answer.json() == {"detail": "The demo account does not send email."}
        client_for(demo).post("/api/auth/forgot-password", json={"email": demo.email})
    assert mailbox.messages == []


def test_reset_restores_the_content_and_changes_no_one_else(
    demo: accounts.Account, other: accounts.Account, monkeypatch, capsys
) -> None:
    fill(other.id, "bbb2")
    before = snapshot(other.id)
    counts = {name: len(rows) for name, rows in snapshot(demo.id)[0].items()}
    with as_user(demo.id):
        db.save_profile({"name": "Changed"})
        db.add_task("Added while recording")
        for person in db.list_people():
            db.delete_person(person["id"])

    unchanged = snapshot(demo.id)
    assert run(monkeypatch, "reset", passwords=("not the right one",)) == 1
    assert "That is not the demo password." in capsys.readouterr().err
    assert snapshot(demo.id) == unchanged

    assert run(monkeypatch, "reset") == 0
    assert {name: len(rows) for name, rows in snapshot(demo.id)[0].items()} == counts
    with as_user(demo.id):
        assert db.get_profile()["name"] == demo_data.NAME
    assert snapshot(other.id) == before
    assert len(list(db.users_dir().iterdir())) == 2


def test_reset_needs_the_app_stopped_and_create_works_once(demo: accounts.Account, monkeypatch, capsys) -> None:
    with TestClient(app, base_url=BASE_URL):
        assert run(monkeypatch, "reset") == 1
    assert capsys.readouterr().err.strip() == accounts_cli.RUNNING
    assert run(monkeypatch, "create") == 1
    assert "already exists" in capsys.readouterr().err


def test_a_weak_or_mistyped_password_creates_nothing(data_dir, monkeypatch, capsys) -> None:
    assert run(monkeypatch, "create", passwords=("short", "short")) == 1
    assert "Use at least 12 characters." in capsys.readouterr().err
    assert run(monkeypatch, "create", passwords=(PASSWORD, "something else")) == 1
    assert "do not match" in capsys.readouterr().err
    assert asyncio.run(accounts.list_accounts()) == []
