from fastapi.testclient import TestClient

from backend.app import db
from backend.tests.conftest import save_profile


def test_legacy_not_done_migrates_to_not_started(client: TestClient) -> None:
    save_profile(client)
    client.get("/api/checklist")
    with db.connect() as connection:
        connection.execute("UPDATE checklist_tasks SET status = 'not_done' WHERE id = 'default-1'")
        connection.execute("UPDATE checklist_tasks SET status = 'done' WHERE id = 'default-2'")
        connection.execute(
            "UPDATE checklist_tasks SET status = 'in_progress' WHERE id = 'default-3'"
        )

    db.init_db()
    db.init_db()

    tasks = {task["id"]: task for task in client.get("/api/checklist").json()["tasks"]}
    assert set(tasks) == {"default-1", "default-2", "default-3"}
    assert tasks["default-1"]["status"] == "not_started"
    assert tasks["default-2"]["status"] == "done"
    assert tasks["default-3"]["status"] == "in_progress"
    assert tasks["default-1"]["title"] == "Create an EDD account"


def test_tasks_include_updated_at_and_notes(client: TestClient) -> None:
    save_profile(client)
    listed = client.get("/api/checklist").json()["tasks"]
    assert listed
    for task in listed:
        assert task["updated_at"]
        assert task["notes"] == []

    created = client.post("/api/checklist/tasks", json={"title": "Call references"})
    assert created.status_code == 201
    assert created.json()["updated_at"]
    assert created.json()["notes"] == []


def test_checklist_requires_profile(client: TestClient) -> None:
    response = client.get("/api/checklist")
    assert response.status_code == 403


def test_default_tasks_and_persistence(client: TestClient) -> None:
    save_profile(client)
    first = client.get("/api/checklist")
    assert first.status_code == 200
    titles = [task["title"] for task in first.json()["tasks"]]
    assert titles == [
        "Create an EDD account",
        "Sign the paperwork",
        "Start creating a new resume",
    ]
    assert all(task["status"] == "not_started" for task in first.json()["tasks"])

    again = client.get("/api/checklist")
    assert len(again.json()["tasks"]) == 3


def test_add_complete_undo_and_remove(client: TestClient) -> None:
    save_profile(client)
    created = client.post("/api/checklist/tasks", json={"title": "Call references"})
    assert created.status_code == 201
    task_id = created.json()["id"]

    blank = client.post("/api/checklist/tasks", json={"title": "  "})
    assert blank.status_code == 400

    done = client.patch(f"/api/checklist/tasks/{task_id}", json={"status": "done"})
    assert done.status_code == 200
    assert done.json()["status"] == "done"

    still_done = client.patch(f"/api/checklist/tasks/{task_id}", json={"status": "done"})
    assert still_done.json()["status"] == "done"

    undone = client.patch(f"/api/checklist/tasks/{task_id}", json={"status": "not_started"})
    assert undone.json()["status"] == "not_started"

    removed = client.delete(f"/api/checklist/tasks/{task_id}")
    assert removed.status_code == 204

    defaults = client.get("/api/checklist").json()["tasks"]
    default_id = next(task["id"] for task in defaults if task["origin"] == "default")
    blocked = client.delete(f"/api/checklist/tasks/{default_id}")
    assert blocked.status_code == 400
    assert len(client.get("/api/checklist").json()["tasks"]) == 3


def test_new_tasks_are_first_and_not_started(client: TestClient) -> None:
    save_profile(client)
    client.get("/api/checklist")

    first = client.post("/api/checklist/tasks", json={"title": "  Call references  "})
    assert first.status_code == 201
    assert first.json()["title"] == "Call references"
    assert first.json()["status"] == "not_started"
    assert first.json()["origin"] == "custom"

    second = client.post("/api/checklist/tasks", json={"title": "Call references"})
    assert second.status_code == 201
    assert second.json()["id"] != first.json()["id"]

    titles = [task["title"] for task in client.get("/api/checklist").json()["tasks"]]
    assert titles == [
        "Call references",
        "Call references",
        "Create an EDD account",
        "Sign the paperwork",
        "Start creating a new resume",
    ]
    ordered = client.get("/api/checklist").json()["tasks"]
    assert ordered[0]["id"] == second.json()["id"]
    assert ordered[1]["id"] == first.json()["id"]

    blank = client.post("/api/checklist/tasks", json={"title": "   "})
    assert blank.status_code == 400
    assert blank.json()["detail"] == "Task name is required"


