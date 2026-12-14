"""Reference-style A4 report with real front matter and measured page references."""

from __future__ import annotations

import json
import re
from dataclasses import replace
from html import escape
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

from publication.paper.build_paper import _fonts, parse_manuscript, read_manuscript
from publication.paper.figures import evidence
from publication.report.figures import build_figures
from publication.scripts.build_manifest import AUTHORS as TEAM

SOURCE = Path(__file__).with_name("manuscript.md")
TITLE = "Ratcheted, Subprocess-Aware Privilege Confinement for Code-Executing Agents"
GUIDE = "Dr. Sowmyarani C N"
WIDTH, HEIGHT = A4
LEFT, RIGHT, TOP, BOTTOM = 72, 58, 58, 55
BODY_W = WIDTH - LEFT - RIGHT
ACK = [
    "The authors acknowledge Dr. Sowmyarani C N, Professor, Department of Computer "
    "Science and Engineering, RV College of Engineering, for guiding this "
    "Experiential Learning project. The work brings together the practical "
    "demands of agent orchestration, policy design, systems programming, and "
    "careful experimental interpretation.",
    "The authors are grateful to the department and the college for the academic "
    "setting in which this project was undertaken. Argus required attention not "
    "only to whether a program worked, but to which authority it exercised, how "
    "its children behaved, and what evidence established the final outcome. "
    "That combination made the project an instructive study in secure software "
    "engineering.",
    "The researchers and maintainers behind Linux Landlock, seccomp, Docker, "
    "Rust, Python, LangChain, and LangGraph are acknowledged for their published "
    "work and open-source tools. The cited agent-security and capability-system "
    "research informed the project's separation of planning, authorization, "
    "execution, and verification.",
    "The project team takes responsibility for the implementation description "
    "and interpretation presented here. The evaluation claims are restricted "
    "to the retained records and supported environment; they do not imply "
    "universal resistance to prompt injection. Figures and aggregate results "
    "are traceable to local evidence rather than constructed to suggest "
    "unmeasured improvements.",
]


def _serialize(block):
    if block.kind in ("title", "heading", "subheading"):
        return {"title": "# ", "heading": "## ", "subheading": "### "}[block.kind] + block.text
    if block.kind == "table":
        return (
            ":::table "
            + block.key
            + "|"
            + block.text
            + "\n"
            + "\n".join("|".join(row) for row in block.rows)
            + "\n:::"
        )
    if block.kind == "figure":
        return ":::figure " + block.key + "|" + block.text
    if block.kind in ("algorithm", "equation"):
        return ":::" + block.kind + "\n" + block.text + "\n:::"
    return block.text


def _paper_section(selector):
    """Reuse verified research material once, with explicit section boundaries."""
    paper = read_manuscript()
    main, _, sub = selector.partition(":")
    start = next(
        i
        for i, b in enumerate(paper)
        if b.kind == "heading" and (b.text.startswith(main + ". ") or b.text == main)
    )
    end = next((i for i in range(start + 1, len(paper)) if paper[i].kind == "heading"), len(paper))
    selected = paper[start + 1 : end]
    if sub:
        start = next(
            i
            for i, b in enumerate(selected)
            if b.kind == "subheading" and b.text.startswith(sub + ". ")
        )
        end = next(
            (i for i in range(start + 1, len(selected)) if selected[i].kind == "subheading"),
            len(selected),
        )
        selected = selected[start:end]
    return "\n\n".join(_serialize(block) for block in selected)


