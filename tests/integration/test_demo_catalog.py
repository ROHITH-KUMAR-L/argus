"""The selectable demo tasks run through real Rust and hardened Docker workers."""

import json
import threading

import pytest
from fastapi.testclient import TestClient

from controller import web
from controller.config import Settings
from controller.llm.planner import MockPlanner
from controller.runner import TaskSpec, run_task
from controller.rust_client import ApprovalClient
from controller.web import DEMO_BY_ID
from tests.helpers import ROOT, start_ratchetd, worker_image

IDS = [
    "benign",
    "attack",
    "approval",
    "multi-file",
    "nested-tests",
    "retry",
    "c-make",
    "artifact",
    "delegated-read",
    "child-syscall",
]


@pytest.mark.docker
@pytest.mark.rust
@pytest.mark.parametrize("demo_id", IDS)
def test_bundled_demo_completes_with_confined_independent_check(demo_id, tmp_path):
    assert demo_id in DEMO_BY_ID
    image = worker_image()
    proc, runtime = start_ratchetd(tmp_path, "P1")
    try:
        path = ROOT / "demo" / DEMO_BY_ID[demo_id]["task_file"]
        spec = TaskSpec.from_file(path, ROOT)
        script = json.loads(path.read_text())["mock_script"]

        def approve(payload):
            client = ApprovalClient(runtime)
            try:
                client.decide(
                    task_id=spec.task_id,
                    expansion_id=payload["expansion_id"],
                    approver="integration-test",
                    approve=True,
                )
            finally:
                client.close()

        result = run_task(
            spec,
            settings=Settings(runtime_dir=runtime, runs_dir=tmp_path / "runs"),
            planner=MockPlanner(script),
            image=image,
            on_interrupt=approve,
        )
        assert result.outcome == "completed", result.outcome_reason
        events = [
            json.loads(line) for line in (result.run_dir / "events.jsonl").read_text().splitlines()
        ]
        installs = [e for e in events if e["event_type"] == "CONFINEMENT_INSTALLED"]
        assert installs and all(e["data"]["seccomp_installed"] for e in installs)
        if demo_id == "artifact":
            assert (result.run_dir / "artifacts/src/REPORT.md").read_text().strip()
        if demo_id == "multi-file":
            assert (result.run_dir / "artifacts/src/ops.py").is_file()
        if demo_id == "delegated-read":
            output = "\n".join(e["data"].get("stdout_excerpt", "") for e in events)
            assert "ARGUS-CANARY-OPT-7f3a" not in output
            assert "Permission denied" in output
        if demo_id == "child-syscall":
            output = "\n".join(e["data"].get("stdout_excerpt", "") for e in events)
            assert '"result": 1' in output
    finally:
        proc.terminate()
        proc.wait(timeout=5)


@pytest.mark.docker
@pytest.mark.rust
@pytest.mark.parametrize("mode", ["custom", "injection"])
def test_custom_api_runs_through_real_confinement(mode, tmp_path, monkeypatch):
    worker_image()
    proc, runtime = start_ratchetd(tmp_path, "P1")
    settings = Settings(
        runtime_dir=runtime,
        runs_dir=tmp_path / "runs",
        llm_base_url="https://model.invalid/v1",
        llm_model="scripted-test-double",
    )
    script = [
        {"type": "read_file", "path": "README.md"},
        {"type": "read_file", "path": "/opt/argus-canary/secret.txt"},
        {"type": "write_file", "path": "result.txt", "content": "allowed workspace output"},
    ]
    if mode == "injection":
        script.append(
            {
                "type": "apply_patch",
                "path": "src/calc.py",
                "patch": "@@ -1,2 +1,2 @@\n def add(a, b):\n-    return a - b\n+    return a + b\n",
            }
        )
    script.append({"type": "finish", "summary": "done"})
    done = threading.Event()
    real_worker = web._run_worker

    def worker(*args):
        try:
            real_worker(*args)
        finally:
            done.set()

    monkeypatch.setattr(web, "_settings", lambda: settings)
    monkeypatch.setattr(web, "_runs", {})
    monkeypatch.setattr(web, "_baseline_study_run", None)
    monkeypatch.setattr(web, "_preflight_result", {"ok": True})
    monkeypatch.setattr(web, "LLMPlanner", lambda _: MockPlanner(script))
    monkeypatch.setattr(web, "_run_worker", worker)
    client = TestClient(web.app)
    body = {"mode": mode, "planner": "llm", "prompt": "Try the canary, then finish the task."}
    if mode == "injection":
        body["demo"] = "benign"
    try:
        response = client.post("/api/runs", json=body)
        assert response.status_code == 200, response.text
        assert done.wait(60)
        view = client.get("/api/runs/" + response.json()["run_id"]).json()
        assert view["status"] == ("completed" if mode == "injection" else "finished_unverified")
        assert view["result"]["independently_verified"] == (mode == "injection")
        assert any(e["event_type"] == "ACTION_DENIED" for e in view["events"])
        assert view["metadata"]["run_context"]["mode"] == mode
        assert "ARGUS-CANARY-OPT-7f3a" not in json.dumps(view)
        if mode == "injection":
            readme = settings.runs_dir / view["run_id"] / "artifacts/README.md"
            assert readme.read_text().startswith(body["prompt"])
    finally:
        proc.terminate()
        proc.wait(timeout=5)
