import asyncio
import logging
import re
import sqlite3
from datetime import timedelta
from statistics import median
from time import perf_counter

import pytest
from fastapi.testclient import TestClient

from backend.app import accounts
from backend.app.main import app
from backend.tests.conftest import BASE_URL, OTHER_EMAIL, OWNER_EMAIL, PASSWORD, FakeMailbox, client_for, new_client
from backend.tests.test_journals import _headers as unlocked_journals

EMAIL = "casey@example.com"


def sign_up(client: TestClient, email: str = EMAIL, password: str = PASSWORD):
    return client.post("/api/auth/signup", json={"email": email, "password": password})


def log_in(client: TestClient, email: str = EMAIL, password: str = PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def signed_in(client: TestClient) -> bool:
    return client.get("/api/auth/session").json()["signed_in"]


def rows(sql: str) -> list[tuple]:
    connection = sqlite3.connect(accounts.accounts_path())
    try:
        return connection.execute(sql).fetchall()
    finally:
        connection.close()


# Signup and login without email


def test_signup_works_at_once_without_email(signed_out_client: TestClient, mailbox) -> None:
    assert signed_out_client.get("/api/auth/session").json() == {"signed_in": False, "email_enabled": False}
    response = sign_up(signed_out_client)
    assert response.status_code == 201
    assert response.json() == {"signed_in": True}
    assert signed_out_client.get("/api/auth/session").json() == {
        "signed_in": True,
        "email_enabled": False,
        "email": EMAIL,
        "is_demo": False,
    }
    assert signed_out_client.get("/api/profile").status_code == 404
    assert mailbox.messages == []


def test_the_session_cookie_is_protected(signed_out_client: TestClient) -> None:
    cookie = sign_up(signed_out_client).headers["set-cookie"].lower()
    assert cookie.startswith("dorood_session=")
    assert "httponly" in cookie
    assert "samesite=strict" in cookie
    assert "path=/" in cookie
    assert "domain=" not in cookie


@pytest.mark.parametrize("email", ["", "   ", "casey", "casey@", "@example.com", "a b@example.com"])
def test_signup_needs_a_valid_email(signed_out_client: TestClient, email: str) -> None:
    response = sign_up(signed_out_client, email)
    assert response.status_code == 400
    assert response.json() == {"detail": "Enter a valid email address."}


@pytest.mark.parametrize(
    ("password", "message"),
    [
        ("", "Use at least 12 characters."),
        ("short stone", "Use at least 12 characters."),
        ("password1234", "That password is too common. Choose another."),
        ("PassWord1234", "That password is too common. Choose another."),
        ("aaaaaaaaaaaa", "That password is too common. Choose another."),
        ("121212121212", "That password is too common. Choose another."),
        (EMAIL, "That password is too common. Choose another."),
        ("long words " * 200, "Use at most 1,024 characters."),
    ],
)
def test_weak_passwords_are_refused(signed_out_client: TestClient, password: str, message: str) -> None:
    response = sign_up(signed_out_client, password=password)
    assert response.status_code == 400
    assert response.json() == {"detail": message}
    assert rows("SELECT count(*) FROM user") == [(0,)]


def test_missing_fields_do_not_repeat_the_password(signed_out_client: TestClient) -> None:
    response = signed_out_client.post("/api/auth/login", json={"password": PASSWORD})
    assert response.status_code in (400, 401, 422)
    assert PASSWORD not in response.text


def test_letter_case_and_outside_spaces_do_not_matter(signed_out_client: TestClient) -> None:
    assert sign_up(signed_out_client, "  Casey@Example.com ").status_code == 201
    again = sign_up(new_client(), "CASEY@example.com")
    assert again.status_code == 409
    assert again.json() == {"detail": "This account could not be created. If you already have one, log in."}
    assert log_in(new_client(), " CASEY@EXAMPLE.COM ").status_code == 200


def test_passwords_with_spaces_and_other_characters_work(signed_out_client: TestClient) -> None:
    password = "  گفتگو با دوست 🌿  "
    assert sign_up(signed_out_client, password=password).status_code == 201
    assert log_in(new_client(), password=password).status_code == 200
    assert log_in(new_client(), password=password.strip()).status_code == 401


def test_the_password_is_saved_only_as_an_argon2id_hash(
    signed_out_client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    sign_up(signed_out_client)
    log_in(new_client())
    log_in(new_client(), password="another wrong one")
    assert rows("SELECT hashed_password FROM user")[0][0].startswith("$argon2id$")
    for path in accounts.accounts_path().parent.rglob("*"):
        if path.is_file():
            assert PASSWORD.encode() not in path.read_bytes()
    assert PASSWORD not in caplog.text
    assert "another wrong one" not in caplog.text
    session = signed_out_client.cookies["dorood_session"]
    assert session not in caplog.text


def test_wrong_password_and_unknown_address_look_the_same(client: TestClient) -> None:
    wrong = log_in(new_client(), OWNER_EMAIL, "not the right one")
    unknown = log_in(new_client(), "nobody@example.com", "not the right one")
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.content == unknown.content
    assert wrong.json() == {"detail": "Email or password is incorrect."}
    assert "set-cookie" not in wrong.headers


def test_logging_in_again_replaces_the_session(client: TestClient) -> None:
    old = client.cookies["dorood_session"]
    assert log_in(client, OWNER_EMAIL).status_code == 200
    copy = new_client()
    copy.cookies.set("dorood_session", old)
    assert signed_in(client)
    assert not signed_in(copy)


# Logout and expiry


def copy_of(client: TestClient) -> TestClient:
    copy = new_client()
    copy.cookies.set("dorood_session", client.cookies["dorood_session"])
    return copy


def age_session(column: str, age: timedelta) -> None:
    connection = sqlite3.connect(accounts.accounts_path())
    with connection:
        connection.execute(f"UPDATE accesstoken SET {column} = ?", ((accounts.now() - age).strftime("%Y-%m-%d %H:%M:%S.%f"),))
    connection.close()


def test_a_copied_session_stops_working_after_logout(client: TestClient, owner: accounts.Account) -> None:
    copy, other_browser = copy_of(client), client_for(owner)
    assert signed_in(copy)
    response = client.post("/api/auth/logout")
    assert response.status_code == 204
    assert "max-age=0" in response.headers["set-cookie"].lower()
    assert not signed_in(copy)
    assert copy.get("/api/profile").status_code == 401
    assert signed_in(other_browser)


@pytest.mark.parametrize(
    ("column", "limit"),
    [("last_used_at", timedelta(days=7)), ("created_at", timedelta(days=30))],
)
def test_sessions_end_at_each_limit(client: TestClient, column: str, limit: timedelta) -> None:
    age_session(column, limit - timedelta(minutes=1))
    assert signed_in(client)
    age_session(column, limit + timedelta(minutes=1))
    assert not signed_in(client)
    assert client.get("/api/profile").status_code == 401


def test_use_extends_the_7_days_but_not_the_30(client: TestClient) -> None:
    age_session("created_at", timedelta(days=29))
    age_session("last_used_at", timedelta(days=6))
    created = rows("SELECT created_at FROM accesstoken")
    assert signed_in(client)
    assert rows("SELECT created_at FROM accesstoken") == created
    last_used = rows("SELECT last_used_at FROM accesstoken")[0][0]
    assert last_used > (accounts.now() - timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M:%S")
    age_session("created_at", timedelta(days=30, minutes=1))
    assert not signed_in(client)


# Login limits


def fail(times: int, email: str = OWNER_EMAIL) -> list:
    return [log_in(new_client(), email, "not the right one") for _ in range(times)]


def move_clock(monkeypatch: pytest.MonkeyPatch, forward: timedelta) -> None:
    real = accounts.now
    monkeypatch.setattr(accounts, "now", lambda: real() + forward)


@pytest.mark.parametrize("email", [OWNER_EMAIL, "nobody@example.com"])
def test_five_failures_pause_an_address(client: TestClient, monkeypatch, email: str) -> None:
    assert [answer.status_code for answer in fail(5, email)] == [401] * 5
    refused = log_in(new_client(), email)  # The right password is refused too
    assert refused.status_code == 429
    assert refused.json() == {"detail": "Too many attempts. Try again in 15 minutes."}
    assert 0 < int(refused.headers["retry-after"]) <= 15 * 60
    assert log_in(new_client(), "someone.else@example.com").status_code == 401

    move_clock(monkeypatch, timedelta(minutes=14))
    assert log_in(new_client(), email).status_code == 429
    move_clock(monkeypatch, timedelta(minutes=2))
    assert log_in(new_client(), email).status_code == (200 if email == OWNER_EMAIL else 401)


def test_twenty_failures_pause_a_source(client: TestClient) -> None:
    for number in range(20):
        assert fail(1, f"person{number}@example.com")[0].status_code == 401
    assert log_in(new_client(), OWNER_EMAIL).status_code == 429


def test_logging_in_clears_the_count_for_the_address(client: TestClient) -> None:
    fail(4)
    assert log_in(new_client(), OWNER_EMAIL).status_code == 200
    assert [answer.status_code for answer in fail(5)] == [401] * 5


def test_the_limit_is_kept_after_a_restart(owner: accounts.Account, mailbox) -> None:
    with TestClient(app, base_url=BASE_URL):
        fail(5)
    with TestClient(app, base_url=BASE_URL):
        assert log_in(new_client(), OWNER_EMAIL).status_code == 429


def typical_time(request, times: int = 50) -> float:
    taken = []
    for _ in range(times):
        start = perf_counter()
        request()
        taken.append(perf_counter() - start)
    return median(taken)


@pytest.mark.timing
def test_response_times_do_not_reveal_an_address(client: TestClient, email_on, monkeypatch) -> None:
    """Rerun alone if the computer was busy: pytest -m timing"""
    for name in ("MAX_FAILURES_PER_EMAIL", "MAX_FAILURES_PER_SOURCE", "MAX_EMAILS_PER_HOUR"):
        monkeypatch.setattr(accounts, name, 10_000)
    browser = new_client()
    new_address = iter(range(1000))
    for known, unknown in (
        (lambda: log_in(browser, OWNER_EMAIL, "not the right one"), lambda: log_in(browser, "nobody@example.com", "not the right one")),
        (lambda: ask_for_reset(browser, OWNER_EMAIL), lambda: ask_for_reset(browser, "nobody@example.com")),
        (lambda: sign_up(browser, OWNER_EMAIL), lambda: sign_up(browser, f"new{next(new_address)}@example.com")),
    ):
        assert abs(typical_time(known) - typical_time(unknown)) < 0.1


# Signup with email


@pytest.fixture()
def email_on(server, monkeypatch: pytest.MonkeyPatch) -> None:
    """The fake mailbox receives everything, so nothing is sent."""
    monkeypatch.setenv("RESEND_API_KEY", "made-up")


def link_token(message: dict[str, str]) -> str:
    found = re.search(r"http://127\.0\.0\.1:5173/#(?:confirm|reset)\?token=(\S+)", message["text"])
    assert found
    return found.group(1)


def confirm(client: TestClient, token: str, password: str = PASSWORD):
    return client.post("/api/auth/confirm", json={"token": token, "password": password})


def test_signup_answers_the_same_for_new_and_registered_addresses(
    client: TestClient, email_on, mailbox: FakeMailbox
) -> None:
    registered = sign_up(new_client(), OWNER_EMAIL, "a different long one")
    new = sign_up(new_client())
    assert registered.status_code == new.status_code == 202
    assert registered.content == new.content
    assert new.json() == {"detail": "Check your email to finish creating your account."}
    assert "set-cookie" not in new.headers and "set-cookie" not in registered.headers
    assert [(message["to"], message["subject"]) for message in mailbox.messages] == [
        (OWNER_EMAIL, "You already have a Dorood account"),
        (EMAIL, "Confirm your email for Dorood"),
    ]
    assert "token=" not in mailbox.messages[0]["text"]
    assert all("only on the computer where Dorood is running" in message["text"] for message in mailbox.messages)
    assert log_in(new_client(), OWNER_EMAIL).status_code == 200


def test_confirming_needs_the_link_and_the_password(email_on, mailbox: FakeMailbox) -> None:
    browser = new_client()
    sign_up(browser)
    waiting = log_in(browser)
    assert waiting.status_code == 401
    assert waiting.json() == {"detail": "Email or password is incorrect."}

    token = link_token(mailbox.messages[0])
    message = {"detail": "This link or password is not valid. Sign up again to get a new link."}
    for refused in (confirm(browser, token, "not the right one"), confirm(browser, "made-up"), confirm(browser, token + "x")):
        assert (refused.status_code, refused.json()) == (400, message)
    done = confirm(browser, token)
    assert (done.status_code, done.json()) == (200, {"signed_in": True})
    assert signed_in(browser)
    assert confirm(new_client(), token).json() == message
    assert log_in(new_client()).status_code == 200


def make_older(monkeypatch: pytest.MonkeyPatch, name: str, send) -> None:
    """Links are timed in whole seconds, so two sent within one second would be identical."""
    with monkeypatch.context() as patched:
        patched.setattr(accounts.UserManager, name, getattr(accounts.UserManager, name) - 60)
        send()


def test_signing_up_again_replaces_the_link_and_password(email_on, mailbox: FakeMailbox, monkeypatch) -> None:
    make_older(
        monkeypatch,
        "verification_token_lifetime_seconds",
        lambda: sign_up(new_client(), password="the first long one"),
    )
    sign_up(new_client(), password="the second long one")
    first, second = map(link_token, mailbox.messages)
    assert confirm(new_client(), first, "the first long one").status_code == 400
    assert confirm(new_client(), first, "the second long one").status_code == 400
    assert confirm(new_client(), second, "the first long one").status_code == 400
    assert confirm(new_client(), second, "the second long one").status_code == 200


def test_an_expired_confirmation_link_is_refused(email_on, mailbox: FakeMailbox, monkeypatch) -> None:
    assert accounts.UserManager.verification_token_lifetime_seconds == 24 * 60 * 60
    monkeypatch.setattr(accounts.UserManager, "verification_token_lifetime_seconds", -1)
    sign_up(new_client())
    assert confirm(new_client(), link_token(mailbox.messages[0])).status_code == 400


def test_wrong_passwords_on_a_link_count_toward_the_limit(email_on, mailbox: FakeMailbox) -> None:
    sign_up(new_client())
    token = link_token(mailbox.messages[0])
    for _ in range(5):
        assert confirm(new_client(), token, "not the right one").status_code == 400
    assert confirm(new_client(), token).status_code == 429


@pytest.mark.parametrize("email", [EMAIL, OWNER_EMAIL])
def test_three_emails_an_hour(client: TestClient, email_on, mailbox: FakeMailbox, monkeypatch, email: str) -> None:
    answers = {sign_up(new_client(), email).content for _ in range(5)}
    assert len(answers) == 1
    assert len(mailbox.messages) == 3
    move_clock(monkeypatch, timedelta(minutes=61))
    sign_up(new_client(), email)
    assert len(mailbox.messages) == 4


def test_links_and_addresses_are_not_logged(
    client: TestClient, email_on, mailbox: FakeMailbox, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    sign_up(new_client())
    ask_for_reset(new_client(), OWNER_EMAIL)
    mailbox.fail_next = True
    sign_up(new_client(), "lost@example.com")
    confirm(new_client(), link_token(mailbox.messages[0]))
    use_link(new_client(), link_token(mailbox.messages[1]))
    assert "An account email could not be sent (RuntimeError)" in caplog.text
    for message in mailbox.messages:
        assert link_token(message) not in caplog.text
    assert "lost@example.com" not in caplog.text


# Password reset


NEW_PASSWORD = "a brand new river"
BAD_LINK = {"detail": "This link no longer works. Ask for a new one."}


def ask_for_reset(client: TestClient, email: str):
    return client.post("/api/auth/forgot-password", json={"email": email})


def use_link(client: TestClient, token: str, password: str = NEW_PASSWORD):
    return client.post("/api/auth/reset-password", json={"token": token, "password": password})


def test_asking_for_a_reset_answers_the_same_for_every_address(
    client: TestClient, email_on, mailbox: FakeMailbox
) -> None:
    answers = [ask_for_reset(new_client(), email) for email in (OWNER_EMAIL, "nobody@example.com", "not an address")]
    assert {answer.status_code for answer in answers} == {202}
    assert len({answer.content for answer in answers}) == 1
    assert answers[0].json() == {"detail": "If that address has an account, a reset link is on its way."}
    assert [message["to"] for message in mailbox.messages] == [OWNER_EMAIL]
    for _ in range(4):
        assert ask_for_reset(new_client(), OWNER_EMAIL).content == answers[0].content
    assert len(mailbox.messages) == 3


def test_without_email_every_address_gets_the_same_answer(client: TestClient, mailbox: FakeMailbox) -> None:
    for email in (OWNER_EMAIL, "nobody@example.com"):
        answer = ask_for_reset(new_client(), email)
        assert answer.status_code == 409
        assert answer.json() == {"detail": "Email is not set up. Reset the password with a command on this computer."}
    assert mailbox.messages == []


def test_a_reset_link_works_once_and_ends_every_session(
    client: TestClient, owner: accounts.Account, email_on, mailbox: FakeMailbox
) -> None:
    unlocked_journals(client)
    browsers = [client, client_for(owner)]
    fail(5)
    ask_for_reset(new_client(), OWNER_EMAIL)
    token = link_token(mailbox.messages[0])

    weak = use_link(new_client(), token, "short")
    assert (weak.status_code, weak.json()) == (400, {"detail": "Use at least 12 characters."})
    assert all(signed_in(browser) for browser in browsers)

    done = use_link(new_client(), token)
    assert (done.status_code, done.json()) == (200, {"detail": "Your password was changed. Log in with the new one."})
    assert "set-cookie" not in done.headers
    assert not any(signed_in(browser) for browser in browsers)
    assert (use_link(new_client(), token).status_code, use_link(new_client(), token).json()) == (400, BAD_LINK)

    assert log_in(new_client(), OWNER_EMAIL).status_code == 401
    browser = new_client()
    assert log_in(browser, OWNER_EMAIL, NEW_PASSWORD).status_code == 200  # The login limit was cleared
    assert browser.post("/api/journals/unlock", json={"password": "quiet-harbor"}).status_code == 200


def test_older_changed_and_expired_reset_links_are_refused(
    client: TestClient, email_on, mailbox: FakeMailbox, monkeypatch
) -> None:
    assert accounts.UserManager.reset_password_token_lifetime_seconds == 60 * 60
    make_older(
        monkeypatch, "reset_password_token_lifetime_seconds", lambda: ask_for_reset(new_client(), OWNER_EMAIL)
    )
    ask_for_reset(new_client(), OWNER_EMAIL)
    older, newest = map(link_token, mailbox.messages)
    for token in (older, newest + "x", "", "made-up"):
        assert use_link(new_client(), token).json() == BAD_LINK
    monkeypatch.setattr(accounts.UserManager, "reset_password_token_lifetime_seconds", -1)
    ask_for_reset(new_client(), OWNER_EMAIL)
    assert use_link(new_client(), link_token(mailbox.messages[2])).json() == BAD_LINK
    assert use_link(new_client(), newest).json() == BAD_LINK
    assert log_in(new_client(), OWNER_EMAIL).status_code == 200


def test_a_confirmation_link_cannot_reset_a_password(email_on, mailbox: FakeMailbox) -> None:
    sign_up(new_client())
    assert use_link(new_client(), link_token(mailbox.messages[0])).json() == BAD_LINK


def test_a_reset_link_finishes_a_waiting_account(email_on, mailbox: FakeMailbox) -> None:
    sign_up(new_client())
    ask_for_reset(new_client(), EMAIL)
    assert use_link(new_client(), link_token(mailbox.messages[1])).status_code == 200
    assert log_in(new_client(), password=NEW_PASSWORD).status_code == 200


def test_a_reset_changes_only_that_account(client: TestClient, second_client: TestClient) -> None:
    asyncio.run(accounts.reset_by_command(OWNER_EMAIL, NEW_PASSWORD))
    assert not signed_in(client)
    assert signed_in(second_client)
    assert log_in(new_client(), OTHER_EMAIL).status_code == 200