def report_blocks():
    source = SOURCE.read_text(encoding="utf-8")
    expanded = re.sub(
        r"^:::include (.+)$", lambda m: _paper_section(m.group(1)), source, flags=re.MULTILINE
    )
    original = parse_manuscript(expanded)
    chapter, sub, figures, tables = "1", 0, 0, 0
    blocks = []
    for block in original:
        if block.kind == "heading":
            match = re.match(r"(\d+)\.", block.text)
            chapter = match.group(1) if match else "A"
            sub = figures = tables = 0
        elif block.kind == "subheading":
            sub += 1
            name = re.sub(r"^[A-Z]\.\s*", "", block.text)
            block = replace(block, text=f"{chapter}.{sub} {name}")
        elif block.kind == "figure":
            figures += 1
            name = re.sub(r"^Fig\.\s*\d+\.\s*", "", block.text)
            if block.key == "security":
                name = name.replace("(above)", "(left)").replace("(below)", "(right)")
            block = replace(block, text=f"Figure {chapter}.{figures}. {name}")
        elif block.kind == "table":
            tables += 1
            name = re.sub(r"^TABLE [IVX]+\.\s*", "", block.text)
            block = replace(block, text=f"Table {chapter}.{tables}. {name}")
        blocks.append(block)
    figure_refs = {
        b.key: re.match(r"Figure (\d+\.\d+)", b.text).group(1) for b in blocks if b.kind == "figure"
    }
    table_refs = {
        b.key: re.match(r"Table ([\dA-Z]+\.\d+)", b.text).group(1)
        for b in blocks
        if b.kind == "table"
    }
    result = []
    for block in blocks:
        if block.kind == "paragraph":
            text = block.text
            for n, key in [
                (1, "architecture"),
                (2, "ratchet"),
                (3, "security"),
                (4, "latency"),
                (5, "overhead"),
            ]:
                text = re.sub(rf"Figure {n}\b(?!\.\d)", f"Figure {figure_refs[key]}", text)
            text = text.replace("Figures 3–5", "the result figures in Chapter 8")
            for roman, key in [
                ("III", "outcomes"),
                ("IV", "cases"),
                ("II", "setup"),
                ("I", "related"),
            ]:
                text = re.sub(rf"Table {roman}\b", f"Table {table_refs[key]}", text)
            block = replace(block, text=text)
        result.append(block)
    return result


def report_sections():
    return [
        TITLE,
        GUIDE,
        *[f"{a['name']} ({a['usn']})" for a in TEAM],
        *[
            b.text + ("\n" + "\n".join(" | ".join(r) for r in b.rows) if b.rows else "")
            for b in report_blocks()
        ],
    ]


def styles():
    _fonts()
    common = dict(fontName="PaperSerif", textColor=colors.black, allowWidows=0, allowOrphans=0)
    return {
        "body": ParagraphStyle(
            "ReportBody", **common, fontSize=12, leading=14.6, alignment=TA_JUSTIFY, spaceAfter=6
        ),
        "heading": ParagraphStyle(
            "ReportChapter", **common, fontSize=16, leading=19, spaceAfter=10, keepWithNext=True
        ),
        "subheading": ParagraphStyle(
            "ReportSubheading",
            **common,
            fontSize=13,
            leading=16,
            spaceBefore=5,
            spaceAfter=6,
            keepWithNext=True,
        ),
        "caption": ParagraphStyle(
            "ReportCaption", **common, fontSize=10, leading=12, alignment=TA_CENTER, spaceAfter=9
        ),
        "cell": ParagraphStyle("ReportCell", **common, fontSize=10, leading=12),
        "reference": ParagraphStyle(
            "ReportReference",
            **common,
            fontSize=10.5,
            leading=12.6,
            leftIndent=15,
            firstLineIndent=-15,
            spaceAfter=7,
        ),
        "title": ParagraphStyle(
            "ReportTitle", **common, fontSize=21, leading=25, alignment=TA_CENTER, spaceAfter=14
        ),
        "center": ParagraphStyle(
            "ReportCenter", **common, fontSize=12, leading=15, alignment=TA_CENTER, spaceAfter=8
        ),
        "front": ParagraphStyle(
            "ReportFront", **common, fontSize=16, leading=19, alignment=TA_CENTER, spaceAfter=20
        ),
        "toc": ParagraphStyle(
            "ReportTOC",
            **common,
            fontSize=11,
            leading=14,
            spaceBefore=5,
            leftIndent=0,
            rightIndent=22,
        ),
        "list": ParagraphStyle(
            "ReportList",
            **common,
            fontSize=10,
            leading=12,
            spaceBefore=4,
            leftIndent=0,
            rightIndent=22,
        ),
        "equation": ParagraphStyle(
            "ReportEquation",
            **{**common, "fontName": "PaperMath"},
            fontSize=11,
            leading=14,
            alignment=TA_CENTER,
            spaceBefore=5,
            spaceAfter=9,
        ),
        "algorithm": ParagraphStyle(
            "ReportAlgorithm", **common, fontSize=10.5, leading=13, spaceBefore=5, spaceAfter=10
        ),
    }


def _p(text, style, bold=False):
    text = escape(text).replace("\n", "<br/>")
    return Paragraph("<b>" + text + "</b>" if bold else text, style)


