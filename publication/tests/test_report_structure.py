"""Report quality checks: substantive content, real front matter, and flow."""

import json
import re
import zipfile
from pathlib import Path

import fitz
import pytest
from docx import Document

from publication.report.build_report import build_report, report_blocks, report_sections


@pytest.fixture(scope="module")
def report(tmp_path_factory):
    directory = tmp_path_factory.mktemp("report")
    pdf, docx = directory / "report.pdf", directory / "report.docx"
    build_report(Path("."), pdf, docx)
    return pdf, docx


def test_report_has_substantial_nonrepeating_content():
    texts = report_sections()
    joined = "\n".join(texts)
    assert len(joined.split()) >= 8500
    assert "Rahul A S" in joined and "Dr. Sowmyarani C N" in joined
    assert "Software Requirements" in joined
    assert "Experimental Results" in joined
    assert "29.9.2" in joined
    assert "21/24" in joined and "24/24" in joined
    assert "this separation is the practical reason" not in joined.lower()


def test_report_has_thirty_pages_with_reference_front_matter(report):
    with fitz.open(report[0]) as pdf:
        assert len(pdf) == 30
        expected = [
            "RV COLLEGE OF ENGINEERING",
            "CERTIFICATE",
            "Acknowledgement",
            "Abstract",
            "Table of Contents",
            "List of Figures and Tables",
        ]
        for page, heading in zip(pdf, expected, strict=False):
            assert heading in page.get_text()
        words = [len(page.get_text().split()) for page in pdf]
        assert sum(words[6:]) >= 8500
        assert min(words[6:]) >= 130, f"Sparse or padded body page: {words}"
        assert len(set(page.get_text() for page in pdf)) == 30


def test_report_has_real_figures_tables_and_page_references(report):
    with fitz.open(report[0]) as pdf:
        text = " ".join(page.get_text() for page in pdf)
        assert sum(len(page.get_images()) for page in pdf) >= 8
        assert "Placeholder" not in text
        assert "Figure 4.1." in text and "Table 8.1." in text
        assert "Contents" in pdf[4].get_text()
        assert "Appendix A" in text
        # Arabically numbered main text begins after six formal front pages.
        assert re.search(r"\b1\b", pdf[6].get_text())


def test_report_docx_is_editable_and_not_thirty_forced_pages(report):
    doc = Document(report[1])
    paragraphs = " ".join(p.text for p in doc.paragraphs)
    assert len(paragraphs.split()) >= 7500
    assert len(doc.tables) >= 10
    assert len(doc.inline_shapes) >= 8
    with zipfile.ZipFile(report[1]) as archive:
        xml = archive.read("word/document.xml").decode()
        styles = archive.read("word/styles.xml").decode()
    assert xml.count('w:type="page"') < 20
    assert "Times New Roman" in styles


def test_report_figures_cannot_cover_body_text(report):
    with fitz.open(report[0]) as pdf:
        for page in pdf:
            images = [
                rectangle
                for image in page.get_images()
                for rectangle in page.get_image_rects(image[0])
            ]
            for word in page.get_text("words"):
                box = fitz.Rect(word[:4])
                for image in images:
                    assert (box & image).get_area() < 0.15 * box.get_area()


def test_every_report_paragraph_survives_layout(report):
    with fitz.open(report[0]) as pdf:
        # A paragraph can span pages; running headers/footers are not its content.
        text = re.sub(
            r"\s+",
            "",
            " ".join(
                page.get_text(clip=fitz.Rect(0, 45, page.rect.width, page.rect.height - 55))
                for page in pdf
            ),
        )
    for block in report_blocks():
        if block.kind == "paragraph":
            assert re.sub(r"\s+", "", block.text) in text, block.text[:90]


def test_contents_and_lists_use_measured_page_references(report):
    layout = json.loads(report[0].with_suffix(".layout.json").read_text())
    with fitz.open(report[0]) as pdf:
        for entry in layout["headings"]:
            if entry["page"].isdigit():
                text = re.sub(r"\s+", " ", pdf[int(entry["page"]) + 5].get_text())
                assert entry["title"] in text
        assert len(layout["figures"]) == 8
        assert len(layout["tables"]) == 10
        for collection in ("figures", "tables"):
            for entry in layout[collection]:
                text = re.sub(r"\s+", " ", pdf[int(entry["page"]) + 5].get_text())
                assert entry["title"] in text


def test_report_preserves_reference_typography_and_numbering(report):
    from publication.report.build_report import styles

    report_styles = styles()
    assert report_styles["body"].fontSize == 12
    assert report_styles["heading"].fontSize == 16
    assert report_styles["subheading"].fontSize == 13
    with zipfile.ZipFile(report[1]) as archive:
        xml = archive.read("word/document.xml").decode()
    assert 'w:fmt="lowerRoman"' in xml
    assert 'w:fmt="decimal"' in xml
    with fitz.open(report[0]) as pdf:
        cover = pdf[0].get_text()
        for usn in ["1RV24CS215", "1RV24CS233", "1RV24CD048", "1RV24CI125"]:
            assert usn in cover
        assert "Dr. Sowmyarani C N" in cover


def test_report_cross_references_are_not_rewritten_twice():
    text = "\n".join(report_sections())
    assert "Figure 4.1 shows" in text
    assert not re.search(r"\bFigure \d+\.\d+\.\d+", text)
