from __future__ import annotations

from backend.app.jobs_record import week_label

PAGE_WIDTH = 792
PAGE_HEIGHT = 612
MARGIN = 36
FONT_SIZE = 9
LEADING = 11
CELL_PADDING = 4
COLUMNS = [
    ("Date", "date", 70),
    ("Company", "company", 130),
    ("Company address", "company_address", 160),
    ("Person contacted", "person_contacted", 120),
    ("Type of work", "type_of_work", 120),
    ("Result", "result", 120),
]

_WIDTHS = dict(
    zip(
        range(32, 127),
        [
            278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278,
            556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556,
            1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778,
            667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556,
            333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556,
            556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584,
        ],
    )
)


def _encode(text: str) -> bytes:
    return text.encode("cp1252", errors="replace")


def text_width(text: str, size: float, bold: bool = False) -> float:
    total = sum(_WIDTHS.get(byte, 556) for byte in _encode(text))
    return total * size / 1000 * (1.06 if bold else 1)


def wrap(text: str, width: float, size: float = FONT_SIZE) -> list[str]:
    lines: list[str] = []
    for paragraph in text.splitlines() or [""]:
        current = ""
        for word in paragraph.split():
            candidate = f"{current} {word}" if current else word
            if text_width(candidate, size) <= width:
                current = candidate
                continue
            if current:
                lines.append(current)
            current = ""
            while text_width(word, size) > width:
                cut = len(word)
                while cut > 1 and text_width(word[:cut], size) > width:
                    cut -= 1
                lines.append(word[:cut])
                word = word[cut:]
            current = word
        lines.append(current)
    return lines or [""]


def literal(text: str) -> str:
    out = []
    for byte in _encode(text):
        char = chr(byte)
        if char in "\\()":
            out.append("\\" + char)
        elif 32 <= byte < 127:
            out.append(char)
        else:
            out.append(f"\\{byte:03o}")
    return "(" + "".join(out) + ")"


class _Pages:
    def __init__(self) -> None:
        self.pages: list[list[str]] = []
        self.y = 0.0
        self.new_page()

    def new_page(self) -> None:
        self.pages.append([])
        self.y = PAGE_HEIGHT - MARGIN

    def text(self, x: float, y: float, value: str, size: float = FONT_SIZE, bold: bool = False) -> None:
        font = "F2" if bold else "F1"
        self.pages[-1].append(f"BT /{font} {size} Tf {x:.2f} {y:.2f} Td {literal(value)} Tj ET")

    def rule(self, y: float, gray: float = 0.75) -> None:
        self.pages[-1].append(
            f"{gray} G 0.5 w {MARGIN} {y:.2f} m {PAGE_WIDTH - MARGIN} {y:.2f} l S 0 G"
        )

    def room(self, height: float) -> bool:
        return self.y - height >= MARGIN + 18


def _cell_lines(row: dict, key: str, width: float) -> list[str]:
    value = row.get(key)
    return wrap(value if value else "Missing", width - 2 * CELL_PADDING)


def _header(pages: _Pages) -> None:
    x = MARGIN
    for label, _key, width in COLUMNS:
        pages.text(x + CELL_PADDING, pages.y - LEADING, label, bold=True)
        x += width
    pages.y -= LEADING + 4
    pages.rule(pages.y, 0.3)


def _week_heading(pages: _Pages, week: dict, continued: bool = False) -> None:
    title = f"Week of {week_label(week)}" + (" (continued)" if continued else "")
    pages.text(MARGIN, pages.y - 14, title, size=11, bold=True)
    pages.y -= 22


def render(weeks: list[dict]) -> bytes:
    pages = _Pages()
    pages.text(MARGIN, pages.y - 16, "Work search record", size=16, bold=True)
    pages.y -= 30
    for week in weeks:
        if not pages.room(22 + LEADING * 3):
            pages.new_page()
        _week_heading(pages, week)
        if not week["rows"]:
            pages.text(MARGIN + CELL_PADDING, pages.y - LEADING, "No work-search activity this week.")
            pages.y -= LEADING + 14
            continue
        _header(pages)
        for row in week["rows"]:
            cells = [_cell_lines(row, key, width) for _label, key, width in COLUMNS]
            height = max(len(lines) for lines in cells) * LEADING + 6
            if not pages.room(height):
                pages.new_page()
                _week_heading(pages, week, continued=True)
                _header(pages)
            x = MARGIN
            for (_label, _key, width), lines in zip(COLUMNS, cells):
                for index, line in enumerate(lines):
                    pages.text(x + CELL_PADDING, pages.y - LEADING * (index + 1), line)
                x += width
            pages.y -= height
            pages.rule(pages.y)
        pages.y -= 14
    total = len(pages.pages)
    for number, ops in enumerate(pages.pages, start=1):
        label = f"Page {number} of {total}"
        ops.append(
            f"BT /F1 8 Tf {PAGE_WIDTH - MARGIN - text_width(label, 8):.2f} {MARGIN - 14:.2f} Td {literal(label)} Tj ET"
        )
    return assemble(pages.pages)


def assemble(
    pages: list[list[str]], page_width: float = PAGE_WIDTH, page_height: float = PAGE_HEIGHT
) -> bytes:
    objects: list[bytes] = []
    page_ids = []
    first_page_id = 5
    for index in range(len(pages)):
        page_ids.append(first_page_id + index * 2)
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode())
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
    for page_id, ops in zip(page_ids, pages):
        content = "\n".join(ops).encode("latin-1")
        objects.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_width:g} {page_height:g}] "
                f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {page_id + 1} 0 R >>"
            ).encode()
        )
        objects.append(f"<< /Length {len(content)} >>\nstream\n".encode() + content + b"\nendstream")

    output = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(output))
        output += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(output)
    output += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    for offset in offsets:
        output += f"{offset:010d} 00000 n \n".encode()
    output += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(output)