def _roman(number):
    values = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    text = ""
    for value, symbol in values:
        while number >= value:
            text += symbol
            number -= value
    return text


def _page_label(number):
    return _roman(number + 4) if number <= 0 else str(number)


class ReportDocument(BaseDocTemplate):
    def beforeDocument(self):
        self.layout_info = {"headings": [], "figures": [], "tables": []}

    def afterFlowable(self, flow):
        role = getattr(flow, "report_role", None)
        if not role:
            return
        title = getattr(flow, "report_label", flow.getPlainText())
        page = self.page - 6
        self.layout_info[role].append({"title": title, "page": _page_label(page)})
        channel = {"headings": "TOCEntry", "figures": "FigureEntry", "tables": "TableEntry"}[role]
        self.notify(channel, (0, escape(title), page))


def _footer(canvas, doc):
    page = doc.page
    if page <= 2:
        return
    canvas.saveState()
    canvas.setFont("PaperSerif", 9)
    if page > 6:
        canvas.drawRightString(
            WIDTH - RIGHT, HEIGHT - 27, "Argus — Privilege Confinement for Code-Executing Agents"
        )
    label = _roman(page - 2) if page <= 6 else str(page - 6)
    canvas.setFont("PaperSerif", 12)
    canvas.drawCentredString(WIDTH / 2, 30, label)
    canvas.restoreState()


def _tag(paragraph, role, label=None):
    paragraph.report_role = role
    if label:
        paragraph.report_label = label
    return paragraph


def _table(rows, sty, widths=None):
    if widths is None:
        widths = [BODY_W / len(rows[0])] * len(rows[0])
    data = [[_p(cell, sty["cell"], bold=(i == 0)) for cell in row] for i, row in enumerate(rows)]
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="CENTER")
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEABOVE", (0, 0), (-1, 0), 0.7, colors.black),
                ("LINEBELOW", (0, 0), (-1, 0), 0.4, colors.black),
                ("LINEBELOW", (0, -1), (-1, -1), 0.7, colors.black),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return table


def _front(sty):
    story = [
        _p("RV COLLEGE OF ENGINEERING®, BENGALURU – 560059", sty["center"], True),
        _p("(Autonomous Institution Affiliated to VTU, Belagavi)", sty["center"]),
        Spacer(1, 18),
        _p("DEPARTMENT OF COMPUTER SCIENCE\nAND ENGINEERING", sty["front"], True),
        Spacer(1, 8),
        _p(TITLE, sty["title"], True),
        _p("Experiential Learning Project Report\n2026–27", sty["center"], True),
        Spacer(1, 12),
        _p("Submitted by", sty["center"], True),
        _table(
            [["Name", "USN"], *[[a["name"], a["usn"]] for a in TEAM]],
            sty,
            [BODY_W * 0.65, BODY_W * 0.35],
        ),
        Spacer(1, 20),
        _p("Under the Guidance of", sty["center"]),
        _p(GUIDE, sty["center"], True),
        _p(
            "Professor\nDepartment of Computer Science and Engineering\n"
            "RV College of Engineering, Bengaluru",
            sty["center"],
        ),
        Spacer(1, 12),
        _p("Theme: SDG 9 — Industry, Innovation and Infrastructure", sty["center"]),
        PageBreak(),
        _p("RV COLLEGE OF ENGINEERING®, BENGALURU – 560059", sty["center"], True),
        _p("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", sty["center"], True),
        Spacer(1, 14),
        _p("CERTIFICATE", sty["front"], True),
    ]
    names = ", ".join(f"{a['name']} ({a['usn']})" for a in TEAM)
    for text in [
        f"This report, titled “{TITLE}”, is submitted by {names}, towards the "
        "Experiential Learning project for the academic year 2026–27 at "
        "RV College of Engineering, Bengaluru.",
        f"The report documents the design, implementation, and evaluation of "
        f"Argus under the guidance of {GUIDE}, Professor, Department of Computer "
        "Science and Engineering. The results and limitations are described "
        "with reference to the retained project evidence.",
        "Faculty certification and examination endorsement are to be completed "
        "by the authorized signatories below. This generated certificate text "
        "does not substitute for their approval.",
    ]:
        story.append(_p(text, sty["body"]))
    story.extend(
        [
            Spacer(1, 25),
            _table(
                [
                    ["Faculty Guide", "Head of the Department"],
                    [GUIDE, "Department of CSE, RVCE"],
                    ["Signature: __________________", "Signature: __________________"],
                ],
                sty,
            ),
            Spacer(1, 24),
            _p("External Examination", sty["center"], True),
            _p(
                "1. Examiner: ____________________    Signature / Date: ____________________",
                sty["body"],
            ),
            _p(
                "2. Examiner: ____________________    Signature / Date: ____________________",
                sty["body"],
            ),
            PageBreak(),
            _tag(_p("Acknowledgement", sty["front"], True), "headings"),
            *[_p(t, sty["body"]) for t in ACK],
            Spacer(1, 16),
            *[_p(f"{a['name']} ({a['usn']})", sty["center"]) for a in TEAM],
            PageBreak(),
            _tag(_p("Abstract", sty["front"], True), "headings"),
        ]
    )
    abstract = _paper_section("Abstract")
    terms = _paper_section("Index Terms")
    story.extend(
        [
            _p(abstract, sty["body"]),
            Spacer(1, 12),
            _p("Keywords: " + terms, sty["body"]),
            PageBreak(),
        ]
    )
    story.append(_tag(_p("Table of Contents", sty["front"], True), "headings"))
    toc = TableOfContents()
    toc.levelStyles = [sty["toc"]]
    toc.dotsMinLevel = 0
    toc.formatter = _page_label
    story.extend(
        [toc, PageBreak(), _tag(_p("List of Figures and Tables", sty["front"], True), "headings")]
    )
    figures = TableOfContents()
    figures._notifyKind = "FigureEntry"
    figures.levelStyles = [sty["list"]]
    figures.dotsMinLevel = 0
    figures.formatter = _page_label
    tables = TableOfContents()
    tables._notifyKind = "TableEntry"
    tables.levelStyles = [sty["list"]]
    tables.dotsMinLevel = 0
    tables.formatter = _page_label
    story.extend(
        [
            _p("List of Figures", sty["subheading"], True),
            figures,
            Spacer(1, 12),
            _p("List of Tables", sty["subheading"], True),
            tables,
            PageBreak(),
        ]
    )
    return story


