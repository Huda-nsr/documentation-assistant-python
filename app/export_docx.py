"""Export a structured document to .docx using python-docx."""
import io

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

from .schema import SECTIONS, normalize_document, is_empty

INK = RGBColor(0x1A, 0x1A, 0x2E)
ACCENT = RGBColor(0x1F, 0x3A, 0x5F)   # matches the app's navy header
MUTED = RGBColor(0x6B, 0x72, 0x80)


def to_docx_bytes(raw_doc: dict) -> bytes:
    doc = normalize_document(raw_doc)
    document = Document()

    # Base font
    style = document.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    # Title
    title = document.add_paragraph()
    run = title.add_run(doc["title"])
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = INK

    if doc["date"]:
        d = document.add_paragraph()
        dr = d.add_run(doc["date"])
        dr.italic = True
        dr.font.size = Pt(11)
        dr.font.color.rgb = MUTED

    for section in SECTIONS:
        if is_empty(section, doc):
            continue

        heading = document.add_paragraph()
        heading.paragraph_format.space_before = Pt(12)
        hr = heading.add_run(section["heading"])
        hr.bold = True
        hr.font.size = Pt(13)
        hr.font.color.rgb = ACCENT

        kind = section["kind"]
        value = doc[section["key"]]

        if kind == "paragraph":
            for para in value.split("\n\n"):
                p = document.add_paragraph()
                p.add_run(para).font.size = Pt(11)

        elif kind == "actions":
            for a in value:
                p = document.add_paragraph(style="List Bullet")
                p.add_run(a["task"]).font.size = Pt(11)
                if a["owner"]:
                    r = p.add_run(f"  — {a['owner']}")
                    r.bold = True
                    r.font.size = Pt(11)
                if a["due"]:
                    r = p.add_run(f"  (due {a['due']})")
                    r.italic = True
                    r.font.size = Pt(11)
                    r.font.color.rgb = MUTED

        elif kind == "events":
            for e in value:
                p = document.add_paragraph(style="List Bullet")
                p.add_run(e["event"]).font.size = Pt(11)
                if e["date"]:
                    r = p.add_run(f"  — {e['date']}")
                    r.bold = True
                    r.font.size = Pt(11)

        else:  # bullets
            for point in value:
                p = document.add_paragraph(style="List Bullet")
                p.add_run(point).font.size = Pt(11)

    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()
