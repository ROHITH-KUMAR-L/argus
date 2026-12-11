from pathlib import Path
from publication.scripts.verify_deliverables import verify

def test_deliverables_verify():
    result=verify(Path('.'))
    assert result['report_pages']==30
    assert result['paper_pages']==8
    assert result['secret_scan']==0
    assert result['figures'] >= 5