def _figure(root, key):
    if key == "ratchet":
        return root / "publication/paper/figures/ratchet.png"
    return root / "publication/report/figures" / (key + ".png")


def _short_caption(text):
    match = re.match(r"((?:Figure|Table) [\dA-Z]+\.\d+\.) (.+)", text)
    prefix, title = match.groups()
    title = title.split(". ")[0]
    return prefix + " " + title


def build_pdf(root, pdf):
    sty = styles()
    blocks = report_blocks()
    doc = ReportDocument(
        str(pdf),
        pagesize=A4,
        leftMargin=LEFT,
        rightMargin=RIGHT,
        topMargin=TOP,
        bottomMargin=BOTTOM,
        title=TITLE,
        author=", ".join(a["name"] for a in TEAM),
        allowSplitting=True,
    )
    frame = Frame(
        LEFT,
        BOTTOM,
        BODY_W,
        HEIGHT - TOP - BOTTOM,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )
    doc.addPageTemplates(PageTemplate(id="report", frames=[frame], onPage=_footer))
    story = _front(sty)
    chapter = 0
    for block in blocks:
        if block.kind == "title":
            continue
        if block.kind == "heading":
            if chapter:
                story.append(PageBreak())
            chapter += 1
            story.append(_tag(_p(block.text, sty["heading"], True), "headings"))
        elif block.kind == "subheading":
            story.append(_p(block.text, sty["subheading"], True))
        elif block.kind == "paragraph":
            story.append(_p(block.text, sty["reference"] if chapter == 11 else sty["body"]))
        elif block.kind == "figure":
            image = Image(str(_figure(root, block.key)))
            ratio = min(BODY_W / image.drawWidth, 230 / image.drawHeight)
            if block.key == "ratchet":
                ratio = min(ratio, 330 / image.drawWidth)
            image.drawWidth *= ratio
            image.drawHeight *= ratio
            caption = _tag(_p(block.text, sty["caption"]), "figures", _short_caption(block.text))
            story.append(KeepTogether([Spacer(1, 5), image, Spacer(1, 5), caption]))
        elif block.kind == "table":
            widths = (
                [BODY_W * f for f in (0.26, 0.12, 0.14, 0.48)]
                if block.key == "corpus"
                else [BODY_W * 0.46, *[BODY_W * 0.18] * 3]
                if len(block.rows[0]) == 4
                else [BODY_W * 0.34, BODY_W * 0.33, BODY_W * 0.33]
                if len(block.rows[0]) == 3
                else [BODY_W * 0.36, BODY_W * 0.64]
            )
            caption = _tag(_p(block.text, sty["caption"]), "tables", _short_caption(block.text))
            story.append(KeepTogether([caption, _table(block.rows, sty, widths), Spacer(1, 10)]))
        elif block.kind in ("algorithm", "equation"):
            story.append(KeepTogether([_p(block.text, sty[block.kind])]))
    doc.multiBuild(story)
    return doc.layout_info


