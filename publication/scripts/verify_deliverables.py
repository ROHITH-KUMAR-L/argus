from __future__ import annotations
import json, zipfile, re
from pathlib import Path
import fitz

SECRET_PATTERNS=[re.compile(r'(?i)api[_-]?key\s*='),re.compile(r'(?i)bearer\s+[A-Za-z0-9._-]+'),re.compile(r'(?<![A-Za-z0-9])sk-[A-Za-z0-9]{12,}')]

def _pdf_pages(path):
 doc=fitz.open(path); text=''.join(p.get_text() for p in doc); return len(doc),text

def _docx_breaks(path):
    with zipfile.ZipFile(path) as z: text=z.read('word/document.xml').decode('utf-8')
    return text.count('w:type=\"page\"')

def verify(root:Path)->dict:
 arts=root/'artifacts'; report_pages,report_text=_pdf_pages(arts/'argus_project_report.pdf'); paper_pages,paper_text=_pdf_pages(arts/'argus_ieee_research_paper.pdf')
 blobs=[report_text,paper_text,(arts/'argus_project_report.docx').read_bytes().decode('latin1'),(arts/'argus_ieee_research_paper.docx').read_bytes().decode('latin1')]
 secret_scan=sum(bool(p.search(b)) for b in blobs for p in SECRET_PATTERNS)
 figures=len(list((root/'publication/figures').glob('*.png')))
 for f in (arts/'argus_project_report.docx',arts/'argus_ieee_research_paper.docx'):
  with zipfile.ZipFile(f) as z: assert 'word/document.xml' in z.namelist()
 return {'report_pages':report_pages,'paper_pages':paper_pages,'secret_scan':secret_scan,'figures':figures,'report_docx_page_breaks':_docx_breaks(arts/'argus_project_report.docx'),'paper_docx_page_breaks':_docx_breaks(arts/'argus_ieee_research_paper.docx'),'report_text_chars':len(report_text),'paper_text_chars':len(paper_text)}

def main():
 root=Path(__file__).resolve().parents[2]; result=verify(root); print(json.dumps(result,indent=2)); assert result['report_pages']==30 and result['paper_pages']==8 and result['secret_scan']==0 and result['figures']>=5
if __name__=='__main__': main()
