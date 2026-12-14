"""Regression checks for a substantive, flowing reference-style manuscript."""

import re
import zipfile
from pathlib import Path

import fitz
import pytest
from docx import Document

from publication.paper.build_paper import build_paper, paper_text, read_manuscript


@pytest.fixture(scope="module")
def paper(tmp_path_factory):
    directory = tmp_path_factory.mktemp("paper")
    pdf, docx = directory / "paper.pdf", directory / "paper.docx"
    build_paper(Path("."), pdf, docx)
    return pdf, docx


def normalize(text):
    return re.sub(r"\s+", " ", text).strip()


def test_manuscript_has_research_depth_and_ten_related_works():
    text = "\n".join(paper_text())
    assert len(text.split()) >= 5000, "Eight pages must contain substantive research."
    for heading in [
        "Abstract",
        "Background and Related Work",
        "Problem Formulation",
        "Proposed System and Implementation",
        "Experimental Setup",
        "Experimental Results and Comparative Analysis",
        "Conclusion",
    ]:
        assert heading in text
    for work in [
        "ReAct",
        "Toolformer",
        "Greshake",
        "InjecAgent",
        "AgentDojo",
        "Progent",
        "CaMeL",
        "Saltzer",
        "Capsicum",
        "Firecracker",
    ]:
        assert work in text
    for number in range(1, 13):
        assert f"[{number}]" in text
    assert "21/24" in text and "24/24" in text
    assert "deterministic" in text and "not a measurement of live-model" in text


def test_pdf_flows_into_eight_substantive_pages(paper):
    with fitz.open(paper[0]) as pdf:
        assert len(pdf) == 8
        words = [len(page.get_text().split()) for page in pdf]
        assert sum(words) >= 5000
        assert min(words) >= 280, f"Sparse or padded page: {words}"
        # Both columns must contain meaningful body text on every page.
        for page in pdf:
            left = [w for w in page.get_text("words") if w[0] < 300 and w[1] > 180]
            right = [w for w in page.get_text("words") if w[0] > 300 and w[1] > 180]
            assert len(left) > 70 and len(right) > 70


def test_pdf_preserves_final_content_and_unique_author_block(paper):
    with fitz.open(paper[0]) as pdf:
        text = normalize(" ".join(page.get_text() for page in pdf))
    for phrase in [
        "Argus: Ratcheted, Subprocess-Aware Privilege Confinement",
        "Algorithm 1.",
        "TABLE IV.",
        "REFERENCES",
        "No significance claim",
    ]:
        assert phrase in text
    assert text.count("rahulas.cs24@rvce.edu.in") == 1
    assert "AUTHORITY" not in text  # No decorative all-capital banner.
    assert "Seccomp BPF" in text  # Last bibliography entry cannot be truncated.


def test_pdf_uses_readable_serif_body_and_embedded_figures(paper):
    with fitz.open(paper[0]) as pdf:
        spans = [
            span
            for page in pdf
            for block in page.get_text("dict")["blocks"]
            if "lines" in block
            for line in block["lines"]
            for span in line["spans"]
        ]
        body = [s for s in spans if len(s["text"].strip()) > 70]
        assert body
        assert sum("Serif" in s["font"] for s in body) / len(body) > 0.9
        assert min(s["size"] for s in body) >= 8.0  # References/captions can be 8 pt.
        assert sum(len(page.get_images()) for page in pdf) >= 5
        for page in pdf:
            for word in page.get_text("words"):
                assert 25 <= word[0] <= word[2] <= 590
                assert 25 <= word[1] <= word[3] <= 770


def test_docx_is_editable_continuous_two_column_manuscript(paper):
    doc = Document(paper[1])
    text = normalize(" ".join(p.text for p in doc.paragraphs))
    assert len(text.split()) >= 4500
    table_text = " ".join(
        cell.text for table in doc.tables for row in table.rows for cell in row.cells
    )
    assert table_text.count("rahulas.cs24@rvce.edu.in") == 1
    assert len(doc.inline_shapes) == 5
    assert len(doc.tables) >= 5  # Four academic tables plus author block.
    with zipfile.ZipFile(paper[1]) as archive:
        xml = archive.read("word/document.xml").decode()
    assert 'w:num="2"' in xml
    assert 'w:type="page"' not in xml, "No page-count padding by forced page breaks."
    assert "Times New Roman" in archive_font_names(paper[1])


def archive_font_names(path):
    with zipfile.ZipFile(path) as archive:
        return archive.read("word/styles.xml").decode()


def test_no_manuscript_paragraph_is_silently_truncated(paper):
    def compact(text):
        return re.sub(r"\s+", "", text)

    with fitz.open(paper[0]) as pdf:
        text = compact(" ".join(page.get_text() for page in pdf))
    for block in read_manuscript():
        if block.kind == "paragraph":
            assert compact(block.text) in text, block.text[:100]


def test_figures_cannot_cover_pdf_text(paper):
    with fitz.open(paper[0]) as pdf:
        for number, page in enumerate(pdf, 1):
            rectangles = [
                rectangle
                for image in page.get_images()
                for rectangle in page.get_image_rects(image[0])
            ]
            for word in page.get_text("words"):
                box = fitz.Rect(word[:4])
                for image_box in rectangles:
                    assert (box & image_box).get_area() < 0.15 * box.get_area(), (
                        number,
                        word[4],
                        "overlaps figure",
                    )


def test_mathematical_subset_symbol_has_a_real_font_glyph():
    from reportlab.pdfbase import pdfmetrics

    from publication.paper.build_paper import _styles

    font = pdfmetrics.getFont(_styles()["equation"].fontName)
    assert ord("⊆") in font.face.charWidths, "A missing glyph makes invariant (1) meaningless."