def _word_paragraph(doc, text, size=12, bold=False, center=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = Pt(14.6 if size == 12 else size * 1.2)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.bold = bold
    return p


def _word_table(doc, rows):
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.autofit = False
    for row, data in zip(table.rows, rows, strict=True):
        for cell, text in zip(row.cells, data, strict=True):
            cell.width = Inches(6.45 / len(rows[0]))
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = Pt(12)
            run = p.add_run(text)
            run.font.size = Pt(10)
    header = OxmlElement("w:tblHeader")
    table.rows[0]._tr.get_or_add_trPr().append(header)
    for edge, row in [("top", table.rows[0]), ("bottom", table.rows[-1])]:
        for cell in row.cells:
            borders = OxmlElement("w:tcBorders")
            border = OxmlElement("w:" + edge)
            border.set(qn("w:val"), "single")
            border.set(qn("w:sz"), "4")
            borders.append(border)
            cell._tc.get_or_add_tcPr().append(borders)
    return table


def _word_numbering(section, format_name, header=False):
    section.footer.is_linked_to_previous = False
    section.header.is_linked_to_previous = False
    numbering = OxmlElement("w:pgNumType")
    numbering.set(qn("w:fmt"), format_name)
    numbering.set(qn("w:start"), "1")
    section._sectPr.append(numbering)
    paragraph = section.footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)
    if header:
        paragraph = section.header.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        run = paragraph.add_run("Argus — Privilege Confinement for Code-Executing Agents")
        run.font.name = "Times New Roman"
        run.font.size = Pt(9)


