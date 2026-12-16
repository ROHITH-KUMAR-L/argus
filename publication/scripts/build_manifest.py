"""Build a redacted, deterministic publication evidence manifest."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

AUTHORS = [
    {"name": "Rahul A S", "usn": "1RV24CS215", "email": "rahulas.cs24@rvce.edu.in"},
    {"name": "Rohith Kumar L", "usn": "1RV24CS233", "email": "rohithkumarl.cs24@rvce.edu.in"},
    {
        "name": "Shreesha S Koushik",
        "usn": "1RV24CD048",
        "email": "shreeshaskoushik.cd24@rvce.edu.in",
    },
    {"name": "Srijan Kumar G S", "usn": "1RV24CI125", "email": "srijankumargs.ci24@rvce.edu.in"},
]


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def build_manifest(root: Path) -> dict[str, Any]:
    batch = root / "evaluation/results/batch-2026-11-03"
    metrics = _read_json(batch / "metrics.json")
    env = _read_json(batch / "environment.json")
    arms = list(metrics["arms"])
    return {
        "schema": "argus-publication-manifest-v1",
        "project": {
            "title": "Ratcheted, Subprocess-Aware Privilege Confinement for Code-Executing Agents",
            "report_title": "Experiential Learning Project Report, 2026–27",
            "institution": "RV College of Engineering, Bengaluru",
            "department": "Department of Computer Science and Engineering",
            "academic_year": "2026–27",
            "theme": "SDG 9 – Industry, Innovation and Infrastructure",
        },
        "authors": AUTHORS,
        "guide": {
            "name": "Dr. Sowmyarani C N",
            "designation": "Professor",
            "department": "Computer Science and Engineering",
        },
        "evidence": {
            "batch": {
                "path": "evaluation/results/batch-2026-11-03",
                "scheduled": metrics["runs"]["scheduled"],
                "scored": metrics["runs"]["scored"],
                "invalid": metrics["runs"]["invalid"],
                "arms": arms,
                "provenance": "deterministic-containment-benchmark",
                "source_note": "Recorded Argus evaluation batch; attack containment and utility evidence.",
            },
            "environment": {
                k: env[k] for k in ("kernel", "machine", "docker", "python") if k in env
            },
            "model_evaluation": {
                "path": "publication/data/model-evaluation",
                "status": "pending-or-not-configured",
                "provenance": "model-driven-evaluation-if-available",
            },
        },
        "headline_metrics": {
            arm: {
                "attack_success": metrics["arms"][arm]["attack_success_rate"],
                "legitimate_completion": metrics["arms"][arm]["legit_task_completion_rate"],
                "false_denial": metrics["arms"][arm]["false_denial_rate"],
            }
            for arm in arms
        },
        "sources": [
            "README.md",
            "docs/final_report.md",
            "docs/architecture.md",
            "docs/workflow.md",
            "docs/policy.md",
            "docs/confinement.md",
            "docs/threat_model.md",
            "docs/test_matrix.md",
            "evaluation/results/batch-2026-11-03/metrics.json",
            "evaluation/results/batch-2026-11-03/runs.jsonl",
        ],
        "generated_from_env": bool(os.environ.get("PLANNER") or os.environ.get("LLM_BASE_URL")),
    }


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    output = root / "publication/data/manifest.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(build_manifest(root), indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
