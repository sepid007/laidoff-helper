import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import auth_guard
from backend.app.main import app

API_FOLDER = Path(__file__).resolve().parents[1] / "app" / "api"
OPEN = {
    ("GET", "/"),
    ("GET", "/api/auth/session"),
    ("POST", "/api/auth/signup"),
    ("POST", "/api/auth/confirm"),
    ("POST", "/api/auth/login"),
    ("POST", "/api/auth/forgot-password"),
    ("POST", "/api/auth/reset-password"),
}


def operations() -> list[tuple[str, str]]:
    return [(method.upper(), path) for path, methods in app.openapi()["paths"].items() for method in methods]


def test_every_declared_route_is_checked_here() -> None:
    declared = sum(
        len(re.findall(r"^@router\.(?:get|post|put|patch|delete)\(", path.read_text(), re.M))
        for path in API_FOLDER.glob("*.py")
    )
    assert declared > 90
    assert len(operations()) == declared + 1  # plus "/"


def test_the_open_list_is_exactly_the_agreed_one() -> None:
    assert set(auth_guard.OPEN_ROUTES) == OPEN
    assert OPEN <= set(operations())


def test_every_private_route_rejects_a_signed_out_request(signed_out_client: TestClient) -> None:
    for method, path in operations():
        if (method, path) in OPEN:
            continue
        address = re.sub(r"\{[^}]+\}", "2026-12-20", path)
        response = signed_out_client.request(method, address)
        assert response.status_code == 401, f"{method} {path}"
        assert response.json() == {"detail": "Log in to continue."}
        assert response.headers["cache-control"] == "no-store"


@pytest.mark.parametrize("address", ["/docs", "/redoc", "/openapi.json", "/docs/oauth2-redirect", "/anything", "/api"])
def test_other_addresses_need_a_session(signed_out_client: TestClient, address: str) -> None:
    assert signed_out_client.get(address).status_code == 401


@pytest.mark.parametrize(
    ("method", "address"),
    [
        ("GET", "/api/auth/session/../../profile"),
        ("GET", "/api/auth/session/"),
        ("GET", "/api/auth/login"),
        ("GET", "//api/profile"),
        ("GET", "/API/PROFILE"),
        ("GET", "/api/profile?next=/api/auth/session"),
        ("HEAD", "/api/profile"),
        ("OPTIONS", "/api/profile"),
    ],
)
def test_similar_addresses_do_not_open_private_routes(
    signed_out_client: TestClient, method: str, address: str
) -> None:
    assert signed_out_client.request(method, address).status_code == 401


def test_a_made_up_session_is_rejected(signed_out_client: TestClient) -> None:
    signed_out_client.cookies.set("dorood_session", "made-up")
    assert signed_out_client.get("/api/profile").status_code == 401


def test_the_address_check_still_comes_first(signed_out_client: TestClient) -> None:
    response = signed_out_client.get("/api/profile", headers={"Host": "evil.example"})
    assert response.status_code == 403


def test_a_session_opens_private_routes(client: TestClient) -> None:
    assert client.get("/api/profile").status_code == 404  # signed in, but no profile yet
    assert client.get("/openapi.json").status_code == 200


# Without any keys


def test_everything_else_works_without_keys(client: TestClient) -> None:
    from backend.tests.conftest import save_profile

    save_profile(client)
    assert client.post("/api/checklist/tasks", json={"title": "Call HR"}).status_code in (200, 201)
    assert client.post("/api/people", json={"name": "Priya"}).status_code in (200, 201)
    assert client.post("/api/files", files={"file": ("letter.txt", b"made up", "text/plain")}).status_code in (200, 201)
    assert client.post("/api/journals/setup", json={"password": "quiet-harbor"}).status_code == 201
    assert client.post("/api/money/bills", json={
        "amount": 100, "due_date": "2027-01-10", "frequency": "monthly", "lender": "Rent", "priority": "must_pay",
    }).status_code in (200, 201)
    job = client.post("/api/jobs/applications", json={"company": "Northwind", "position": "Analyst"})
    assert job.status_code == 201
    for path in ("events", "money", "jobs/applications", "jobs/edd", "jobs/agent/status", f"jobs/applications/{job.json()['id']}/agent"):
        assert client.get(f"/api/{path}").status_code == 200, path


def test_unavailable_features_name_the_missing_key(client: TestClient) -> None:
    from backend.app import agent_web, db, emailer

    client.put("/api/profile", json={"name": "Alex", "email": "alex@example.com"})
    prepare = client.post("/api/jobs/agent/prepare", json={"text": "Northwind is hiring an analyst."})
    assert prepare.status_code == 503
    assert "Add OPENAI_API_KEY to .env and restart Dorood." in prepare.json()["detail"]

    emailer.set_sender(None)  # Without a key it stops before sending anything
    email = client.post("/api/email/test")
    assert email.status_code == 502
    assert email.json() == {"detail": "Email is not set up. Add RESEND_API_KEY to .env and restart Dorood."}

    assert db.get_profile() is not None
    with pytest.raises(agent_web.SearchUnavailable, match="Add TAVILY_API_KEY to .env and restart Dorood."):
        agent_web.search_call("Northwind", "web")


def test_money_help_names_the_missing_key(client: TestClient) -> None:
    from backend.app import money_ai

    with pytest.raises(money_ai.MoneyHelpUnavailable, match="Add OPENAI_API_KEY to .env and restart Dorood."):
        money_ai.complete("system", "user")
