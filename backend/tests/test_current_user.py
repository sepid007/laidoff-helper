import stat
import threading

import pytest

from backend.app import accounts, db
from backend.app.current_user import NoCurrentUser, as_nobody, as_user, get_current, require_user_id


def test_private_data_needs_a_user(data_dir) -> None:
    before = sorted(data_dir.rglob("*"))
    for open_data in (db.connect, db.db_path, db.uploads_dir, db.init_db, db.get_profile):
        with pytest.raises(NoCurrentUser):
            open_data()
    assert sorted(data_dir.rglob("*")) == before


def test_the_earlier_user_comes_back(owner: accounts.Account, other: accounts.Account) -> None:
    with as_user(other.id):
        assert require_user_id() == other.id
        with as_nobody():
            assert get_current() is None
    assert require_user_id() == owner.id


@pytest.mark.parametrize("value", ["../other", "", None, "a/b", "..", "1", "x" * 36])
def test_a_user_id_must_be_a_uuid(value) -> None:
    with pytest.raises(NoCurrentUser):
        with as_user(value):
            pass


def test_a_new_thread_has_no_user(owner: accounts.Account) -> None:
    seen = []
    thread = threading.Thread(target=lambda: seen.append(get_current()))
    thread.start()
    thread.join()
    assert seen == [None]


def test_private_folders_are_closed_to_others(owner: accounts.Account, data_dir) -> None:
    for folder in (db.users_dir(), db.user_dir(), db.uploads_dir()):
        assert stat.S_IMODE(folder.stat().st_mode) == 0o700
    for file in (accounts.accounts_path(), accounts.key_path()):
        assert stat.S_IMODE(file.stat().st_mode) == 0o600
