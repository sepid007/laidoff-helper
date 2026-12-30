import asyncio
import shutil
import sqlite3
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.app import accounts, accounts_cli, app_lock, db, existing_data, user_folder
from backend.app.current_user import as_user
from backend.app.main import app
from backend.tests.conftest import BASE_URL, OTHER_EMAIL, OWNER_EMAIL, PASSWORD, client_for
from backend.tests.filled_user import JOURNAL_PASSWORD, file_hashes, fill, snapshot, table_rows

ASSIGN = ["assign-existing-data", OWNER_EMAIL]


@pytest.fixture()
def old_data(data_dir: Path) -> dict[str, str]:
    """Made-up data in the layout from before accounts: laidoff.db and uploads in the data folder."""
    builder = str(uuid4())
    with as_user(builder):
        db.init_db()
    ids = fill(builder, "old1")
    folder = data_dir / "users" / builder
    (folder / "laidoff.db").rename(data_dir / "laidoff.db")
    (folder / "uploads").rename(data_dir / "uploads")
    shutil.rmtree(folder)
    return ids


@pytest.fixture()
def people(old_data: dict, data_dir: Path) -> tuple[accounts.Account, accounts.Account]:
    async def create():
        return (
            await accounts.create_account(OWNER_EMAIL, PASSWORD),
            await accounts.create_account(OTHER_EMAIL, PASSWORD),
        )

    return asyncio.run(create())


def originals(data_dir: Path) -> dict[str, str]:
    return {
        name: value
        for name, value in file_hashes(data_dir).items()
        if name.startswith("laidoff.db") or name.startswith("uploads/")
    }


def expected(data_dir: Path) -> tuple[dict, dict]:
    return table_rows(data_dir / "laidoff.db"), file_hashes(data_dir / "uploads")


def test_the_made_up_data_covers_every_table(old_data: dict, data_dir: Path) -> None:
    rows = table_rows(data_dir / "laidoff.db")
    assert len(rows) == 37
    assert [name for name, values in rows.items() if not values] == []


def test_no_account_sees_the_data_until_it_is_assigned(people, data_dir: Path, capsys, mailbox) -> None:
    with TestClient(app, base_url=BASE_URL):
        for account in people:
            client = client_for(account)
            assert client.get("/api/profile").status_code == 404
    assert existing_data.WAITING in capsys.readouterr().out
    assert "assign-existing-data YOUR_EMAIL" in existing_data.WAITING


def test_everything_moves_to_one_account(people, data_dir: Path, capsys) -> None:
    before = originals(data_dir)
    assert accounts_cli.main(ASSIGN) == 0
    output = capsys.readouterr().out
    assert "Checked: 37 tables," in output
    assert "3 files. All match." in output
    assert f"Your existing data now belongs to {OWNER_EMAIL}." in output

    owner, other = people
    assert snapshot(owner.id) == expected(data_dir)
    assert all(not rows for rows in snapshot(other.id)[0].values())
    assert originals(data_dir) == before
    record = asyncio.run(accounts.existing_data_record())
    assert record is not None
    assert file_hashes(Path(record.backup_path)) == before


def test_records_open_in_the_app_after_the_move(people, old_data: dict, capsys, mailbox) -> None:
    assert accounts_cli.main(ASSIGN) == 0
    capsys.readouterr()
    owner, other = people
    with TestClient(app, base_url=BASE_URL):
        client = client_for(owner)
        assert client.get("/api/profile").json()["name"] == "Person old1"
        assert client.get(f"/api/files/{old_data['file_id']}").text == "file text old1"
        assert client.get(f"/api/jobs/resumes/{old_data['resume_id']}").text == "resume text old1"
        job = client.get(f"/api/jobs/applications/{old_data['application_id']}").json()
        assert (job["applied_on"], job["status"]) == ("2026-12-10", "Applied")
        unlocked = client.post("/api/journals/unlock", json={"password": JOURNAL_PASSWORD.format(tag="old1")})
        entries = client.get("/api/journals", headers={"X-Journal-Token": unlocked.json()["token"]})
        assert entries.json()["journals"][0]["body"] == "journal old1"
        assert client_for(other).get(f"/api/files/{old_data['file_id']}").status_code in (403, 404)
    assert existing_data.WAITING not in capsys.readouterr().out


def test_older_tables_are_updated_without_losing_records(people, data_dir: Path) -> None:
    with sqlite3.connect(data_dir / "laidoff.db") as connection:
        for column in ("research_mode", "agent_failure", "finish_reason", "actions_used"):
            connection.execute(f"ALTER TABLE agent_runs DROP COLUMN {column}")
        connection.execute("DROP TABLE search_cache")
    connection.close()
    before = originals(data_dir)
    assert accounts_cli.main(ASSIGN) == 0
    rows, _files = snapshot(people[0].id)
    assert len(rows["agent_runs"]) == 1
    assert rows["search_cache"] == []
    assert rows["people"] == table_rows(data_dir / "laidoff.db")["people"]
    assert originals(data_dir) == before


