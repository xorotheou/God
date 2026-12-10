"""Render A5 demonstration books with reproducible folios and chapter bookmarks."""
import argparse
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
GOLD = colors.HexColor("#9B7538")
INK = colors.HexColor("#26221B")
IVORY = colors.HexColor("#FAF6EB")
BODY = ParagraphStyle("Body", fontName="Times-Roman", fontSize=12, leading=17, textColor=INK)
TITLE = ParagraphStyle("Title", parent=BODY, fontSize=27, leading=31, alignment=TA_CENTER)
CHAPTER = ParagraphStyle("Chapter", parent=BODY, fontSize=24, leading=28)
SMALL = ParagraphStyle("Small", parent=BODY, fontSize=10.5, leading=14)
WIDTH, HEIGHT = A5
MARGIN = 22 * mm


def place(canvas, text, top, style=BODY):
    paragraph = Paragraph(escape(text), style)
    _, height = paragraph.wrap(WIDTH - MARGIN * 2, HEIGHT)
    if top - height < 22 * mm:
        raise ValueError(f"Overset on page {canvas.getPageNumber()}")
    paragraph.drawOn(canvas, MARGIN, top - height)
    return top - height


def render(folder):
    project = json.loads((folder / "project.json").read_text())
    book = (folder / "scripture.md").read_text()
    sections = re.split(r"^## (.+)$", book, flags=re.M)
    chapters = list(zip(sections[1::2], sections[2::2], strict=True))
    pdf = Canvas(str(folder / "scripture.pdf"), pagesize=A5, invariant=True, pageCompression=True)
    pdf.setTitle(project["bookTitle"])
    pdf.setAuthor(project["name"] + " · GOD fictional demonstration")

    def page(folio=True):
        pdf.setFillColor(IVORY)
        pdf.rect(0, 0, WIDTH, HEIGHT, fill=1, stroke=0)
        pdf.setStrokeColor(GOLD)
        pdf.line(MARGIN, 16 * mm, WIDTH - MARGIN, 16 * mm)
        if folio:
            pdf.setFillColor(INK)
            pdf.setFont("Times-Roman", 9)
            pdf.drawCentredString(WIDTH / 2, 11 * mm, str(pdf.getPageNumber()))

    page(False)
    pdf.setStrokeColor(GOLD)
    pdf.rect(12 * mm, 12 * mm, WIDTH - 24 * mm, HEIGHT - 24 * mm)
    pdf.rect(14 * mm, 14 * mm, WIDTH - 28 * mm, HEIGHT - 28 * mm)
    pdf.circle(WIDTH / 2, HEIGHT * 0.71, 19, stroke=1)
    pdf.line(WIDTH / 2 - 25, HEIGHT * .71, WIDTH / 2 + 25, HEIGHT * .71)
    place(pdf, project["bookTitle"], HEIGHT * .57, TITLE)
    place(pdf, project["name"], HEIGHT * .40, TITLE)
    place(pdf, "Fictional demonstration · Library edition", HEIGHT * .25, SMALL)
    pdf.showPage()
    page()
    top = place(pdf, "Contents", HEIGHT - MARGIN, CHAPTER) - 16
    for i, (heading, _) in enumerate(chapters, 3):
        top = place(pdf, f"{heading}  ·  {i}", top, SMALL) - 8
    pdf.showPage()
    for i, (heading, body) in enumerate(chapters, 1):
        page()
        key = f"chapter-{i}"
        pdf.bookmarkPage(key)
        pdf.addOutlineEntry(heading, key)
        top = place(pdf, heading, HEIGHT - MARGIN, CHAPTER) - 24
        for paragraph in re.split(r"\n\s*\n", body.strip()):
            top = place(pdf, paragraph, top) - 12
        pdf.showPage()
    page()
    top = place(pdf, "Prayer and hymn", HEIGHT - MARGIN, CHAPTER) - 20
    top = place(pdf, project["prayer"], top) - 26
    top = place(pdf, project["hymn"]["title"], top, CHAPTER) - 8
    for line in project["hymn"]["lines"]:
        top = place(pdf, line, top) - 3
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folders", nargs="*", type=Path)
    options = cli.parse_args()
    for path in options.folders or sorted(p.parent for p in (ROOT / "example-religions").glob("*/project.json")):
        render(path)