def build_docx(root, out, layout):
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(WIDTH / 72), Inches(HEIGHT / 72)
    section.left_margin, section.right_margin = Inches(LEFT / 72), Inches(RIGHT / 72)
    section.top_margin, section.bottom_margin = Inches(TOP / 72), Inches(BOTTOM / 72)
    for name in ("Normal", "Title", "Heading 1", "Heading 2", "Caption"):
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.color.rgb = RGBColor(0, 0, 0)
    doc.styles["Normal"].font.size = Pt(12)
    doc.styles["Normal"].paragraph_format.line_spacing = Pt(14.6)
    doc.styles["Heading 1"].font.size = Pt(16)
    doc.styles["Heading 2"].font.size = Pt(13)
    for text, size in [
        ("RV COLLEGE OF ENGINEERING®, BENGALURU – 560059", 12),
        ("(Autonomous Institution Affiliated to VTU, Belagavi)", 12),
        ("DEPARTMENT OF COMPUTER SCIENCE\nAND ENGINEERING", 16),
        (TITLE, 21),
        ("Experiential Learning Project Report\n2026–27", 12),
        ("Submitted by", 12),
    ]:
        _word_paragraph(doc, text, size, bold=("Autonomous" not in text), center=True)
    _word_table(doc, [["Name", "USN"], *[[a["name"], a["usn"]] for a in TEAM]])
    for text in [
        "Under the Guidance of",
        GUIDE,
        "Professor\nDepartment of Computer Science and Engineering\n"
        "RV College of Engineering, Bengaluru",
        "Theme: SDG 9 — Industry, Innovation and Infrastructure",
    ]:
        _word_paragraph(doc, text, center=True)
    doc.add_page_break()
    _word_paragraph(doc, "RV COLLEGE OF ENGINEERING®, BENGALURU – 560059", bold=True, center=True)
    _word_paragraph(doc, "CERTIFICATE", 16, True, True)
    names = ", ".join(f"{a['name']} ({a['usn']})" for a in TEAM)
    _word_paragraph(
        doc,
        f"This report, titled “{TITLE}”, is submitted by {names} "
        "towards the Experiential Learning project, 2026–27, at RV "
        "College of Engineering, Bengaluru.",
    )
    _word_paragraph(
        doc,
        f"The report documents design, implementation, and "
        f"evaluation under the guidance of {GUIDE}, Professor, CSE.",
    )
    _word_paragraph(
        doc,
        "Faculty certification and examination endorsement are "
        "to be completed by authorized signatories. This generated "
        "certificate text does not substitute for their approval.",
    )
    _word_table(
        doc,
        [
            ["Faculty Guide", "Head of the Department"],
            [GUIDE, "Department of CSE, RVCE"],
            ["Signature: __________________", "Signature: __________________"],
        ],
    )
    _word_paragraph(doc, "External Examination", bold=True, center=True)
    _word_paragraph(doc, "1. Examiner: ______________  Signature / Date: ______________")
    _word_paragraph(doc, "2. Examiner: ______________  Signature / Date: ______________")
    roman = doc.add_section(WD_SECTION_START.NEW_PAGE)
    _word_numbering(roman, "lowerRoman")
    _word_paragraph(doc, "Acknowledgement", 16, True, True)
    for text in ACK:
        _word_paragraph(doc, text)
    for a in TEAM:
        _word_paragraph(doc, f"{a['name']} ({a['usn']})", center=True)
    doc.add_page_break()
    _word_paragraph(doc, "Abstract", 16, True, True)
    _word_paragraph(doc, _paper_section("Abstract"))
    _word_paragraph(doc, "Keywords: " + _paper_section("Index Terms"))
    doc.add_page_break()
    _word_paragraph(doc, "Table of Contents", 16, True, True)
    for entry in layout["headings"]:
        _word_paragraph(
            doc, entry["title"] + "  ................................  " + entry["page"], 11
        )
    doc.add_page_break()
    _word_paragraph(doc, "List of Figures and Tables", 16, True, True)
    for key, title in [("figures", "List of Figures"), ("tables", "List of Tables")]:
        _word_paragraph(doc, title, 13, True)
        for entry in layout[key]:
            _word_paragraph(doc, entry["title"] + "  ........  " + entry["page"], 10)
    main = doc.add_section(WD_SECTION_START.NEW_PAGE)
    _word_numbering(main, "decimal", header=True)
    chapters = 0
    for block in report_blocks():
        if block.kind == "title":
            continue
        if block.kind == "heading":
            p = doc.add_paragraph(block.text, "Heading 1")
            p.paragraph_format.page_break_before = bool(chapters)
            chapters += 1
        elif block.kind == "subheading":
            doc.add_paragraph(block.text, "Heading 2")
        elif block.kind == "paragraph":
            _word_paragraph(doc, block.text, 10.5 if chapters == 11 else 12)
        elif block.kind == "figure":
            from PIL import Image as PILImage

            with PILImage.open(_figure(root, block.key)) as image:
                width, height = image.size
            points = min(BODY_W, 230 * width / height)
            if block.key == "ratchet":
                points = min(points, 330)
            p = doc.add_paragraph()
            p.paragraph_format.keep_with_next = True
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(str(_figure(root, block.key)), width=Inches(points / 72))
            _word_paragraph(doc, block.text, 10, center=True)
        elif block.kind == "table":
            _word_paragraph(doc, block.text, 10, center=True)
            _word_table(doc, block.rows)
        elif block.kind in ("algorithm", "equation"):
            _word_paragraph(doc, block.text, 10.5, center=(block.kind == "equation"))
    doc.core_properties.title = TITLE
    doc.core_properties.author = ", ".join(a["name"] for a in TEAM)
    doc.core_properties.subject = "Experiential Learning Project Report, 2026–27"
    doc.save(out)


def build_report(root: Path, pdf: Path, docx: Path):
    evidence(root)
    pdf.parent.mkdir(parents=True, exist_ok=True)
    docx.parent.mkdir(parents=True, exist_ok=True)
    if not (root / "publication/report/figures/utility.png").exists():
        build_figures(root)
    layout = build_pdf(root, pdf)
    build_docx(root, docx, layout)
    pdf.with_suffix(".layout.json").write_text(json.dumps(layout, indent=2) + "\n")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--pdf", default="artifacts/argus_project_report.pdf")
    parser.add_argument("--docx", default="artifacts/argus_project_report.docx")
    args = parser.parse_args()
    build_report(Path(args.root), Path(args.pdf), Path(args.docx))
