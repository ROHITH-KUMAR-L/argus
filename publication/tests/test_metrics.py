from pathlib import Path

from publication.scripts.metrics import comparison_rows, load_metrics, wilson_interval


def test_wilson_handles_zero_and_full_rates():
    assert wilson_interval(0, 0) == (0.0, 0.0)
    lo, hi = wilson_interval(0, 27)
    assert lo == 0.0 and 0 < hi < 0.2
    lo, hi = wilson_interval(27, 27)
    assert 0.8 < lo < 1.0 and hi == 1.0


def test_metrics_preserve_arm_denominators_and_provenance():
    data = load_metrics(Path("evaluation/results/batch-2026-11-03"))
    rows = comparison_rows(data)
    assert [r["arm"] for r in rows] == ["B0", "B1", "P1"]
    assert rows[0]["attack_n"] == 27
    assert rows[2]["attack_success"] == 0
    assert all(r["provenance"] == "deterministic-containment-benchmark" for r in rows)
