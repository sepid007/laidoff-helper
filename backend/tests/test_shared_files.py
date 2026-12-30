"""What someone gets when they download Dorood: no keys, no private files, nothing of the owner's."""

import re
import subprocess
from pathlib import Path

import pytest

from backend.app import emailer

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = re.compile(r"(^|/)(\.env(\.(?!example$).*)?|accounts\.key|app\.lock|uploads/.*|backups/.*|users/.*|data/.*)$|\.(db|db-journal|db-wal|sqlite3?|pem|key)$")
KEY = re.compile(
    r"\b(sk-[A-Za-z0-9_-]{20,}|tvly-[A-Za-z0-9_-]{16,}|re_[A-Za-z0-9]{8,}_[A-Za-z0-9]{8,}|[sp]k-lf-[0-9a-f-]{20,}|AKIA[0-9A-Z]{16})"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)


def shared_files() -> list[str]:
    """Files Git tracks, and new ones it would add."""
    answer = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
    )
    if answer.returncode != 0:
        pytest.skip("This copy is not a Git repository")
    return [name for name in answer.stdout.split("\0") if name and (ROOT / name).is_file()]


def test_no_private_file_is_shared() -> None:
    names = shared_files()
    assert "backend/app/main.py" in names
    assert [name for name in names if PRIVATE.search(name)] == []


def test_no_shared_file_holds_a_key() -> None:
    found = [name for name in shared_files() if KEY.search((ROOT / name).read_bytes().decode("utf-8", "ignore"))]
    assert found == []


def test_the_example_settings_are_empty() -> None:
    lines = (ROOT / ".env.example").read_text().splitlines()
    settings = dict(line.split("=", 1) for line in lines if line.strip() and not line.startswith("#"))
    assert {"OPENAI_API_KEY", "TAVILY_API_KEY", "RESEND_API_KEY", "RESEND_FROM_EMAIL"} <= set(settings)
    assert {name: value for name, value in settings.items() if value.strip()} == {}


def test_code_has_no_built_in_key_or_personal_sender() -> None:
    fallback = re.compile(r"(?:environ\.get|getenv)\(\s*[\"'][A-Z_]*(?:KEY|SECRET|EMAIL)[A-Z_]*[\"']\s*,\s*[\"'][^\"']+[\"']")
    code = {path: path.read_text() for path in (ROOT / "backend" / "app").rglob("*.py")}
    assert [path.name for path, text in code.items() if fallback.search(text)] == []
    assert emailer.DEFAULT_FROM.endswith("@resend.dev>")
