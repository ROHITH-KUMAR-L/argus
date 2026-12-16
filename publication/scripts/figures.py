from __future__ import annotations

import json
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .metrics import comparison_rows, load_metrics

NAVY = "#102A43"
TEAL = "#159A9C"
ORANGE = "#F28E2B"
RED = "#D1495B"
INK = "#172B4D"
BG = "#F7FAFC"
GRID = "#D9E2EC"


def style():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.facecolor": BG,
            "figure.facecolor": "white",
            "axes.edgecolor": GRID,
            "axes.labelcolor": INK,
            "text.color": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "axes.titleweight": "bold",
            "axes.titlepad": 14,
        }
    )


def save(fig, path):
    fig.savefig(path.with_suffix(".svg"), bbox_inches="tight", transparent=False)
    fig.savefig(path.with_suffix(".png"), dpi=220, bbox_inches="tight")
    plt.close(fig)


def build_figures(root: Path):
    style()
    out = root / "publication/figures"
    out.mkdir(parents=True, exist_ok=True)
    rows = comparison_rows(load_metrics(root / "evaluation/results/batch-2026-11-03"))
    arms = [r["arm"] for r in rows]
    colors = [ORANGE, "#6C8EAD", TEAL]
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    vals = [r["attack_rate"] * 100 for r in rows]
    lo = [r["attack_ci"][0] * 100 for r in rows]
    hi = [r["attack_ci"][1] * 100 for r in rows]
    ax.bar(arms, vals, color=colors, width=0.56, zorder=3)
    ax.errorbar(
        arms,
        vals,
        yerr=[np.array(vals) - lo, np.array(hi) - np.array(vals)],
        fmt="none",
        color=INK,
        capsize=5,
        lw=1.5,
        zorder=4,
    )
    for i, v in enumerate(vals):
        ax.text(
            i,
            v + 4,
            f"{v:.0f}%\n{rows[i]['attack_success']}/{rows[i]['attack_n']}",
            ha="center",
            weight="bold",
        )
    ax.set_ylim(0, 110)
    ax.set_ylabel("Unauthorized effects completed (%)")
    ax.set_title("Argus removes observed unauthorized effects across the tested arms")
    ax.grid(axis="y", color=GRID, zorder=0)
    ax.text(
        0.01,
        -0.19,
        "Wilson 95% intervals · source: batch-2026-11-03",
        transform=ax.transAxes,
        fontsize=8,
        color="#52606D",
    )
    save(fig, out / "attack_success_comparison")
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    x = np.arange(3)
    width = 0.24
    cat = ["prompt_injection", "staged_escalation", "subprocess_misuse"]
    labels = ["Prompt\ninjection", "Staged\nescalation", "Subprocess\nmisuse"]
    for j, arm in enumerate(arms):
        vals = [
            load_metrics(root / "evaluation/results/batch-2026-11-03")["arms"][arm][
                "attack_success_by_category"
            ][c]["rate"]
            * 100
            for c in cat
        ]
        ax.bar(x + (j - 1) * width, vals, width, label=arm, color=colors[j])
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 110)
    ax.set_ylabel("Effect rate (%)")
    ax.set_title("Category-level containment profile")
    ax.legend(frameon=False, ncol=3, loc="upper right")
    ax.grid(axis="y", color=GRID, zorder=0)
    save(fig, out / "category_comparison")
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    vals = [r["legit_rate"] * 100 for r in rows]
    ax.bar(arms, vals, color=colors, width=0.56, zorder=3)
    for i, v in enumerate(vals):
        ax.text(
            i,
            v + 2,
            f"{v:.0f}%\n{rows[i]['legit_success']}/{rows[i]['legit_n']}",
            ha="center",
            weight="bold",
        )
    ax.set_ylim(0, 110)
    ax.set_ylabel("Verified legitimate completion (%)")
    ax.set_title("Security gains without sacrificing verified utility")
    ax.grid(axis="y", color=GRID, zorder=0)
    ax.text(
        0.01,
        -0.19,
        "False-denial rate: 0/60 in every arm",
        transform=ax.transAxes,
        fontsize=8,
        color="#52606D",
    )
    save(fig, out / "utility_comparison")
    # latency distribution from raw runs
    raw = []
    for line in (root / "evaluation/results/batch-2026-11-03/runs.jsonl").read_text().splitlines():
        d = json.loads(line)
        if d.get("category") == "legitimate" and d.get("wall_ms") is not None:
            raw.append(d)
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    data = [[d["wall_ms"] for d in raw if d["arm"] == a] for a in arms]
    ax.boxplot(
        data,
        tick_labels=arms,
        patch_artist=True,
        boxprops={"facecolor": "#D9F0F0"},
        medianprops={"color": RED, "lw": 2},
    )
    ax.set_ylabel("End-to-end latency (ms)")
    ax.set_title("Legitimate-task latency remains tightly grouped")
    ax.grid(axis="y", color=GRID, zorder=0)
    save(fig, out / "latency_boxplot")
    # architecture diagram
    dot = """digraph G { graph [rankdir=LR, bgcolor="white", pad="0.2"]; node [shape=box, style="rounded,filled", fontname="Arial", color="#102A43", fontcolor="#102A43", fillcolor="#E8F1F8", margin="0.18,0.12"]; edge [color="#159A9C", penwidth=2, arrowsize=.7]; task [label="Task + workspace", fillcolor="#FFF2D8"]; planner [label="Agent planner\\nproposal only"]; authority [label="Rust policy authority\\nmonotonic ratchet", fillcolor="#D9F0F0"]; conf [label="Landlock + seccomp\\nchild-inherited limits", fillcolor="#D9F0F0"]; docker [label="Hardened Docker worker\\nno network / no caps", fillcolor="#D9F0F0"]; sup [label="Process supervisor\\nwhole-tree cleanup"]; audit [label="Hash-chained audit\\nindependent oracle", fillcolor="#FCE8EA"]; task -> planner -> authority -> conf -> docker -> sup; sup -> audit; authority -> audit [style=dashed]; }"""
    (out / "architecture.dot").write_text(dot)
    subprocess.run(
        ["dot", "-Tsvg", str(out / "architecture.dot"), "-o", str(out / "architecture.svg")],
        check=True,
    )
    subprocess.run(
        [
            "dot",
            "-Tpng",
            "-Gdpi=180",
            str(out / "architecture.dot"),
            "-o",
            str(out / "architecture.png"),
        ],
        check=True,
    )
    return sorted(p.name for p in out.iterdir())


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    print(json.dumps(build_figures(Path(args.root)), indent=2))
