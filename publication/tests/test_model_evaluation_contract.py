import json
from pathlib import Path
from publication.scripts.run_model_evaluation import evaluation_status, redact_metadata


def test_missing_endpoint_is_recorded_without_secret(tmp_path, monkeypatch):
    monkeypatch.delenv('LLM_BASE_URL', raising=False)
    status = evaluation_status()
    assert status['status'] == 'not-configured'
    assert 'key' not in json.dumps(status).lower()


def test_metadata_is_redacted():
    data = redact_metadata({'LLM_API_KEY': 'secret', 'model': 'demo', 'status': 'completed'})
    assert 'LLM_API_KEY' not in data
    assert data['model'] == 'demo'
