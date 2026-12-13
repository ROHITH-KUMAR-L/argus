from pathlib import Path

from publication.scripts.verify_deliverables import verify


def test_deliverables_verify():
    result = verify(Path("."))
    assert result["report_pages"] == 30
    assert result["paper_pages"] == 8
    assert result["secret_scan"] == 0
    assert result["figures"] >= 5


def test_paper_uses_real_flow_instead_of_manual_page_padding():
    result = verify(Path("."))
    assert result["report_docx_page_breaks"] == 4
    assert result["paper_docx_page_breaks"] == 0
    assert result["paper_embedded_figures"] == 5
    assert min(result["paper_words_per_page"]) >= 280
    assert result["paper_text_words"] >= 5000
    assert result["report_embedded_figures"] == 8
    assert min(result["report_words_per_page"][6:]) >= 130


def test_secret_scan_decompresses_docx_xml(tmp_path):
    from docx import Document

    from publication.scripts.verify_deliverables import _docx_info, secret_findings

    path = tmp_path / "secret-scan-fixture.docx"
    document = Document()
    document.add_paragraph("api_key=pretend-secret")
    document.save(path)
    assert secret_findings(_docx_info(path)["xml"]) == 1
    assert secret_findings("normal academic text") == 0
