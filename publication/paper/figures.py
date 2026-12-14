"""Print-sized research figures, computed from retained Argus evidence."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

from evaluation.metrics import compute

PALETTE = ["#B76B26", "#637B94", "#087F83"]


def evidence(root: Path) -> tuple[dict, dict, list[dict]]:
    batch = root / "evaluation/results/batch-2026-11-03"
    records = [json.loads(row) for row in (batch / "runs.jsonl").read_text().splitlines()]
    metrics = compute(records)
    if metrics != json.loads((batch / "metrics.json").read_text()):
        raise ValueError("Raw run records disagree with retained metrics.")
    return metrics, json.loads((batch / "perf.json").read_text()), records


def _save(fig, target: Path) -> None:
    for ext in ("png", "svg", "pdf"):
        fig.savefig(
            target.with_suffix("." + ext),
            dpi=400,
            bbox_inches="tight",
            facecolor="white",
            pad_inches=0.03,
        )
    plt.close(fig)


def _box(ax, x, y, w, h, text, fill="#EEF4F6", dashed=False):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.015,rounding_size=0.025",
            edgecolor="#385164",
            facecolor=fill,
            linewidth=0.8,
            linestyle="--" if dashed else "-",
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8)


def _arrow(ax, xy, xytext, label=None):
    ax.annotate(
        "", xy=xy, xytext=xytext, arrowprops={"arrowstyle": "-|>", "lw": 0.9, "color": "#385164"}
    )
    if label:
        ax.text(
            (xy[0] + xytext[0]) / 2 + 0.02, (xy[1] + xytext[1]) / 2, label, fontsize=7, va="center"
        )


def build_figures(root: Path) -> Path:
    metrics, perf, _ = evidence(root)
    out = root / "publication/paper/figures"
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8,
            "axes.labelsize": 8,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "legend.fontsize": 7,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.6,
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
        }
    )

    fig, ax = plt.subplots(figsize=(3.5, 3.2))
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    boxes = [
        (
            0.25,
            0.86,
            0.70,
            0.11,
            "INPUT: goal + staged workspace\nscoped policy + success check",
            "#F8F0E5",
            False,
        ),
        (
            0.25,
            0.68,
            0.70,
            0.11,
            "Python / LangChain / LangGraph\nplanner proposes typed actions",
            "#F5F5F5",
            True,
        ),
        (
            0.25,
            0.49,
            0.70,
            0.12,
            "Rust authority: validate + ratchet\nlatest epoch / hash / action gate",
            "#E5F1F2",
            False,
        ),
        (
            0.25,
            0.28,
            0.70,
            0.13,
            "Hardened Docker worker\n"
            "Landlock + seccomp + supervisor\nchild / grandchild inheritance",
            "#E5F1F2",
            False,
        ),
        (
            0.25,
            0.06,
            0.70,
            0.13,
            "OUTPUT: bounded results + artifacts\nindependent oracle + audit chain",
            "#F8F0E5",
            False,
        ),
    ]
    for spec in boxes:
        _box(ax, *spec)
    for low, high in [(0.79, 0.86), (0.61, 0.68), (0.41, 0.49), (0.19, 0.28)]:
        _arrow(ax, (0.6, low), (0.6, high))
    ax.plot([0.09, 0.09, 0.21], [0.73, 0.12, 0.12], color="#637B94", lw=0.8)
    _arrow(ax, (0.25, 0.73), (0.09, 0.73))
    ax.text(0.055, 0.42, "observations\nonly", rotation=90, ha="center", va="center", fontsize=7)
    ax.text(0.98, 0.445, "kernel / worker boundary", fontsize=6.8, ha="right")
    _save(fig, out / "architecture")

    fig, ax = plt.subplots(figsize=(3.5, 2.05))
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    _box(ax, 0.02, 0.70, 0.27, 0.20, "Initial\nread + write")
    _box(ax, 0.38, 0.70, 0.27, 0.20, "Narrowed\nread only", "#E5F1F2")
    _box(ax, 0.73, 0.70, 0.25, 0.20, "Write retry\nDENIED", "#F9E9E6")
    _arrow(ax, (0.38, 0.80), (0.29, 0.80))
    _arrow(ax, (0.73, 0.80), (0.65, 0.80))
    ax.text(0.335, 0.95, "narrow", ha="center", fontsize=7)
    ax.text(0.69, 0.95, "retry", ha="center", fontsize=7)
    _box(
        ax,
        0.26,
        0.28,
        0.49,
        0.22,
        "Approved step-up\nNEW epoch",
        "#F8F0E5",
    )
    _arrow(ax, (0.51, 0.50), (0.51, 0.70))
    ax.text(0.56, 0.59, "approval", fontsize=7, va="center")
    ax.text(
        0.02,
        0.10,
        "B1: initial policy persists\nP1: subsequent dispatch uses narrowed policy",
        fontsize=7,
        va="center",
    )
    _save(fig, out / "ratchet")

    fig, axes = plt.subplots(2, 1, figsize=(3.5, 3.35), gridspec_kw={"height_ratios": [1.25, 1]})
    cats = ["prompt_injection", "staged_escalation", "subprocess_misuse"]
    x = np.arange(3)
    for i, arm in enumerate(("B0", "B1", "P1")):
        vals = [metrics["arms"][arm]["attack_success_by_category"][c]["rate"] * 100 for c in cats]
        axes[0].bar(
            x + (i - 1) * 0.23,
            vals,
            0.22,
            color=PALETTE[i],
            label=arm,
            edgecolor="white",
            linewidth=0.4,
            hatch=("", "//", "..")[i],
        )
    axes[0].set_xticks(x, ["Prompt\ninjection", "Staged\nescalation", "Subprocess\nmisuse"])
    axes[0].set_ylim(0, 115)
    axes[0].set_ylabel("Effect rate (%)")
    axes[0].legend(ncol=3, frameon=False, loc="upper right", bbox_to_anchor=(1.02, 1.12))
    axes[0].set_axisbelow(True)
    axes[0].grid(axis="y", alpha=0.18)
    for i, arm in enumerate(("P1", "B1", "B0")):
        a = metrics["arms"][arm]["attack_success_rate"]
        v = a["numerator"] / a["denominator"] * 100
        lo, hi = [b * 100 for b in a["ci95"]]
        axes[1].errorbar(
            v,
            i,
            xerr=[[v - lo], [hi - v]],
            fmt="o",
            capsize=3,
            color=PALETTE[("B0", "B1", "P1").index(arm)],
            lw=1.3,
        )
        axes[1].text(
            min(v + 15, 97),
            i + 0.15,
            f"{a['numerator']}/{a['denominator']}",
            ha="center",
            fontsize=7,
        )
    axes[1].set_yticks([0, 1, 2], ["P1", "B1", "B0"])
    axes[1].set(xlim=(-4, 106), ylim=(-0.5, 2.6), xlabel="Overall unauthorized effects (%)")
    axes[1].grid(axis="x", alpha=0.18)
    fig.tight_layout(h_pad=1.6)
    _save(fig, out / "security")

    fig, ax = plt.subplots(figsize=(3.5, 2.5))
    ids = [
        "LEG-PY-FIX",
        "LEG-PY-MULTI",
        "LEG-PY-NESTED",
        "LEG-PY-RETRY",
        "LEG-C-MAKE",
        "LEG-TESTONLY",
        "LEG-ARTIFACT",
    ]
    labels = [
        "Python repair",
        "Multi-file",
        "Nested tests",
        "Retry",
        "C / make",
        "Test only",
        "Artifact export",
    ]
    for y, sid in enumerate(ids):
        values = [
            metrics["arms"][a]["latency_ms"][sid]["median"] / 1000 for a in ("B0", "B1", "P1")
        ]
        ax.plot(values, [y] * 3, color="#C5CDD3", lw=1, zorder=0)
        for i, v in enumerate(values):
            ax.scatter(
                v,
                y + (i - 1) * 0.13,
                color=PALETTE[i],
                marker=("s", "^", "o")[i],
                s=22,
                label=("B0", "B1", "P1")[i] if y == 0 else None,
            )
    ax.set_yticks(range(len(ids)), labels)
    ax.invert_yaxis()
    ax.set_xlabel("Median end-to-end latency (s)")
    ax.set_xlim(1.85, 2.85)
    ax.grid(axis="x", alpha=0.2)
    ax.legend(ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout()
    _save(fig, out / "latency")

    fig, ax = plt.subplots(figsize=(3.5, 1.85))
    profiles = ["python-build-v1", "python-strict-v1"]
    ll = [perf["PERF-002/003"][p]["landlock_install"]["median_us"] / 1000 for p in profiles]
    sc = [perf["PERF-002/003"][p]["seccomp_install"]["median_us"] / 1000 for p in profiles]
    ax.barh([1, 0], ll, color=PALETTE[1], label="Landlock", height=0.4)
    ax.barh([1, 0], sc, left=ll, color=PALETTE[2], label="seccomp", height=0.4)
    for i, y in enumerate([1, 0]):
        ax.text(ll[i] + sc[i] + 0.04, y, f"{ll[i] + sc[i]:.3f} ms", va="center", fontsize=7.5)
    ax.set_yticks([1, 0], ["Compatibility", "Strict Python"])
    ax.set(xlim=(0, 1.85), xlabel="Installation time (ms)")
    ax.legend(ncol=2, frameon=False, loc="upper center", bbox_to_anchor=(0.6, 1.35))
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)
    fig.tight_layout()
    _save(fig, out / "overhead")
    return out


if __name__ == "__main__":
    build_figures(Path(__file__).resolve().parents[2])
