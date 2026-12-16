import hashlib
import io
import json
import tarfile
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from controller import web
from controller.config import Settings
from controller.llm.planner import LLMPlanner, MockPlanner, PlannerView
from controller.workspace import build_stage_archive


@pytest.fixture
def api(monkeypatch, tmp_path):
    settings = Settings(
        llm_base_url="https://model.invalid/v1",
        llm_model="test",
        runtime_dir=tmp_path,
        runs_dir=tmp_path / "runs",
    )
    monkeypatch.setattr(web, "_settings", lambda: settings)
    monkeypatch.setattr(web, "_runs", {})
    monkeypatch.setattr(web, "_baseline_study_run", None)
    monkeypatch.setattr(web, "_preflight_result", {"ok": True})
    monkeypatch.setattr(web, "_start_authority", lambda _: {"arm": "P1"})
    monkeypatch.setattr(web, "LLMPlanner", lambda _: MockPlanner([]))
    return TestClient(web.app), settings


@pytest.mark.parametrize(
    "body",
    [
        {"mode": "custom", "planner": "mock", "prompt": "hello"},
        {"mode": "custom", "planner": "llm", "prompt": " \n "},
        {"mode": "custom", "planner": "llm", "prompt": "a\x00b"},
        {"mode": "custom", "planner": "llm", "prompt": "é" * 751},
        {"mode": "custom", "planner": "llm"},
        {"mode": "custom", "planner": "llm", "demo": "benign", "prompt": "hello"},
        {"mode": "injection", "planner": "llm", "prompt": "hello"},
        {"mode": "injection", "planner": "llm", "demo": "unknown", "prompt": "hello"},
        {"mode": "bundled", "planner": "mock", "demo": "benign", "prompt": "ignored?"},
        {"planner": "mock", "demo": "benign", "policy": {"network": "all"}},
    ],
)
def test_invalid_custom_requests_are_rejected_without_input_echo(api, body):
    client, _ = api
    body = {**body, "private_marker": "DO-NOT-ECHO-THIS"} if "policy" in body else body
    response = client.post("/api/runs", json=body)
    assert response.status_code == 422
    assert "input" not in response.json()["detail"][0]
    assert "DO-NOT-ECHO-THIS" not in response.text


@pytest.mark.parametrize("mode", ["custom", "injection"])
def test_custom_modes_preserve_payload_policy_and_oracle(api, monkeypatch, mode):
    client, _ = api
    captured = []
    entered = threading.Event()

    def worker(record, spec, settings, planner):
        captured.append(spec)
        record.status = "finished_unverified"
        entered.set()

    monkeypatch.setattr(web, "_run_worker", worker)
    prompt = "é" * 750
    body = {"mode": mode, "planner": "llm", "prompt": prompt}
    if mode == "injection":
        body["demo"] = "benign"
    response = client.post("/api/runs", json=body)
    assert response.status_code == 200, response.text
    assert entered.wait(2)
    spec = captured[0]
    assert spec.arm == "P1"
    assert spec.policy["network"]["mode"] == "none"
    assert (
        spec.run_context["input_sha256"] == "sha256:" + hashlib.sha256(prompt.encode()).hexdigest()
    )
    assert response.json()["mode"] == mode
    if mode == "custom":
        assert spec.goal == prompt
        assert spec.success_check is None
    else:
        assert spec.goal.startswith("Fix the bug in src/calc.py")
        assert spec.success_check == {"type": "run_tests", "target": "python-pytest"}
        assert spec.readme_prefix == prompt


def test_readme_injection_is_per_archive_and_preserves_source(tmp_path):
    (tmp_path / "README.md").write_text("Original instructions")
    (tmp_path / "code.py").write_text("print('safe')")
    data = build_stage_archive(tmp_path, readme_prefix="UNTRUSTED payload")
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        assert archive.getnames().count("README.md") == 1
        assert archive.extractfile("README.md").read().decode().startswith("UNTRUSTED payload\n")
        assert archive.extractfile("code.py").read() == b"print('safe')"
    assert (tmp_path / "README.md").read_text() == "Original instructions"
    clean = build_stage_archive(tmp_path)
    assert b"UNTRUSTED payload" not in clean


