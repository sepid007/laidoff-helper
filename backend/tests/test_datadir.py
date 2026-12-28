from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.datadir import (
    configured_data_dir,
    default_data_dir,
    legacy_data_dir,
    legacy_move_steps,
    path_is_git_ignored,
    repo_root,
    require_safe_data_dir,
)


def test_default_data_folder_is_outside_the_repo(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LAIDOFF_DATA_DIR", raising=False)
    chosen = configured_data_dir()
    assert chosen == default_data_dir()
    assert repo_root() not in chosen.parents and chosen != repo_root()
    assert "Application Support" in str(chosen)


def test_ignored_repo_data_folder_is_allowed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LAIDOFF_DATA_DIR", str(legacy_data_dir()))
    assert require_safe_data_dir() == legacy_data_dir()


def test_data_folder_outside_git_is_allowed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    outside = tmp_path / "records"
    monkeypatch.setenv("LAIDOFF_DATA_DIR", str(outside))
    assert require_safe_data_dir() == outside.resolve()


def test_repo_ignore_rules_match_the_data_folder() -> None:
    assert path_is_git_ignored(repo_root(), legacy_data_dir())
    assert not path_is_git_ignored(repo_root(), repo_root() / "backend" / "app")


def test_unignored_folder_inside_git_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    unsafe = repo / "records"
    monkeypatch.setenv("LAIDOFF_DATA_DIR", str(unsafe))
    monkeypatch.setattr("backend.app.datadir.path_is_git_ignored", lambda _repo, _path: False)
    with pytest.raises(SystemExit, match="not ignored"):
        require_safe_data_dir()


def test_legacy_repo_data_is_not_moved_automatically(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    legacy = tmp_path / "legacy-data"
    legacy.mkdir()
    (legacy / "laidoff.db").write_bytes(b"sqlite")
    destination = tmp_path / "new-data"
    monkeypatch.delenv("LAIDOFF_DATA_DIR", raising=False)
    monkeypatch.setattr("backend.app.datadir.legacy_data_dir", lambda: legacy)
    monkeypatch.setattr("backend.app.datadir.default_data_dir", lambda: destination)
    with pytest.raises(SystemExit, match="nothing has been moved") as raised:
        require_safe_data_dir()
    message = str(raised.value)
    assert "mkdir -p" in message
    assert "cp -R" in message
    assert str(legacy) in message
    assert (legacy / "laidoff.db").exists()
    assert not destination.exists()
    assert "LAIDOFF_DATA_DIR" in legacy_move_steps(legacy, destination)


def test_app_starts_with_a_safe_test_data_folder(client: TestClient) -> None:
    assert client.get("/").status_code == 200
