from __future__ import annotations

import os
import subprocess
from pathlib import Path

APP_DIR_NAME = "LaidOff Helper"


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def default_data_dir() -> Path:
    return (Path.home() / "Library" / "Application Support" / APP_DIR_NAME).resolve()


def legacy_data_dir() -> Path:
    return (repo_root() / "data").resolve()


def configured_data_dir() -> Path:
    raw = os.environ.get("LAIDOFF_DATA_DIR", "").strip()
    if raw:
        return Path(raw).expanduser().resolve()
    return default_data_dir()


def git_root_for(path: Path) -> Path | None:
    current = path if path.exists() else path.parent
    for candidate in [current, *current.parents]:
        if (candidate / ".git").exists():
            return candidate
    return None


def _git_check_ignore(repo: Path, path_text: str) -> bool:
    try:
        result = subprocess.run(
            ["git", "-C", str(repo), "check-ignore", "-q", "--", path_text],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError:
        return False
    return result.returncode == 0


def path_is_git_ignored(repo: Path, path: Path) -> bool:
    if _git_check_ignore(repo, str(path)):
        return True
    # A rule such as data/ matches a directory. Git does not treat a missing
    # path as a directory unless the checked path ends with a slash.
    if path.exists() and not path.is_dir():
        return False
    return _git_check_ignore(repo, f"{path}/")


def legacy_move_steps(legacy: Path | None = None, destination: Path | None = None) -> str:
    source = legacy or legacy_data_dir()
    target = destination or default_data_dir()
    return (
        "Existing data is still in the repo folder, and nothing has been moved.\n"
        f"Old folder: {source}\n"
        f"New folder: {target}\n"
        "To move it yourself:\n"
        "1. Stop the app.\n"
        f'2. Create the new folder: mkdir -p "{target}"\n'
        f'3. Copy the current data: cp -R "{source}/." "{target}/"\n'
        "4. Start the app again and confirm your records are there.\n"
        "5. Only after that, you may delete the old repo data folder.\n"
        "To keep using the old folder for now, start with:\n"
        f'  LAIDOFF_DATA_DIR="{source}"\n'
        "That old folder must stay ignored by Git."
    )


def require_safe_data_dir() -> Path:
    chosen = configured_data_dir()
    if not os.environ.get("LAIDOFF_DATA_DIR", "").strip():
        legacy_db = legacy_data_dir() / "laidoff.db"
        new_db = chosen / "laidoff.db"
        if legacy_db.exists() and not new_db.exists() and not (chosen / "accounts.db").exists():
            raise SystemExit(legacy_move_steps())

    repo = git_root_for(chosen)
    if repo is not None and not path_is_git_ignored(repo, chosen):
        raise SystemExit(
            "The data folder is inside a Git repository and is not ignored:\n"
            f"  {chosen}\n"
            f"Git repository:\n"
            f"  {repo}\n"
            "LaidOff Helper will not start, because resumes and other private files "
            "could be committed. Move the data folder outside the repository, or add "
            "it to .gitignore, then start again."
        )
    return chosen
