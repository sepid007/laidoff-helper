from __future__ import annotations

from datetime import date
from io import BytesIO

from docx import Document
from docx.shared import Inches, Pt

from backend.app.jobs_pdf import assemble, literal, wrap

PAGE_WIDTH = 612
PAGE_HEIGHT = 792
MARGIN = 72
FONT_SIZE = 11
LEADING = 14.5
MAX_LINES = int((PAGE_HEIGHT - 2 * MARGIN) // LEADING)
MAX_BODY_WORDS = 350


def letter_text(body: str, name: str, contact_lines: list[str], on: date) -> str:
    header = [line for line in [name, *contact_lines] if line]
    dated = f"{on:%B} {on.day}, {on.year}"
    return "\n".join([*header, "", dated, "", body.strip()])


def layout(text: str) -> list[str]:
    return wrap(text, PAGE_WIDTH - 2 * MARGIN, FONT_SIZE)


def fits_one_page(text: str) -> bool:
    return len(layout(text)) <= MAX_LINES


def letter_pdf(text: str) -> bytes:
    ops = []
    y = PAGE_HEIGHT - MARGIN
    for line in layout(text)[:MAX_LINES]:
        y -= LEADING
        if line:
            ops.append(f"BT /F1 {FONT_SIZE} Tf {MARGIN} {y:.2f} Td {literal(line)} Tj ET")
    return assemble([ops], PAGE_WIDTH, PAGE_HEIGHT)


def letter_docx(text: str) -> bytes:
    document = Document()
    section = document.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(section, side, Inches(1))
    style = document.styles["Normal"]
    style.font.name = "Arial"
    style.font.size = Pt(FONT_SIZE)
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.space_before = Pt(0)
    for line in text.splitlines():
        document.add_paragraph(line)
    output = BytesIO()
    document.save(output)
    return output.getvalue()
