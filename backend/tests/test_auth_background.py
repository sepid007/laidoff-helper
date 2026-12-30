"""Agents and reminders use only the data of the person they run for."""

import asyncio
import json
import logging
import threading
from datetime import datetime, timedelta, timezone
from typing import Any

import pytest
from fastapi.testclient import TestClient
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from backend.app import accounts, agent_tracing, agent_web, db, jobs_agent, jobs_graph, main, money_ai, search_provider
from backend.app.current_user import NoCurrentUser, as_nobody, as_user, require_user_id
from backend.tests.conftest import FakeMailbox
from backend.tests.filled_user import fill
from backend.tests.test_jobs_agent import FakeWeb, FakeWriter

ABOUT = "https://northwind.example.com/about"
FACT = "Northwind makes maps for cities."
WORDS = ("aaa1", "bbb2")


class ResearchModel(BaseChatModel):
    """Runs the same steps for everyone, and records what each person's run could see."""

    turns: dict = {}
    seen: dict = {}
    masked: dict = {}
    threads: set = set()
    together: Any = None

    @property
    def _llm_type(self) -> str:
        return "two people"

    def bind_tools(self, tools: Any, **_options: Any) -> "ResearchModel":
        return self

    def _generate(self, messages, stop=None, run_manager=None, **_options) -> ChatResult:
        user = require_user_id()
        turn = self.turns[user] = self.turns.get(user, 0) + 1
        self.seen.setdefault(user, []).append("\n".join(str(message.content) for message in messages))
        self.masked[user] = agent_tracing.mask_trace(data=" / ".join(f"Contact {word}" for word in WORDS))
        self.threads.add(threading.get_ident())
        if self.together is not None:
            self.together.wait(timeout=30)
        steps = [
            {"name": "read_resume", "args": {"reason": "Compare it."}},
            {"name": "search_my_people", "args": {"query": "Northwind", "reason": "Someone may help."}},
            {"name": "search_web", "args": {"query": "Northwind company overview", "kind": "web", "reason": "Learn more."}},
            {"name": "open_page", "args": {"url": ABOUT, "reason": "Read it."}},
            {
                "name": "record_finding",
                "args": {
                    "topic": "what_it_does",
                    "statement": FACT,
                    "source": ABOUT,
                    "supporting_text": FACT,
                    "reason": "It answers the topic.",
                },
            },
        ]
        step = steps[turn - 1] if turn <= len(steps) else {"name": "finish", "args": {"reason": "Done."}}
        call = {**step, "id": f"call-{turn}", "type": "tool_call"}
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content="", tool_calls=[call]))])


@pytest.fixture()
def model(server) -> ResearchModel:
    writer, web = FakeWriter(), FakeWeb()
    chat = ResearchModel(turns={}, seen={}, masked={}, threads=set())

    def write(system: str, user: str) -> str:
        chat.seen.setdefault(require_user_id(), []).append(system + user)
        return writer(system, user)

    jobs_graph.set_chat_model(chat)
    money_ai.set_completer(write)
    agent_web.set_searcher(web.search)
    agent_web.set_reader(web.read)
    yield chat
    jobs_graph.set_chat_model(None)
    money_ai.set_completer(None)
    agent_web.set_searcher(None)
    agent_web.set_reader(None)
    jobs_agent.set_starter(None)


@pytest.fixture()
def two(owner: accounts.Account, other: accounts.Account, client: TestClient, second_client: TestClient) -> list[tuple]:
    """A and B, each with a job at Northwind, a person there, a resume, and earlier research."""
    return [
        (account, browser, word, fill(account.id, word))
        for account, browser, word in ((owner, client, WORDS[0]), (other, second_client, WORDS[1]))
    ]


def start_research(browser: TestClient, ids: dict) -> str:
    db_free = browser.get(f"/api/jobs/applications/{ids['application_id']}/agent").json()
    assert db_free["running"] is None
    answer = browser.post(f"/api/jobs/applications/{ids['application_id']}/agent/research", json={})
    assert answer.status_code == 202, answer.text
    return answer.json()["id"]


@pytest.fixture()
def ready(two: list[tuple]) -> list[tuple]:
    for account, _browser, _word, _ids in two:
        with as_user(account.id):
            db.fail_running_agent_runs("Stopped")
    return two


def everything(browser: TestClient, ids: dict, run_id: str) -> str:
    page = browser.get(f"/api/jobs/applications/{ids['application_id']}/agent")
    log = browser.get(f"/api/jobs/agent/runs/{run_id}")
    assert log.json()["state"] == "finished", log.text
    assert log.json()["research_mode"] == "agent", log.text
    return page.text + log.text


