"""User A cannot open, edit, or delete user B's records or files, even with the direct URL or ID."""

import io

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader

from backend.app import accounts, jobs_agent
from backend.app.main import app
from backend.tests.filled_user import JOURNAL_PASSWORD, fill, snapshot

MADE_UP = "0" * 32
EVENT = {"event_type": "reminder", "title": "Taken", "date": "2027-04-01", "time": "09:00", "time_zone": "UTC"}
BILL = {"amount": 1, "due_date": "2027-01-01", "frequency": "monthly", "lender": "Taken", "priority": "can_wait"}
SPENDING = {"category": "other", "name": "Taken", "amount": 1, "frequency": "monthly", "paid_on": "2027-01-01"}
CONTACT = {"contacted_on": "2026-12-02", "how": "Email", "result": "Replied"}
JOB = {"company": "Taken", "position": "Taken"}

# Every operation with an ID in its address: which ID to use, and a body that is otherwise valid
CASES: dict[tuple[str, str], list[tuple[str, dict | None]]] = {
    ("GET", "/api/files/{file_id}"): [("file_id", None)],
    ("DELETE", "/api/files/{file_id}"): [("file_id", None)],
    ("PATCH", "/api/checklist/tasks/{task_id}"): [("task_id", {"status": "done"})],
    ("DELETE", "/api/checklist/tasks/{task_id}"): [("task_id", None)],
    ("POST", "/api/checklist/tasks/{task_id}/notes"): [("task_id", {"body": "Taken"})],
    ("PUT", "/api/events/{event_id}"): [("event_id", EVENT)],
    ("DELETE", "/api/events/{event_id}"): [("event_id", None)],
    ("PUT", "/api/money/severance/{item_id}"): [("severance_id", {"amount": 1, "pay_date": "2027-01-01"})],
    ("DELETE", "/api/money/severance/{item_id}"): [("severance_id", None)],
    ("PUT", "/api/money/income/{item_id}"): [("income_id", {"amount": 1, "arrives_on": "2027-01-01"})],
    ("DELETE", "/api/money/income/{item_id}"): [("income_id", None)],
    ("PUT", "/api/money/bills/{item_id}"): [("bill_id", BILL)],
    ("DELETE", "/api/money/bills/{item_id}"): [("bill_id", None)],
    ("PUT", "/api/money/spendings/{item_id}"): [("spending_id", SPENDING)],
    ("DELETE", "/api/money/spendings/{item_id}"): [("spending_id", None)],
    ("POST", "/api/money/spendings/{item_id}/cut"): [("spending_id", None)],
    ("PUT", "/api/money/hardship/{item_id}"): [("draft_id", {"body": "Taken"})],
    ("GET", "/api/people/{person_id}"): [("person_id", None)],
    ("PUT", "/api/people/{person_id}"): [("person_id", {"name": "Taken"})],
    ("DELETE", "/api/people/{person_id}"): [("person_id", None)],
    ("POST", "/api/people/{person_id}/contacts"): [("person_id", CONTACT)],
    ("PUT", "/api/contacts/{contact_id}"): [("contact_id", CONTACT)],
    ("DELETE", "/api/contacts/{contact_id}"): [("contact_id", None)],
    ("POST", "/api/people/{person_id}/follow-ups"): [("person_id", {"follow_up_on": "2027-05-01"})],
    ("POST", "/api/follow-ups/{follow_up_id}/done"): [("follow_up_id", None)],
    ("PUT", "/api/follow-ups/{follow_up_id}"): [("follow_up_id", {"follow_up_on": "2027-05-01"})],
    ("GET", "/api/jobs/applications/{application_id}"): [("application_id", None)],
    ("PUT", "/api/jobs/applications/{application_id}"): [("application_id", JOB)],
    ("DELETE", "/api/jobs/applications/{application_id}"): [("application_id", None)],
    ("POST", "/api/jobs/applications/{application_id}/status"): [("application_id", {"status": "Interviewing"})],
    ("GET", "/api/jobs/resumes/{resume_id}"): [("resume_id", None)],
    ("DELETE", "/api/jobs/resumes/{resume_id}"): [("resume_id", None)],
    ("POST", "/api/jobs/resumes/{resume_id}/main"): [("resume_id", None)],
    ("GET", "/api/jobs/resumes/{resume_id}/delete-preview"): [("resume_id", None)],
    ("PUT", "/api/jobs/activities/{activity_id}"): [("activity_id", {"activity_on": "2026-12-12"})],
    ("DELETE", "/api/jobs/activities/{activity_id}"): [("activity_id", None)],
    ("GET", "/api/jobs/applications/{application_id}/agent"): [("application_id", None)],
    ("PATCH", "/api/jobs/agent/questions/{question_id}"): [("question_id", {"action": "skip"})],
    ("POST", "/api/jobs/applications/{application_id}/agent/research"): [("application_id", {})],
    ("POST", "/api/jobs/applications/{application_id}/agent/research/{section}/retry"): [("application_id", None)],
    ("POST", "/api/jobs/applications/{application_id}/agent/interview-prep"): [("application_id", {})],
    ("POST", "/api/jobs/applications/{application_id}/agent/draft"): [("application_id", None)],
    ("GET", "/api/jobs/applications/{application_id}/applied-copy"): [("application_id", None)],
    ("GET", "/api/jobs/agent/runs/{run_id}"): [("run_id", None)],
    ("POST", "/api/jobs/agent/runs/{run_id}/cancel"): [("run_id", None)],
    ("PATCH", "/api/jobs/agent/items/{item_id}"): [("item_id", {"action": "approve"})],
    ("GET", "/api/jobs/agent/items/{item_id}/cover-letter.pdf"): [("item_id", None)],
    ("GET", "/api/jobs/agent/items/{item_id}/cover-letter.docx"): [("item_id", None)],
    ("PATCH", "/api/jobs/agent/suggestions/{suggestion_id}"): [
        ("suggestion_id", {"action": "dismiss"}),
        ("followup_suggestion_id", {"action": "dismiss"}),
    ],
}
# A journal is found by its date, which is not secret, so it has its own test below
BY_DATE = {("PUT", "/api/journals/{entry_date}"), ("DELETE", "/api/journals/{entry_date}")}

