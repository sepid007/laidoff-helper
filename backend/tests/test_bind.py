import pytest
from fastapi.testclient import TestClient

from backend.app.bind import bind_host_from_argv, require_loopback_bind


def test_default_bind_is_loopback() -> None:
    assert require_loopback_bind(["uvicorn", "backend.app.main:app"], {}) == "127.0.0.1"


@pytest.mark.parametrize("host", ["127.0.0.1", "::1", "[::1]", "localhost", "127.0.0.2"])
def test_loopback_hosts_are_allowed(host: str) -> None:
    assert require_loopback_bind(["uvicorn", "--host", host], {}) == host


@pytest.mark.parametrize("host", ["0.0.0.0", "::", "192.168.1.10", "example.com"])
def test_non_loopback_hosts_are_refused(host: str) -> None:
    with pytest.raises(SystemExit, match="Refusing to bind"):
        require_loopback_bind(["uvicorn", f"--host={host}"], {})


def test_uvicorn_host_environment_is_checked() -> None:
    assert bind_host_from_argv(["uvicorn"], {"UVICORN_HOST": "0.0.0.0"}) == "0.0.0.0"
    with pytest.raises(SystemExit, match="0.0.0.0"):
        require_loopback_bind(["uvicorn"], {"UVICORN_HOST": "0.0.0.0"})


def test_host_flag_overrides_environment() -> None:
    assert require_loopback_bind(["uvicorn", "--host", "127.0.0.1"], {"UVICORN_HOST": "0.0.0.0"}) == "127.0.0.1"


def test_app_starts_when_bind_is_loopback(client: TestClient) -> None:
    assert client.get("/").status_code == 200
