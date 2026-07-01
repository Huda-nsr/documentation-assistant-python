"""Export a structured document to .pdf using reportlab."""
import io

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem

from .schema import SECTIONS, normalize_document, is_empty

INK = HexColor("#1A1A2E")
ACCENT = HexColor("#1F3A5F")
MUTED = HexColor("#6B7280")


def _styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("DocTitle", parent=base["Title"], fontSize=20,
                                textColor=INK, alignment=0, spaceAfter=2),
        "date": ParagraphStyle("DocDate", parent=base["Normal"], fontSize=11,
                               textColor=MUTED, fontName="Helvetica-Oblique", spaceAfter=10),
        "heading": ParagraphStyle("DocHeading", parent=base["Heading2"], fontSize=13,
                                  textColor=ACCENT, spaceBefore=12, spaceAfter=6),
        "body": ParagraphStyle("DocBody", parent=base["Normal"], fontSize=11,
                              textColor=INK, leading=15),
    }


def to_pdf_bytes(raw_doc: dict) -> bytes:
    doc = normalize_document(raw_doc)
    st = _styles()
    buffer = io.BytesIO()
    pdf = SimpleDocTemplate(buffer, pagesize=A4,
                            topMargin=18 * mm, bottomMargin=18 * mm,
                            leftMargin=18 * mm, rightMargin=18 * mm)
    flow = [Paragraph(_esc(doc["title"]), st["title"])]
    if doc["date"]:
        flow.append(Paragraph(_esc(doc["date"]), st["date"]))

    for section in SECTIONS:
        if is_empty(section, doc):
            continue
        flow.append(Paragraph(_esc(section["heading"]), st["heading"]))
        kind = section["kind"]
        value = doc[section["key"]]

        if kind == "paragraph":
            for para in value.split("\n\n"):
                flow.append(Paragraph(_esc(para), st["body"]))
        else:
            items = []
            if kind == "actions":
                for a in value:
                    owner = f'  <b>— {_esc(a["owner"])}</b>' if a["owner"] else ""
                    due = f'  <i>(due {_esc(a["due"])})</i>' if a["due"] else ""
                    items.append(_li(f'{_esc(a["task"])}{owner}{due}', st))
            elif kind == "events":
                for e in value:
                    date = f'  <b>— {_esc(e["date"])}</b>' if e["date"] else ""
                    items.append(_li(f'{_esc(e["event"])}{date}', st))
            else:
                for point in value:
                    items.append(_li(_esc(point), st))
            flow.append(ListFlowable(items, bulletType="bullet", start="•",
                                     leftIndent=12, bulletColor=INK))
        flow.append(Spacer(1, 2))

    pdf.build(flow)
    return buffer.getvalue()


def _li(html, st):
    return ListItem(Paragraph(html, st["body"]), leftIndent=12)


def _esc(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