def test_research_uses_only_one_persons_data(ready, model: ResearchModel) -> None:
    jobs_agent.set_starter(lambda work: work())
    (first, browser, mine, ids), (second, _browser, theirs, _ids) = ready
    result = everything(browser, ids, start_research(browser, ids))
    seen = "\n".join(model.seen[first.id])
    assert f"Contact {mine}" in seen
    assert f"resume text {mine}" in seen
    assert FACT in result
    assert theirs not in seen + result
    assert second.id not in model.seen


def test_two_people_can_research_at_the_same_time(ready, model: ResearchModel, caplog) -> None:
    caplog.set_level(logging.DEBUG)
    model.together = threading.Barrier(2)  # Every step waits until the other person's run is at the same step
    running: list[threading.Thread] = []

    def in_a_thread(work) -> None:
        running.append(threading.Thread(target=work))
        running[-1].start()

    jobs_agent.set_starter(in_a_thread)
    runs = [start_research(browser, ids) for _account, browser, _word, ids in ready]
    for thread in running:
        thread.join(timeout=60)
        assert not thread.is_alive()
    assert len(model.threads) >= 2

    for (account, browser, mine, ids), run_id, theirs in zip(ready, runs, reversed(WORDS)):
        assert theirs not in "\n".join(model.seen[account.id])
        assert theirs not in everything(browser, ids, run_id)
        assert model.masked[account.id] == " / ".join(
            "[person]" if word == mine else f"Contact {word}" for word in WORDS
        )
    assert not any(word in caplog.text for word in WORDS)


def test_research_finishes_after_logging_out(ready, model: ResearchModel) -> None:
    waiting = []
    jobs_agent.set_starter(waiting.append)
    account, browser, _word, ids = ready[0]
    run_id = start_research(browser, ids)
    assert browser.post("/api/auth/logout").status_code == 204
    with as_nobody():
        waiting[0]()
    with as_user(account.id):
        assert db.get_agent_run(run_id)["state"] == "finished"


def test_a_job_without_a_person_opens_nothing(data_dir, caplog) -> None:
    before = sorted(data_dir.rglob("*"))
    ran = []
    with pytest.raises(NoCurrentUser):
        jobs_agent.start_background(lambda: ran.append(True))
    assert ran == []
    assert sorted(data_dir.rglob("*")) == before
    assert caplog.text == ""


def test_saved_searches_are_not_shared(owner, other, server, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAVILY_API_KEY", "made-up")
    sent = []

    def answer(_url: str, payload: dict, _timeout: float, _headers: dict) -> tuple[int, bytes]:
        sent.append(payload["query"])
        return 200, json.dumps({"results": [], "usage": {"credits": 1}}).encode()

    monkeypatch.setattr(search_provider, "_post_json", answer)
    for account, cached in ((owner, False), (owner, True), (other, False)):
        with as_user(account.id):
            assert agent_web.search_call("Northwind news", "news").cached is cached
    assert len(sent) == 2


# Reminders


def due_event(account: accounts.Account, title: str) -> None:
    from backend.app.reminder_job import sync_reminders

    starts = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(minutes=30)
    with as_user(account.id):
        event = db.save_event(
            {"event_type": "call", "title": title, "starts_at_utc": starts.isoformat(), "time_zone": "America/Los_Angeles"}
        )
        sync_reminders(event, ["1_hour"])


async def send_all() -> None:
    await main.for_each_user(main._send_reminders)


def test_each_reminder_goes_only_to_its_owner(owner, other, mailbox: FakeMailbox) -> None:
    for account, email in ((owner, "alex.mail@example.com"), (other, "blair.mail@example.com")):
        with as_user(account.id):
            db.save_profile({"name": "Someone", "email": email})
        due_event(account, f"Call for {email}")
    asyncio.run(send_all())
    assert [(message["to"], message["subject"]) for message in mailbox.messages] == [
        ("alex.mail@example.com", "Reminder: Call for alex.mail@example.com"),
        ("blair.mail@example.com", "Reminder: Call for blair.mail@example.com"),
    ]


def test_no_saved_address_means_no_email(owner, other, mailbox: FakeMailbox) -> None:
    with as_user(owner.id):
        db.save_profile({"name": "Alex"})
    with as_user(other.id):
        db.save_profile({"name": "Blair", "email": "blair.mail@example.com"})
    due_event(owner, "Private call")
    asyncio.run(send_all())
    assert mailbox.messages == []


def test_one_failure_does_not_stop_the_others(owner, other, mailbox: FakeMailbox, caplog) -> None:
    with as_user(owner.id):
        db.db_path().write_text("this is not a database, private words")
    with as_user(other.id):
        db.save_profile({"name": "Blair", "email": "blair.mail@example.com"})
    due_event(other, "Call")
    asyncio.run(send_all())
    assert [message["to"] for message in mailbox.messages] == ["blair.mail@example.com"]
    assert "failed for user" in caplog.text
    assert "private words" not in caplog.text