def test_messages_when_it_cannot_continue(people, data_dir: Path, capsys) -> None:
    def refused(*arguments: str) -> str:
        assert accounts_cli.main(["assign-existing-data", *arguments]) == 1
        return capsys.readouterr().err.strip()

    assert refused("nobody@example.com") == "No account uses that email. Sign up in Dorood first."
    with app_lock.held_by_app():
        assert refused(OWNER_EMAIL) == accounts_cli.RUNNING
    assert accounts_cli.main(ASSIGN) == 0
    capsys.readouterr()
    assert refused(OWNER_EMAIL).startswith("The existing data was already assigned on ")
    assert refused(OTHER_EMAIL, "--replace").startswith("The existing data was already assigned on ")


def test_there_may_be_nothing_to_assign(owner: accounts.Account, capsys) -> None:
    assert accounts_cli.main(ASSIGN) == 1
    assert capsys.readouterr().err.strip() == "There is no data from before accounts."


def test_an_account_with_data_needs_replace(people, data_dir: Path, capsys) -> None:
    owner = people[0]
    fill(owner.id, "new2")
    before = snapshot(owner.id)
    assert accounts_cli.main(ASSIGN) == 1
    assert "Add --replace" in capsys.readouterr().err
    assert snapshot(owner.id) == before

    assert accounts_cli.main([*ASSIGN, "--replace"]) == 0
    assert snapshot(owner.id) == expected(data_dir)
    kept = list(user_folder.backups_dir().glob(f"account-{owner.id}-*"))
    assert len(kept) == 1
    assert (table_rows(kept[0] / "laidoff.db"), file_hashes(kept[0] / "uploads")) == before


def test_a_copy_that_does_not_match_changes_nothing(people, data_dir: Path, capsys, monkeypatch) -> None:
    build = existing_data._build

    def damaged(user_id: str) -> None:
        build(user_id)
        with sqlite3.connect(user_folder.folder_of(user_id, building=True) / "laidoff.db") as connection:
            connection.execute("UPDATE people SET name = 'changed'")
        connection.close()

    before, owner_before = originals(data_dir), snapshot(people[0].id)
    monkeypatch.setattr(existing_data, "_build", damaged)
    assert accounts_cli.main(ASSIGN) == 1
    assert capsys.readouterr().err.strip() == existing_data.NO_MATCH
    assert originals(data_dir) == before
    assert snapshot(people[0].id) == owner_before
    assert not user_folder.folder_of(people[0].id, building=True).exists()


class PowerCut(BaseException):
    pass


@pytest.mark.parametrize("after", [False, True])
@pytest.mark.parametrize(
    ("module", "name"),
    [
        (existing_data, "_back_up"),
        (existing_data, "_build"),
        (existing_data, "_check"),
        (user_folder, "swap_in"),
        (accounts, "record_existing_data"),
    ],
)
def test_it_can_be_run_again_after_stopping_at_any_step(
    people, data_dir: Path, monkeypatch, module, name: str, after: bool
) -> None:
    before = originals(data_dir)
    real = getattr(module, name)

    def stops(*arguments):
        if after:
            real(*arguments)
        raise PowerCut

    async def stops_async(*arguments):
        if after:
            await real(*arguments)
        raise PowerCut

    with monkeypatch.context() as patched:
        patched.setattr(module, name, stops_async if name == "record_existing_data" else stops)
        with pytest.raises(PowerCut):
            accounts_cli.main(ASSIGN)
    assert originals(data_dir) == before

    recorded = name == "record_existing_data" and after
    assert accounts_cli.main(ASSIGN) == (1 if recorded else 0)
    assert snapshot(people[0].id) == expected(data_dir)
    assert originals(data_dir) == before


def test_stopping_between_the_two_renames_is_safe(people, data_dir: Path, monkeypatch) -> None:
    owner = people[0]
    real = Path.rename

    def stops(self: Path, target):
        if self.name.endswith(".partial"):
            raise PowerCut
        return real(self, target)

    with monkeypatch.context() as patched:
        patched.setattr(Path, "rename", stops)
        with pytest.raises(PowerCut):
            accounts_cli.main(ASSIGN)
    assert not user_folder.folder_of(owner.id).exists()
    assert accounts_cli.main(ASSIGN) == 0
    assert snapshot(owner.id) == expected(data_dir)


def test_new_records_after_the_move_stay_in_the_account(people, data_dir: Path) -> None:
    assert accounts_cli.main(ASSIGN) == 0
    before = originals(data_dir)
    with as_user(people[0].id):
        db.add_task("After the move")
    assert originals(data_dir) == before
