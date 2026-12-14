"""Build the reference-style paper with continuous, non-truncating text flow.

The Markdown manuscript is the shared source for PDF and editable DOCX. Page
counts are measured after layout, never produced by blank pages or clipping.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    FrameBreak,
    Image,
    KeepTogether,
    NextPageTemplate,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from publication.paper.figures import build_figures, evidence
from publication.scripts.build_manifest import AUTHORS as AUTHOR_METADATA

AUTHORS = [author["name"] for author in AUTHOR_METADATA]
EMAILS = [author["email"] for author in AUTHOR_METADATA]
SOURCE = Path(__file__).with_name("manuscript.md")
PAGE_W, PAGE_H = letter
MARGIN, GUTTER = 45, 18
CONTENT_W = PAGE_W - 2 * MARGIN
COLUMN_W = (CONTENT_W - GUTTER) / 2


@dataclass(frozen=True)
class Block:
    kind: str
    text: str
    key: str = ""
    rows: tuple[tuple[str, ...], ...] = ()


def read_manuscript(path: Path = SOURCE) -> list[Block]:
    return parse_manuscript(path.read_text(encoding="utf-8"))


def parse_manuscript(text: str) -> list[Block]:
    """Parse the deliberately small publication markup, preserving every block."""
    lines = text.splitlines()
    blocks, paragraph = [], []

    def flush():
        if paragraph:
            blocks.append(Block("paragraph", " ".join(paragraph)))
            paragraph.clear()

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            flush()
        elif line.startswith(":::table "):
            flush()
            key, caption = line[len(":::table ") :].split("|", 1)
            i += 1
            rows = []
            while i < len(lines) and lines[i].strip() != ":::":
                rows.append(tuple(lines[i].split("|")))
                i += 1
            if i == len(lines):
                raise ValueError(f"Unterminated table: {key}")
            blocks.append(Block("table", caption, key, tuple(rows)))
        elif line.startswith(":::figure "):
            flush()
            key, caption = line[len(":::figure ") :].split("|", 1)
            blocks.append(Block("figure", caption, key))
        elif line in (":::algorithm", ":::equation"):
            flush()
            kind = line.removeprefix(":::")
            items = []
            i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                items.append(lines[i])
                i += 1
            if i == len(lines):
                raise ValueError(f"Unterminated {kind}")
            blocks.append(Block(kind, "\n".join(items)))
        elif line.startswith("### "):
            flush()
            blocks.append(Block("subheading", line[4:]))
        elif line.startswith("## "):
            flush()
            blocks.append(Block("heading", line[3:]))
        elif line.startswith("# "):
            flush()
            blocks.append(Block("title", line[2:]))
        else:
            paragraph.append(line)
        i += 1
    flush()
    return blocks


def paper_text() -> list[str]:
    """Expose the actual manuscript for structural checks, not a separate draft."""
    return [
        "\n".join(AUTHORS + EMAILS),
        *[
            b.text + ("\n" + "\n".join(" | ".join(row) for row in b.rows) if b.rows else "")
            for b in read_manuscript()
        ],
    ]


def _fonts():
    directory = Path("/usr/share/fonts/liberation")
    for name, file in (
        ("PaperSerif", "LiberationSerif-Regular.ttf"),
        ("PaperSerif-Bold", "LiberationSerif-Bold.ttf"),
        ("PaperSerif-Italic", "LiberationSerif-Italic.ttf"),
        ("PaperSerif-BoldItalic", "LiberationSerif-BoldItalic.ttf"),
    ):
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, str(directory / file)))
    pdfmetrics.registerFontFamily(
        "PaperSerif",
        normal="PaperSerif",
        bold="PaperSerif-Bold",
        italic="PaperSerif-Italic",
        boldItalic="PaperSerif-BoldItalic",
    )
    if "PaperMath" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(
            TTFont(
                "PaperMath",
                "/usr/share/fonts/noto/NotoSansMath-Regular.ttf",
            )
        )


def _styles() -> dict[str, ParagraphStyle]:
    _fonts()
    base = dict(
        fontName="PaperSerif",
        textColor=colors.black,
        splitLongWords=True,
        allowWidows=0,
        allowOrphans=0,
    )
    return {
        "body": ParagraphStyle(
            "Body",
            **base,
            fontSize=10,
            leading=11.4,
            alignment=TA_JUSTIFY,
            firstLineIndent=10,
            spaceAfter=3.2,
        ),
        "abstract": ParagraphStyle(
            "Abstract", **base, fontSize=9, leading=10.4, alignment=TA_JUSTIFY, spaceAfter=5.5
        ),
        "heading": ParagraphStyle(
            "Section",
            **base,
            fontSize=10,
            leading=12,
            alignment=TA_CENTER,
            spaceBefore=8,
            spaceAfter=5,
            keepWithNext=True,
        ),
        "subheading": ParagraphStyle(
            "Subsection",
            **base,
            fontSize=10,
            leading=11.5,
            spaceBefore=5,
            spaceAfter=3.5,
            keepWithNext=True,
        ),
        "caption": ParagraphStyle("Caption", **base, fontSize=8, leading=9.2, spaceAfter=6),
        "tablecap": ParagraphStyle(
            "TableCaption",
            **base,
            fontSize=8,
            leading=9.2,
            alignment=TA_CENTER,
            spaceBefore=4,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "cell": ParagraphStyle("Cell", **base, fontSize=8, leading=9.2),
        "reference": ParagraphStyle(
            "Reference",
            **base,
            fontSize=8,
            leading=9.2,
            leftIndent=13,
            firstLineIndent=-13,
            spaceAfter=3,
        ),
        "algorithm": ParagraphStyle("Algorithm", **base, fontSize=8.4, leading=10, spaceAfter=6),
        "equation": ParagraphStyle(
            "Equation",
            **{**base, "fontName": "PaperMath"},
            fontSize=9,
            leading=11,
            alignment=TA_CENTER,
            spaceBefore=4,
            spaceAfter=6,
        ),
        "title": ParagraphStyle(
            "Title", **base, fontSize=23, leading=26, alignment=TA_CENTER, spaceAfter=12
        ),
        "author": ParagraphStyle(
            "Author", **base, fontSize=10, leading=12, alignment=TA_CENTER, spaceAfter=3
        ),
        "affiliation": ParagraphStyle(
            "Affiliation", **base, fontSize=8.4, leading=10, alignment=TA_CENTER
        ),
        "email": ParagraphStyle("Email", **base, fontSize=7.3, leading=9, alignment=TA_CENTER),
    }


def _p(text: str, style: ParagraphStyle) -> Paragraph:
    # Preserve mathematical glyphs as Unicode in the embedded serif face.
    return Paragraph(escape(text).replace("\n", "<br/>"), style)


def _authors(styles):
    cells = []
    for author in AUTHOR_METADATA:
        cells.append(
            [
                _p(author["name"], styles["author"]),
                _p(
                    "Dept. of Computer Science\nand Engineering\n"
                    "RV College of Engineering\nBengaluru, India",
                    styles["affiliation"],
                ),
                _p(author["email"], styles["email"]),
            ]
        )
    table = Table([cells], colWidths=[CONTENT_W / 4] * 4)
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 1),
                ("RIGHTPADDING", (0, 0), (-1, -1), 1),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return table


def build_pdf(root: Path, out: Path) -> None:
    styles = _styles()
    blocks = read_manuscript()
    title = _p(blocks[0].text, styles["title"])
    authors = _authors(styles)
    # Derive the first-page body boundary from real font/table measurements.
    title_height = title.wrap(CONTENT_W, PAGE_H)[1] + 12
    author_height = authors.wrap(CONTENT_W, PAGE_H)[1]
    head_height = title_height + author_height + 12
    top, bottom = PAGE_H - 54, 54
    first_body_top = top - head_height
    doc = BaseDocTemplate(
        str(out),
        pagesize=letter,
        title=blocks[0].text,
        author=", ".join(AUTHORS),
        subject="Argus security evaluation manuscript",
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=54,
        bottomMargin=54,
        allowSplitting=True,
    )

    def frame(x, y, w, h, name):
        return Frame(
            x, y, w, h, id=name, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0
        )

    doc.addPageTemplates(
        [
            PageTemplate(
                id="first",
                frames=[
                    frame(MARGIN, first_body_top, CONTENT_W, head_height, "title"),
                    frame(MARGIN, bottom, COLUMN_W, first_body_top - bottom, "first-left"),
                    frame(
                        MARGIN + COLUMN_W + GUTTER,
                        bottom,
                        COLUMN_W,
                        first_body_top - bottom,
                        "first-right",
                    ),
                ],
            ),
            PageTemplate(
                id="body",
                frames=[
                    frame(MARGIN, bottom, COLUMN_W, top - bottom, "left"),
                    frame(MARGIN + COLUMN_W + GUTTER, bottom, COLUMN_W, top - bottom, "right"),
                ],
            ),
        ]
    )
    story = [title, authors, NextPageTemplate("body"), FrameBreak()]
    section = ""
    for block in blocks[1:]:
        if block.kind == "heading":
            section = block.text
            if section in ("Abstract", "Index Terms"):
                continue
            story.append(_p(section.upper(), styles["heading"]))
        elif block.kind == "subheading":
            story.append(Paragraph("<i>" + escape(block.text) + "</i>", styles["subheading"]))
        elif block.kind == "paragraph":
            if section in ("Abstract", "Index Terms"):
                label = "Abstract—" if section == "Abstract" else "Index Terms—"
                story.append(
                    Paragraph(
                        "<b>" + escape(label) + "</b>" + escape(block.text),
                        styles["abstract"],
                    )
                )
            else:
                story.append(
                    _p(
                        block.text,
                        styles["reference"] if section == "References" else styles["body"],
                    )
                )
        elif block.kind == "figure":
            image = Image(str(root / "publication/paper/figures" / (block.key + ".png")))
            image.drawHeight *= COLUMN_W / image.drawWidth
            image.drawWidth = COLUMN_W
            story.append(
                KeepTogether(
                    [
                        Spacer(1, 4),
                        image,
                        Spacer(1, 4),
                        _p(block.text, styles["caption"]),
                    ]
                )
            )
        elif block.kind == "table":
            data = [[_p(c, styles["cell"]) for c in row] for row in block.rows]
            fractions = {
                "related": [0.31, 0.32, 0.37],
                "setup": [0.37, 0.63],
                "outcomes": [0.52, 0.16, 0.16, 0.16],
                "cases": [0.55, 0.15, 0.15, 0.15],
            }[block.key]
            table = Table(
                data, colWidths=[COLUMN_W * f for f in fractions], hAlign="CENTER", repeatRows=1
            )
            table.setStyle(
                TableStyle(
                    [
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LINEABOVE", (0, 0), (-1, 0), 0.7, colors.black),
                        ("LINEBELOW", (0, 0), (-1, 0), 0.4, colors.black),
                        ("LINEBELOW", (0, -1), (-1, -1), 0.7, colors.black),
                        ("TOPPADDING", (0, 0), (-1, -1), 2),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                        ("LEFTPADDING", (0, 0), (-1, -1), 3),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                    ]
                )
            )
            story.append(
                KeepTogether(
                    [
                        _p(block.text, styles["tablecap"]),
                        table,
                        Spacer(1, 6),
                    ]
                )
            )
        elif block.kind in ("algorithm", "equation"):
            story.append(KeepTogether([_p(block.text, styles[block.kind])]))
        else:
            raise ValueError(f"Unsupported block: {block.kind}")
    doc.build(story)


def _set_columns(section, count):
    cols = section._sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        section._sectPr.append(cols)
    cols.set(qn("w:num"), str(count))
    cols.set(qn("w:space"), str(GUTTER * 20))


def build_docx(root: Path, out: Path) -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = Inches(0.75)
    section.left_margin = section.right_margin = Inches(0.625)
    _set_columns(section, 1)
    for name in ("Normal", "Title", "Heading 1", "Heading 2", "Caption"):
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.color.rgb = None
    normal = doc.styles["Normal"]
    normal.font.size = Pt(10)
    normal.paragraph_format.line_spacing = Pt(11.4)
    normal.paragraph_format.space_after = Pt(3.2)
    normal.paragraph_format.first_line_indent = Pt(10)
    normal.paragraph_format.widow_control = True
    for name in ("Heading 1", "Heading 2"):
        style = doc.styles[name]
        style.font.size = Pt(10)
        style.font.bold = False
        style.paragraph_format.keep_with_next = True
    doc.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.styles["Heading 2"].font.italic = True
    blocks = read_manuscript()
    title = doc.add_paragraph(blocks[0].text)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.first_line_indent = Pt(0)
    title.paragraph_format.line_spacing = Pt(26)
    title.paragraph_format.space_after = Pt(12)
    title.runs[0].font.size = Pt(23)
    authors = doc.add_table(rows=1, cols=4)
    authors.autofit = False
    for cell, author in zip(authors.rows[0].cells, AUTHOR_METADATA, strict=True):
        cell.width = Inches(7.25 / 4)
        lines = [
            (author["name"], 10),
            ("Dept. of Computer Science\nand Engineering", 8.4),
            ("RV College of Engineering\nBengaluru, India", 8.4),
            (author["email"], 7.3),
        ]
        for i, (text, size) in enumerate(lines):
            p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = Pt(10)
            p.add_run(text).font.size = Pt(size)
    body_section = doc.add_section(WD_SECTION_START.CONTINUOUS)
    _set_columns(body_section, 2)
    section_name = ""
    for block in blocks[1:]:
        if block.kind == "heading":
            section_name = block.text
            if section_name not in ("Abstract", "Index Terms"):
                doc.add_paragraph(section_name.upper(), "Heading 1")
        elif block.kind == "subheading":
            doc.add_paragraph(block.text, "Heading 2")
        elif block.kind == "paragraph":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            if section_name in ("Abstract", "Index Terms"):
                label = "Abstract—" if section_name == "Abstract" else "Index Terms—"
                p.paragraph_format.first_line_indent = Pt(0)
                p.add_run(label).bold = True
                p.add_run(block.text)
                for run in p.runs:
                    run.font.size = Pt(9)
            else:
                p.add_run(block.text)
                if section_name == "References":
                    p.paragraph_format.left_indent = Pt(13)
                    p.paragraph_format.first_line_indent = Pt(-13)
                    for run in p.runs:
                        run.font.size = Pt(8)
        elif block.kind == "figure":
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(
                str(root / "publication/paper/figures" / (block.key + ".png")),
                width=Inches(3.5),
            )
            caption = doc.add_paragraph(block.text, "Caption")
            caption.paragraph_format.first_line_indent = Pt(0)
            for run in caption.runs:
                run.font.size = Pt(8)
        elif block.kind == "table":
            cap = doc.add_paragraph(block.text, "Caption")
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.paragraph_format.keep_with_next = True
            cap.paragraph_format.first_line_indent = Pt(0)
            table = doc.add_table(rows=len(block.rows), cols=len(block.rows[0]))
            table.autofit = False
            widths = {
                "related": [0.31, 0.32, 0.37],
                "setup": [0.37, 0.63],
                "outcomes": [0.52, 0.16, 0.16, 0.16],
                "cases": [0.55, 0.15, 0.15, 0.15],
            }[block.key]
            for row, data in zip(table.rows, block.rows, strict=True):
                for cell, text, width in zip(row.cells, data, widths, strict=True):
                    cell.width = Inches(3.5 * width)
                    p = cell.paragraphs[0]
                    p.paragraph_format.first_line_indent = Pt(0)
                    p.paragraph_format.space_after = Pt(2)
                    p.paragraph_format.line_spacing = Pt(9.2)
                    p.add_run(text).font.size = Pt(8)
            repeat = OxmlElement("w:tblHeader")
            table.rows[0]._tr.get_or_add_trPr().append(repeat)
            for edge, row in (("top", table.rows[0]), ("bottom", table.rows[-1])):
                for cell in row.cells:
                    borders = OxmlElement("w:tcBorders")
                    border = OxmlElement("w:" + edge)
                    border.set(qn("w:val"), "single")
                    border.set(qn("w:sz"), "4")
                    borders.append(border)
                    cell._tc.get_or_add_tcPr().append(borders)
        elif block.kind in ("algorithm", "equation"):
            p = doc.add_paragraph(block.text)
            p.paragraph_format.first_line_indent = Pt(0)
            for run in p.runs:
                run.font.size = Pt(8.5 if block.kind == "algorithm" else 9)
    doc.core_properties.title = blocks[0].text
    doc.core_properties.author = ", ".join(AUTHORS)
    doc.core_properties.subject = "Argus reference-style security research paper"
    doc.save(out)


def build_paper(root: Path, pdf: Path, docx: Path) -> None:
    pdf.parent.mkdir(parents=True, exist_ok=True)
    docx.parent.mkdir(parents=True, exist_ok=True)
    evidence(root)  # Reject inconsistent raw data before authoring a claim.
    if not (root / "publication/paper/figures/overhead.png").exists():
        build_figures(root)
    build_pdf(root, pdf)
    build_docx(root, docx)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--pdf", default="artifacts/argus_ieee_research_paper.pdf")
    parser.add_argument("--docx", default="artifacts/argus_ieee_research_paper.docx")
    args = parser.parse_args()
    build_paper(Path(args.root), Path(args.pdf), Path(args.docx))
