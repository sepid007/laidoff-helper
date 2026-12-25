from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from docx import Document
from pypdf import PdfReader


def extract_text(path: Path, original_name: str) -> str:
    extension = Path(original_name).suffix.lower()
    try:
        if extension == ".txt":
            return path.read_text(encoding="utf-8", errors="replace")
        if extension == ".rtf":
            return _rtf_text(path.read_text(encoding="utf-8", errors="replace"))
        if extension == ".odt":
            return _odt_text(path)
        if extension == ".pdf":
            return _pdf_text(path)
        if extension == ".docx":
            return _docx_text(path)
    except Exception:
        return ""
    return ""


def _rtf_text(raw: str) -> str:
    text = re.sub(r"\\'[0-9a-fA-F]{2}", " ", raw)
    text = re.sub(r"\\[a-zA-Z]+-?\d* ?", " ", text)
    text = text.replace("{", " ").replace("}", " ")
    return re.sub(r"\s+", " ", text).strip()


def _odt_text(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("content.xml")
    root = ElementTree.fromstring(xml)
    parts = [node.text.strip() for node in root.iter() if node.text and node.text.strip()]
    return "\n".join(parts)


def _pdf_text(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages).strip()


def _docx_text(path: Path) -> str:
    document = Document(str(path))
    parts = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))
    return "\n".join(parts)