# Requests that name another record in the body
LINKED = [
    ("POST", "/api/jobs/applications", "resume_id", lambda value: {**JOB, "resume_id": value}),
    ("POST", "/api/money/hardship", "bill_id", lambda value: {"bill_id": value, "reason": "x", "request_kind": "pause", "duration": "1 month"}),
    ("POST", "/api/money/runway", "bill_id", lambda value: {"what_if": [{"bill_id": value, "action": "remove"}]}),
    ("POST", "/api/money/suggestions", "document_id", lambda value: {"source": "money", "document_id": value}),
    ("POST", "/api/money/suggestions", "file_id", lambda value: {"source": "termination", "document_id": value}),
    ("POST", "/api/jobs/agent/prepare", "application_id", lambda value: {"text": "A job", "application_id": value}),
]


@pytest.fixture()
def two_users(
    client: TestClient, owner: accounts.Account, other: accounts.Account, monkeypatch: pytest.MonkeyPatch
) -> dict:
    monkeypatch.setenv("OPENAI_API_KEY", "made-up")  # Checks before the key check must not hide a leak
    jobs_agent.set_starter(lambda work: None)
    yield {"a": fill(owner.id, "aaa1"), "b": fill(other.id, "bbb2")}
    jobs_agent.set_starter(None)


def test_every_operation_with_an_id_has_a_case() -> None:
    with_ids = {
        (method.upper(), path) for path, methods in app.openapi()["paths"].items() for method in methods if "{" in path
    }
    assert with_ids == set(CASES) | BY_DATE


def test_another_users_id_works_like_a_made_up_id(client: TestClient, other: accounts.Account, two_users: dict) -> None:
    before = snapshot(other.id)
    for (method, path), cases in CASES.items():
        for name, body in cases:
            start, end = path.index("{"), path.index("}") + 1
            theirs = client.request(method, path[:start] + two_users["b"][name] + path[end:], json=body)
            made_up = client.request(method, path[:start] + MADE_UP + path[end:], json=body)
            assert theirs.status_code == 404, f"{method} {path}: {theirs.status_code} {theirs.text[:200]}"
            assert (theirs.status_code, theirs.content) == (made_up.status_code, made_up.content), f"{method} {path}"
    assert snapshot(other.id) == before


def test_the_same_cases_find_the_users_own_records(client: TestClient, two_users: dict) -> None:
    """Without this, a wrong case could answer 404 for everyone and prove nothing."""
    for (method, path), cases in CASES.items():
        if method != "GET":
            continue
        for name, _body in cases:
            start, end = path.index("{"), path.index("}") + 1
            response = client.get(path[:start] + two_users["a"][name] + path[end:])
            assert response.status_code != 404, path


