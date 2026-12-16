from fastapi import FastAPI
from fastapi.testclient import TestClient

from controller import web


def test_frontend_routes_load_without_masking_missing_assets_or_api(tmp_path):
    (tmp_path / "index.html").write_text("<!doctype html><title>Argus</title>")
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets/app.js").write_text("console.log('argus')")
    app = FastAPI()
    web.mount_frontend(app, tmp_path)
    with TestClient(app) as client:
        for route in ["/", "/execution", "/baseline"]:
            response = client.get(route)
            assert response.status_code == 200
            assert "<title>Argus</title>" in response.text
        assert client.get("/assets/app.js").status_code == 200
        for missing in ["/api/missing", "/assets/missing.js", "/unknown"]:
            response = client.get(missing)
            assert response.status_code == 404
            assert "<title>Argus</title>" not in response.text
