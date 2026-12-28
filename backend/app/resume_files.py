from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path

RESUME_EXTENSIONS = {".pdf", ".docx", ".odt", ".rtf", ".txt"}

READABLE_TYPES_MESSAGE = (
    "This app can only read PDF, Word (.docx), OpenDocument (.odt), RTF, and text resumes. "
    "Images and .doc files are not accepted."
)
SIGNATURE_MESSAGE = (
    "That file does not match its type. Upload a real PDF, Word (.docx), "
    "OpenDocument (.odt), RTF, or text file."
)
UNSAFE_NAME_MESSAGE = "That file name could not be used. Choose a simple resume file name."

MEDIA_TYPES = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".odt": "application/vnd.oasis.opendocument.text",
    ".rtf": "application/rtf",
    ".txt": "text/plain",
}

_UNSAFE_NAME = re.compile(r'[\\/:*?"<>|\x00-\x1f]')


def safe_original_name(filename: str | None) -> str:
    name = Path(filename or "").name.strip()
    if not name or name in {".", ".."} or _UNSAFE_NAME.search(name):
        return ""
    return name[:180]


def stored_resume_name(resume_id: str, extension: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{32}", resume_id) or extension not in RESUME_EXTENSIONS:
        raise ValueError("unsafe stored resume name")
    return f"{resume_id}{extension}"


def signature_matches(extension: str, content: bytes) -> bool:
    if extension == ".pdf":
        return content.startswith(b"%PDF")
    if extension == ".rtf":
        return content.lstrip().startswith(b"{\\rtf")
    if extension == ".txt":
        if b"\x00" in content:
            return False
        try:
            content.decode("utf-8")
        except UnicodeDecodeError:
            return False
        return True
    if extension in {".docx", ".odt"}:
        if not content.startswith(b"PK"):
            return False
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                names = set(archive.namelist())
        except zipfile.BadZipFile:
            return False
        if extension == ".docx":
            return "word/document.xml" in names
        return "content.xml" in names
    return False


def resume_media_type(extension: str) -> str:
    return MEDIA_TYPES.get(extension, "application/octet-stream")
