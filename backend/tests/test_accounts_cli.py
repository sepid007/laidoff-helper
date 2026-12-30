import asyncio
import logging

import pytest

from backend.app import accounts, accounts_cli
from backend.tests.conftest import OWNER_EMAIL, PASSWORD, new_client
from backend.tests.test_auth_login import EMAIL, fail, log_in, sign_up, signed_in

NEW_PASSWORD = "a brand new river"


@pytest.fixture()
def reset(monkeypatch: pytest.MonkeyPatch):
    def run(email: str = OWNER_EMAIL, first: str = NEW_PASSWORD, second: str = NEW_PASSWORD) -> int:
        typed = iter((first, second))
        monkeypatch.setattr("getpass.getpass", lambda _prompt="": next(typed))
        return accounts_cli.main(["reset-password", email])

    return run


def test_it_changes_the_password_while_the_app_runs(client, reset, capsys, caplog) -> None:
    caplog.set_level(logging.DEBUG)
    fail(5)
    assert reset(" Alex@Example.com ") == 0
    shown = capsys.readouterr()
    assert shown.out.strip() == "Password changed. Log in with the new one. Every earlier login was ended."
    assert NEW_PASSWORD not in shown.out + shown.err + caplog.text
    assert not signed_in(client)
    assert log_in(new_client(), OWNER_EMAIL, PASSWORD).status_code == 401
    assert log_in(new_client(), OWNER_EMAIL, NEW_PASSWORD).status_code == 200


@pytest.mark.parametrize(
    ("typed", "message"),
    [
        ({"second": "something else entirely"}, "The passwords do not match. Nothing was changed."),
        ({"first": "short", "second": "short"}, "Use at least 12 characters."),
        ({"first": "password1234", "second": "password1234"}, "That password is too common. Choose another."),
        ({"email": "nobody@example.com"}, "No account uses that email."),
    ],
)
def test_it_explains_why_nothing_changed(client, reset, capsys, typed: dict, message: str) -> None:
    assert reset(**typed) == 1
    assert capsys.readouterr().err.strip() == message
    assert signed_in(client)
    assert log_in(new_client(), OWNER_EMAIL).status_code == 200


def test_it_makes_a_waiting_account_usable(server, reset, monkeypatch) -> None:
    monkeypatch.setenv("RESEND_API_KEY", "made-up")
    sign_up(new_client())
    assert log_in(new_client()).status_code == 401
    assert reset(EMAIL) == 0
    assert log_in(new_client(), password=NEW_PASSWORD).status_code == 200


def test_stopping_with_control_c_changes_nothing(client, monkeypatch, capsys) -> None:
    def stop(_prompt: str = "") -> str:
        raise KeyboardInterrupt

    monkeypatch.setattr("getpass.getpass", stop)
    assert accounts_cli.main(["reset-password", OWNER_EMAIL]) == 1
    assert "Nothing was changed." in capsys.readouterr().err
    assert signed_in(client)


def test_a_password_is_never_taken_from_the_command_line(data_dir, capsys) -> None:
    with pytest.raises(SystemExit):
        accounts_cli.main(["reset-password", OWNER_EMAIL, NEW_PASSWORD])
    assert asyncio.run(accounts.list_accounts()) == []
