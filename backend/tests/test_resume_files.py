import io
import zipfile

from fastapi.testclient import TestClient

from backend.app import db, resume_files
from backend.tests.conftest import save_profile


def _docx_bytes() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types></Types>")
        archive.writestr("word/document.xml", "<w:document></w:document>")
    return buffer.getvalue()


def _odt_bytes() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("mimetype", "application/vnd.oasis.opendocument.text")
        archive.writestr("content.xml", "<office:document-content></office:document-content>")
    return buffer.getvalue()


def test_readable_resume_signatures_are_accepted(client: TestClient) -> None:
    save_profile(client)
    samples = [
        ("resume.pdf", b"%PDF-1.4 resume", "application/pdf"),
        ("resume.docx", _docx_bytes(), "application/octet-stream"),
        ("resume.odt", _odt_bytes(), "application/octet-stream"),
        ("resume.rtf", br"{\rtf1 resume}", "application/rtf"),
        ("resume.txt", b"Alex Rivera\nSQL", "text/plain"),
    ]
    for name, content, content_type in samples:
        response = client.post("/api/jobs/resumes", files={"file": (name, content, content_type)})
        assert response.status_code == 201, response.text
        record = db.get_resume(response.json()["id"])
        assert record is not None
        assert record["stored_name"] == f"{record['id']}{name[name.rfind('.'):]}"
        assert record["original_name"] == name


def test_unreadable_resume_types_are_refused(client: TestClient) -> None:
    save_profile(client)
    for name, content, content_type in [
        ("resume.png", b"\x89PNG\r\n\x1a\n", "image/png"),
        ("resume.doc", b"\xd0\xcf\x11\xe0 old word", "application/msword"),
        ("resume.exe", b"MZ", "application/octet-stream"),
    ]:
        response = client.post("/api/jobs/resumes", files={"file": (name, content, content_type)})
        assert response.status_code == 400
        assert "can only read" in response.json()["detail"]
        assert "Images and .doc" in response.json()["detail"]


def test_mismatched_signatures_are_refused(client: TestClient) -> None:
    save_profile(client)
    response = client.post(
        "/api/jobs/resumes",
        files={"file": ("resume.pdf", b"not a pdf", "application/pdf")},
    )
    assert response.status_code == 400
    assert "does not match its type" in response.json()["detail"]
    text = client.post(
        "/api/jobs/resumes",
        files={"file": ("resume.txt", b"abc\x00def", "text/plain")},
    )
    assert text.status_code == 400


def test_resume_size_limit_and_safe_names(client: TestClient) -> None:
    save_profile(client)
    large = client.post(
        "/api/jobs/resumes",
        files={"file": ("resume.pdf", b"%PDF" + b"x" * db.MAX_FILE_BYTES, "application/pdf")},
    )
    assert large.status_code == 400
    assert "10 MB" in large.json()["detail"]

    uploaded = client.post(
        "/api/jobs/resumes",
        files={"file": ("../../escape.pdf", b"%PDF-1.4 resume", "application/pdf")},
    )
    assert uploaded.status_code == 201, uploaded.text
    record = db.get_resume(uploaded.json()["id"])
    assert record is not None
    assert record["original_name"] == "escape.pdf"
    assert record["stored_name"] == f"{record['id']}.pdf"
    assert "/" not in record["stored_name"]
    assert (db.uploads_dir() / record["stored_name"]).read_bytes().startswith(b"%PDF")


def test_safe_original_name_rejects_control_characters() -> None:
    assert resume_files.safe_original_name("resume\n.pdf") == ""
    assert resume_files.safe_original_name("folder/resume.pdf") == "resume.pdf"
