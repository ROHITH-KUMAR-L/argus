import json
from pathlib import Path

from publication.scripts.build_manifest import build_manifest


def test_manifest_has_author_order_and_provenance(tmp_path):
    manifest = build_manifest(Path("."))
    assert [a["name"] for a in manifest["authors"]] == [
        "Rahul A S",
        "Rohith Kumar L",
        "Shreesha S Koushik",
        "Srijan Kumar G S",
    ]
    assert manifest["evidence"]["batch"]["scored"] == 153
    assert manifest["evidence"]["batch"]["arms"] == ["B0", "B1", "P1"]
    assert manifest["evidence"]["batch"]["provenance"] == "deterministic-containment-benchmark"


def test_manifest_contains_no_secret_like_values():
    text = json.dumps(build_manifest(Path("."))).lower()
    assert "api_key" not in text
    assert "bearer " not in text
    assert "sk-" not in text
