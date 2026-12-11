from pathlib import Path
from publication.paper.build_paper import paper_text, build_paper

def test_paper_has_ieee_sections_and_authors():
    text='\n'.join(paper_text())
    assert 'Abstract' in text and 'Index Terms' in text
    assert 'Rahul A S' in text and 'rahulas.cs24@rvce.edu.in' in text
    assert 'Landlock' in text and 'Experimental Results' in text

def test_paper_pdf_has_exact_pages(tmp_path):
    out=tmp_path/'paper.pdf'; build_paper(Path('.'),out,tmp_path/'paper.docx')
    import fitz
    assert len(fitz.open(out)) == 8

def test_paper_title_is_not_duplicated_in_pdf(tmp_path):
    out=tmp_path/'paper.pdf'; build_paper(Path('.'),out,tmp_path/'paper.docx')
    import fitz
    first=fitz.open(out)[0].get_text()
    assert first.count('Ratcheted, Subprocess-Aware Privilege Confinement for Code-Executing Agents') == 1
