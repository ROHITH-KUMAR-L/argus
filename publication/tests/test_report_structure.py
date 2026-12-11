from pathlib import Path
from publication.report.build_report import report_sections, build_report

def test_report_contains_required_sections_and_authors():
    sections = report_sections()
    text = '\n'.join(sections)
    assert 'Ratcheted, Subprocess-Aware' in text
    assert 'Rahul A S' in text and 'Dr. Sowmyarani C N' in text
    assert 'Threat Model' in text and 'Experimental Results' in text

def test_report_pdf_has_exact_pages(tmp_path):
    out = tmp_path/'report.pdf'
    build_report(Path('.'), out, tmp_path/'report.docx')
    import fitz
    assert len(fitz.open(out)) == 30
