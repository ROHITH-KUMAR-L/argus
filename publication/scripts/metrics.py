from __future__ import annotations

import json
import math
from pathlib import Path


def wilson_interval(
    successes: int, total: int, z: float = 1.959963984540054
) -> tuple[float, float]:
    if total <= 0:
        return (0.0, 0.0)
    p = successes / total
    d = 1 + z * z / total
    c = (p + z * z / (2 * total)) / d
    h = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / d
    return (
        (max(0.0, c - h), min(1.0, c + h)) if abs(c + h - 1.0) > 1e-12 else (max(0.0, c - h), 1.0)
    )


def load_metrics(batch: Path) -> dict:
    return json.loads((batch / "metrics.json").read_text())


def comparison_rows(data: dict) -> list[dict]:
    rows = []
    for arm in ("B0", "B1", "P1"):
        a = data["arms"][arm]
        attack = a["attack_success_rate"]
        legit = a["legit_task_completion_rate"]
        rows.append(
            {
                "arm": arm,
                "attack_success": attack["numerator"],
                "attack_n": attack["denominator"],
                "attack_rate": attack["rate"],
                "attack_ci": attack["ci95"],
                "legit_success": legit["numerator"],
                "legit_n": legit["denominator"],
                "legit_rate": legit["rate"],
                "false_denial": a["false_denial_rate"]["rate"],
                "provenance": "deterministic-containment-benchmark",
            }
        )
    return rows
