from io import BytesIO

from fastapi.testclient import TestClient

from backend.tests.conftest import save_profile


def test_files_require_profile(client: TestClient) -> None:
    response = client.get("/api/files")
    assert response.status_code == 403


def test_upload_list_retrieve_and_persist(client: TestClient) -> None:
    save_profile(client)
    upload = client.post(
        "/api/files",
        files={"file": ("agreement.pdf", BytesIO(b"%PDF-1.4 test"), "application/pdf")},
    )
    assert upload.status_code == 201
    file_id = upload.json()["id"]
    assert upload.json()["original_name"] == "agreement.pdf"

    listed = client.get("/api/files")
    assert listed.status_code == 200
    assert listed.json()["files"][0]["original_name"] == "agreement.pdf"

    downloaded = client.get(f"/api/files/{file_id}")
    assert downloaded.status_code == 200
    assert downloaded.content == b"%PDF-1.4 test"

    again = client.get("/api/files")
    assert len(again.json()["files"]) == 1


def test_duplicate_names_are_kept(client: TestClient) -> None:
    save_profile(client)
    first = client.post(
        "/api/files",
        files={"file": ("same.pdf", BytesIO(b"one"), "application/pdf")},
    )
    second = client.post(
        "/api/files",
        files={"file": ("same.pdf", BytesIO(b"two"), "application/pdf")},
    )
    assert first.status_code == 201
    assert second.status_code == 201
    listed = client.get("/api/files").json()["files"]
    assert len(listed) == 2
    assert listed[0]["id"] != listed[1]["id"]


def test_reject_empty_and_unsupported(client: TestClient) -> None:
    save_profile(client)
    empty = client.post(
        "/api/files",
        files={"file": ("empty.pdf", BytesIO(b""), "application/pdf")},
    )
    assert empty.status_code == 400

    unsupported = client.post(
        "/api/files",
        files={"file": ("virus.exe", BytesIO(b"MZ"), "application/octet-stream")},
    )
    assert unsupported.status_code == 400


def test_delete_file(client: TestClient) -> None:
    save_profile(client)
    upload = client.post(
        "/api/files",
        files={"file": ("notes.txt", BytesIO(b"signed"), "text/plain")},
    )
    file_id = upload.json()["id"]
    deleted = client.delete(f"/api/files/{file_id}")
    assert deleted.status_code == 204
    assert client.get("/api/files").json()["files"] == []
    assert client.get(f"/api/files/{file_id}").status_code == 404