@pytest.mark.parametrize(("method", "path", "name", "body"), LINKED)
def test_another_users_record_cannot_be_linked(
    client: TestClient, owner: accounts.Account, other: accounts.Account, two_users: dict, method, path, name, body
) -> None:
    before_a, before_b = snapshot(owner.id), snapshot(other.id)
    theirs = client.request(method, path, json=body(two_users["b"][name]))
    made_up = client.request(method, path, json=body(MADE_UP))
    assert theirs.status_code in (400, 404), theirs.text
    assert (theirs.status_code, theirs.content) == (made_up.status_code, made_up.content)
    assert snapshot(owner.id) == before_a
    assert snapshot(other.id) == before_b


def test_another_users_resume_and_run_cannot_be_used_on_my_job(
    client: TestClient, other: accounts.Account, two_users: dict
) -> None:
    before = snapshot(other.id)
    mine = client.post("/api/jobs/applications", json={"company": "Mine", "position": "Mine"}).json()
    address = f"/api/jobs/applications/{mine['id']}"
    changed = client.put(address, json={"company": "Mine", "position": "Mine", "resume_id": two_users["b"]["resume_id"]})
    assert changed.status_code in (400, 404)
    linked = client.put(
        address, json={"company": "Mine", "position": "Mine", "prepare_run_id": two_users["b"]["run_id"]}
    )
    assert "bbb2" not in linked.text
    research = client.post(f"{address}/agent/research", json={"resume_id": two_users["b"]["resume_id"]})
    assert research.status_code in (400, 404, 409)
    assert "bbb2" not in client.get(f"{address}/agent").text
    assert snapshot(other.id) == before


def test_lists_totals_and_exports_hold_only_my_data(client: TestClient, two_users: dict) -> None:
    lists = [
        path
        for path, methods in app.openapi()["paths"].items()
        if "get" in methods and "{" not in path and not path.startswith("/api/journals")
    ]
    assert len(lists) > 15
    everything = ""
    for path in lists:
        response = client.get(path, params={"weeks": "2026-12-06"} if "/export." in path else None)
        assert response.status_code == 200, f"{path} {response.text[:200]}"
        if path.endswith(".pdf"):
            text = "".join(page.extract_text() for page in PdfReader(io.BytesIO(response.content)).pages)
        else:
            text = response.text
        assert "bbb2" not in text, path
        for name, value in two_users["b"].items():
            assert value not in text, f"{path} shows {name}"
        everything += text
    assert "aaa1" in everything
    assert "bbb2" not in client.get("/api/people", params={"search": "bbb2"}).text
    runway = client.post("/api/money/runway", json={})
    assert runway.status_code == 200
    assert "bbb2" not in runway.text


def test_journals_stay_separate_for_the_same_date(
    client: TestClient, second_client: TestClient, other: accounts.Account, two_users: dict
) -> None:
    theirs = second_client.post("/api/journals/unlock", json={"password": JOURNAL_PASSWORD.format(tag="bbb2")})
    their_token = {"X-Journal-Token": theirs.json()["token"]}
    before = snapshot(other.id)
    body = {"body": "Taken", "local_today": "2026-12-20"}
    assert client.get("/api/journals", headers=their_token).status_code == 401
    assert client.put("/api/journals/2026-12-20", json=body, headers=their_token).status_code == 401
    assert client.delete("/api/journals/2026-12-20", headers=their_token).status_code == 401
    assert client.post("/api/journals/unlock", json={"password": JOURNAL_PASSWORD.format(tag="bbb2")}).status_code == 401

    mine = client.post("/api/journals/unlock", json={"password": JOURNAL_PASSWORD.format(tag="aaa1")})
    my_token = {"X-Journal-Token": mine.json()["token"]}
    assert client.get("/api/journals", headers=my_token).json()["journals"][0]["body"] == "journal aaa1"
    assert client.delete("/api/journals/2026-12-20", headers=my_token).status_code < 300
    assert snapshot(other.id) == before
    assert second_client.get("/api/journals", headers=their_token).json()["journals"][0]["body"] == "journal bbb2"


def test_files_have_no_public_address(client: TestClient, signed_out_client: TestClient, other: accounts.Account, two_users: dict) -> None:
    name = f"{two_users['b']['file_id']}.txt"
    for address in (f"/uploads/{name}", f"/users/{other.id}/uploads/{name}", f"/data/users/{other.id}/uploads/{name}"):
        assert client.get(address).status_code == 404
        assert signed_out_client.get(address).status_code == 401
    assert signed_out_client.get(f"/api/files/{two_users['b']['file_id']}").status_code == 401


def test_new_users_start_empty(second_client: TestClient) -> None:
    assert second_client.get("/api/profile").status_code == 404
    second_client.put("/api/profile", json={"name": "Blair"})
    assert second_client.get("/api/people").json() == {"people": []}
    assert second_client.get("/api/files").json() == {"files": []}
