"""Verify exported files, not merely the presence of source images or breaks."""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

import fitz

SECRET_PATTERNS = [
    re.compile(r"(?i)api[_-]?key\s*="),
    re.compile(r"(?i)bearer\s+[A-Za-z0-9._-]+"),
    re.compile(r"(?<![A-Za-z0-9])sk-[A-Za-z0-9]{12,}"),
]


def secret_findings(text: str) -> int:
    return sum(bool(pattern.search(text)) for pattern in SECRET_PATTERNS)


def _pdf_info(path: Path) -> dict:
    with fitz.open(path) as document:
        texts = [page.get_text() for page in document]
        return {
            "pages": len(document),
            "text": "\n".join(texts),
            "words_per_page": [len(text.split()) for text in texts],
            "images": sum(len(page.get_images()) for page in document),
        }


def _docx_info(path: Path) -> dict:
    with zipfile.ZipFile(path) as archive:
        document = archive.read("word/document.xml").decode("utf-8")
        xml = "\n".join(
            archive.read(name).decode("utf-8")
            for name in archive.namelist()
            if name.endswith(".xml")
        )
    return {"xml": xml, "breaks": document.count('w:type="page"')}


def verify(root: Path) -> dict:
    artifacts = root / "artifacts"
    report = _pdf_info(artifacts / "argus_project_report.pdf")
    paper = _pdf_info(artifacts / "argus_ieee_research_paper.pdf")
    report_docx = _docx_info(artifacts / "argus_project_report.docx")
    paper_docx = _docx_info(artifacts / "argus_ieee_research_paper.docx")
    return {
        "report_pages": report["pages"],
        "paper_pages": paper["pages"],
        "secret_scan": sum(
            secret_findings(text)
            for text in [
                report["text"],
                paper["text"],
                report_docx["xml"],
                paper_docx["xml"],
            ]
        ),
        "figures": report["images"] + paper["images"],
        "report_docx_page_breaks": report_docx["breaks"],
        "paper_docx_page_breaks": paper_docx["breaks"],
        "report_text_chars": len(report["text"]),
        "paper_text_chars": len(paper["text"]),
        "paper_text_words": len(paper["text"].split()),
        "paper_words_per_page": paper["words_per_page"],
        "paper_embedded_figures": paper["images"],
        "report_embedded_figures": report["images"],
        "report_words_per_page": report["words_per_page"],
        "report_text_words": len(report["text"].split()),
    }


def main():
    result = verify(Path(__file__).resolve().parents[2])
    print(json.dumps(result, indent=2))
    assert result["report_pages"] == 30
    assert result["paper_pages"] == 8
    assert result["secret_scan"] == 0
    assert result["paper_embedded_figures"] == 5
    assert result["paper_text_words"] >= 5000
    assert min(result["paper_words_per_page"]) >= 280
    assert result["paper_docx_page_breaks"] == 0
    assert result["report_docx_page_breaks"] == 4
    assert result["report_embedded_figures"] == 8
    assert min(result["report_words_per_page"][6:]) >= 130


if __name__ == "__main__":
    main()