def test_status_can_move_among_three_values(client: TestClient) -> None:
    save_profile(client)
    client.get("/api/checklist")

    for status in ("in_progress", "done", "not_started", "done"):
        response = client.patch("/api/checklist/tasks/default-1", json={"status": status})
        assert response.status_code == 200
        assert response.json()["status"] == status
        assert response.json()["title"] == "Create an EDD account"

    for invalid in ("not_done", "blocked", ""):
        rejected = client.patch("/api/checklist/tasks/default-1", json={"status": invalid})
        assert rejected.status_code == 400

    stored = client.get("/api/checklist").json()["tasks"]
    task = next(item for item in stored if item["id"] == "default-1")
    assert task["status"] == "done"
    assert task["title"] == "Create an EDD account"


def test_done_task_cannot_return_to_in_progress(client: TestClient) -> None:
    save_profile(client)
    client.get("/api/checklist")
    done = client.patch("/api/checklist/tasks/default-1", json={"status": "done"})
    assert done.status_code == 200
    before = done.json()["updated_at"]

    blocked = client.patch("/api/checklist/tasks/default-1", json={"status": "in_progress"})
    assert blocked.status_code == 400
    assert blocked.json()["detail"] == "A done task cannot be changed to in progress"

    stored = next(task for task in client.get("/api/checklist").json()["tasks"] if task["id"] == "default-1")
    assert stored["status"] == "done"
    assert stored["updated_at"] == before

    reopened = client.patch("/api/checklist/tasks/default-1", json={"status": "not_started"})
    assert reopened.status_code == 200
    assert reopened.json()["status"] == "not_started"


def test_done_custom_task_cannot_be_removed(client: TestClient) -> None:
    save_profile(client)
    created = client.post("/api/checklist/tasks", json={"title": "Call references"}).json()
    client.patch(f"/api/checklist/tasks/{created['id']}", json={"status": "done"})

    blocked = client.delete(f"/api/checklist/tasks/{created['id']}")
    assert blocked.status_code == 400
    assert blocked.json()["detail"] == "A done task cannot be removed"
    ids = [task["id"] for task in client.get("/api/checklist").json()["tasks"]]
    assert created["id"] in ids

    client.patch(f"/api/checklist/tasks/{created['id']}", json={"status": "not_started"})
    removed = client.delete(f"/api/checklist/tasks/{created['id']}")
    assert removed.status_code == 204


def test_updated_at_tracks_create_and_status_change(client: TestClient) -> None:
    save_profile(client)
    created = client.post("/api/checklist/tasks", json={"title": "Call references"}).json()
    assert created["updated_at"]

    with db.connect() as connection:
        connection.execute(
            "UPDATE checklist_tasks SET updated_at = ? WHERE id = ?",
            ("2020-01-01T00:00:00+00:00", created["id"]),
        )

    changed = client.patch(f"/api/checklist/tasks/{created['id']}", json={"status": "in_progress"})
    assert changed.status_code == 200
    assert changed.json()["updated_at"] != "2020-01-01T00:00:00+00:00"


def test_notes_are_appended_in_order(client: TestClient) -> None:
    save_profile(client)
    created = client.post("/api/checklist/tasks", json={"title": "Call references"}).json()
    task_id = created["id"]
    with db.connect() as connection:
        connection.execute(
            "UPDATE checklist_tasks SET updated_at = ? WHERE id = ?",
            ("2020-01-01T00:00:00+00:00", task_id),
        )

    first = client.post(f"/api/checklist/tasks/{task_id}/notes", json={"body": "  Asked for names  "})
    assert first.status_code == 201
    assert [note["body"] for note in first.json()["notes"]] == ["Asked for names"]
    assert first.json()["updated_at"] != "2020-01-01T00:00:00+00:00"

    client.patch(f"/api/checklist/tasks/{task_id}", json={"status": "done"})
    second = client.post(f"/api/checklist/tasks/{task_id}/notes", json={"body": "Follow up Friday"})
    assert second.status_code == 201
    assert [note["body"] for note in second.json()["notes"]] == ["Asked for names", "Follow up Friday"]

    blank = client.post(f"/api/checklist/tasks/{task_id}/notes", json={"body": "   "})
    assert blank.status_code == 400
    assert blank.json()["detail"] == "Note is required"

    missing = client.post("/api/checklist/tasks/missing/notes", json={"body": "Hello"})
    assert missing.status_code == 404

    client.patch(f"/api/checklist/tasks/{task_id}", json={"status": "not_started"})
    removed = client.delete(f"/api/checklist/tasks/{task_id}")
    assert removed.status_code == 204
    with db.connect() as connection:
        leftover = connection.execute(
            "SELECT COUNT(*) AS count FROM checklist_task_notes WHERE task_id = ?",
            (task_id,),
        ).fetchone()
    assert leftover["count"] == 0