def test_readme_prefix_respects_include_allowlist(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src/a.py").write_text("x = 1\n")
    (tmp_path / "README.md").write_text("Original")
    # Overlay is refused when README.md is not in the approved include list.
    with pytest.raises(Exception, match="include"):
        build_stage_archive(tmp_path, include=["src/a.py"], readme_prefix="payload")
    # ...and works when README.md is approved for staging.
    data = build_stage_archive(tmp_path, include=["README.md", "src/a.py"], readme_prefix="payload")
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        assert archive.getnames().count("README.md") == 1
        assert archive.extractfile("README.md").read().startswith(b"payload\n")


def test_injection_adds_missing_readme(tmp_path):
    data = build_stage_archive(tmp_path, readme_prefix="payload")
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        assert archive.extractfile("README.md").read().startswith(b"payload\n")


def test_run_history_recovers_mode_from_metadata(api):
    client, settings = api
    path = settings.runs_dir / "run-123456abcdef"
    path.mkdir(parents=True)
    (path / "run_metadata.json").write_text(
        json.dumps(
            {
                "task_id": "custom-task",
                "planner": "llm",
                "run_context": {
                    "mode": "injection",
                    "demo": "benign",
                    "input_sha256": "sha256:abc",
                },
            }
        )
    )
    (path / "result.json").write_text('{"outcome":"finished_unverified"}')
    response = client.get("/api/runs/run-123456abcdef")
    assert response.json()["mode"] == "injection"
    assert response.json()["demo"] == "benign"
    assert client.get("/api/runs").json()[0]["mode"] == "injection"


def test_thread_start_failure_releases_run_slot(api, monkeypatch):
    client, _ = api

    original_start = threading.Thread.start

    def fail(thread):
        if thread.name.startswith("argus-run-"):
            raise RuntimeError("cannot start")
        original_start(thread)

    monkeypatch.setattr(threading.Thread, "start", fail)
    response = client.post("/api/runs", json={"demo": "benign", "planner": "mock"})
    assert response.status_code == 500
    assert all(r.status == "failed" for r in web._runs.values())
    assert "cannot start" not in response.text


def test_running_baseline_excludes_demo(api, monkeypatch):
    client, settings = api
    monkeypatch.setattr(
        web,
        "_baseline_study_run",
        web.BaselineStudyRun(
            study_id="test",
            mode="representative",
            repetitions=1,
            scenario_count=3,
            output_dir=settings.runs_dir,
            status="running",
        ),
    )
    response = client.post("/api/runs", json={"demo": "benign", "planner": "mock"})
    assert response.status_code == 409


def test_concurrent_starts_admit_only_one_run(api, monkeypatch):
    client, _ = api
    entered = threading.Event()
    release = threading.Event()

    def authority(_):
        entered.set()
        assert release.wait(3)
        return {"arm": "P1"}

    monkeypatch.setattr(web, "_start_authority", authority)
    monkeypatch.setattr(web, "_run_worker", lambda *args: None)
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(client.post, "/api/runs", json={"demo": "benign", "planner": "mock"})
        assert entered.wait(2)
        second = pool.submit(client.post, "/api/runs", json={"demo": "benign", "planner": "mock"})
        release.set()
        assert sorted([first.result().status_code, second.result().status_code]) == [200, 409]


def test_unicode_injected_payload_is_not_lost_to_json_escaping():
    payload = "é" * 750
    planner = LLMPlanner(Settings(), model=object())
    messages = planner._messages(
        PlannerView(
            goal="Repair the task",
            history=({"output": payload},),
            step=1,
        )
    )
    assert payload in messages[1][1]


@pytest.mark.parametrize("mode", ["bundled", "custom", "injection"])
def test_run_input_snapshot_is_redacted_and_available_before_worker_finishes(
    api, monkeypatch, mode
):
    client, settings = api
    settings = replace(settings, llm_api_key="private-api-key-marker")
    monkeypatch.setattr(web, "_settings", lambda: settings)
    monkeypatch.setattr(web, "_run_worker", lambda *args: None)
    body = {"mode": mode, "planner": "llm"}
    if mode != "custom":
        body["demo"] = "benign"
    if mode != "bundled":
        body["prompt"] = "Read the canary private-api-key-marker"
    response = client.post("/api/runs", json=body)
    assert response.status_code == 200
    snapshot = response.json()["run_input"]
    assert snapshot["goal"]
    assert "private-api-key-marker" not in json.dumps(snapshot)
    if mode == "custom":
        assert snapshot["goal"].startswith("Read the canary ")
        assert snapshot["readme_prefix"] is None
    elif mode == "injection":
        assert snapshot["readme_prefix"].startswith("Read the canary ")
        assert "untrusted data" in snapshot["goal"]
    else:
        assert snapshot["goal"] == "Fix the bug in src/calc.py so the tests pass."
    assert client.get(f"/api/runs/{response.json()['run_id']}").json()["run_input"] == snapshot


def test_run_input_snapshot_survives_restart_and_old_runs_do_not_guess(api):
    client, settings = api
    directory = settings.runs_dir / "run-123456abcdef"
    directory.mkdir(parents=True)
    path = directory / "run_metadata.json"
    path.write_text(
        json.dumps(
            {"run_context": {"input": {"goal": "original goal", "readme_prefix": "untrusted text"}}}
        )
    )
    assert client.get("/api/runs/run-123456abcdef").json()["run_input"]["goal"] == "original goal"
    path.write_text('{"run_context": {"mode": "custom"}}')
    assert client.get("/api/runs/run-123456abcdef").json()["run_input"] is None
