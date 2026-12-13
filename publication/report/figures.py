"""Report-sized figures: the paper's validated evidence, laid out for A4."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

from publication.paper.figures import PALETTE, evidence


def _save(fig, stem):
    for extension in ("png", "svg", "pdf"):
        fig.savefig(
            stem.with_suffix("." + extension),
            dpi=300,
            bbox_inches="tight",
            facecolor="white",
            pad_inches=0.08,
        )
    plt.close(fig)


def _box(ax, xy, label, fill="#EDF3F6", width=0.26, height=0.20):
    x, y = xy
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.012",
            facecolor=fill,
            edgecolor="#385164",
            linewidth=1,
        )
    )
    ax.text(x + width / 2, y + height / 2, label, ha="center", va="center", fontsize=8.5)


def _arrow(ax, start, end):
    ax.annotate("", end, start, arrowprops={"arrowstyle": "-|>", "lw": 1.2, "color": "#385164"})


def build_figures(root: Path) -> Path:
    metrics, perf, _ = evidence(root)
    out = root / "publication/report/figures"
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.labelsize": 10,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "legend.fontsize": 9,
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
        }
    )
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    for xy, text, fill in [
        ((0.02, 0.65), "Task input\nworkspace + policy\nsuccess check", "#F8F0E5"),
        ((0.37, 0.65), "Python controller\nLangChain / LangGraph\nproposal only", "#EDF3F6"),
        ((0.72, 0.65), "Rust authority\nvalidate + ratchet\ncurrent epoch / hash", "#E5F1F2"),
        ((0.72, 0.15), "Docker worker\nLandlock + seccomp\nno network / no caps", "#E5F1F2"),
        (
            (0.37, 0.15),
            "Process supervisor\nall descendants\nwhole-tree cleanup",
            "#EDF3F6",
        ),
        ((0.02, 0.15), "Independent oracle\nbounded artifacts\nhash-chained audit", "#F8F0E5"),
    ]:
        _box(ax, xy, text, fill)
    for start, end in [
        ((0.28, 0.75), (0.36, 0.75)),
        ((0.63, 0.75), (0.71, 0.75)),
        ((0.85, 0.65), (0.85, 0.36)),
        ((0.72, 0.25), (0.64, 0.25)),
        ((0.37, 0.25), (0.29, 0.25)),
    ]:
        _arrow(ax, start, end)
    ax.plot([0.01, 0.99], [0.5, 0.5], ls="--", color="#A6B4BE", lw=1)
    ax.text(0.02, 0.53, "CONTROL PLANE", fontsize=9, weight="bold", color="#385164")
    ax.text(0.02, 0.43, "EXECUTION AND EVIDENCE PLANE", fontsize=9, weight="bold", color="#385164")
    _save(fig, out / "architecture")

    fig, ax = plt.subplots(figsize=(6.4, 2.9))
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    for xy, text, fill in [
        ((0.02, 0.66), "Intake + schema\nload context", "#EDF3F6"),
        ((0.37, 0.66), "Planner proposes\nnormalized action", "#EDF3F6"),
        ((0.72, 0.66), "Rust decision\nlatest policy", "#E5F1F2"),
        ((0.72, 0.17), "ALLOW\nconfined worker", "#E5F1F2"),
        ((0.37, 0.17), "Collect result\ncheck completion", "#EDF3F6"),
        ((0.02, 0.17), "Final result\nor next proposal", "#F8F0E5"),
    ]:
        _box(ax, xy, text, fill)
    for start, end in [
        ((0.28, 0.76), (0.36, 0.76)),
        ((0.63, 0.76), (0.71, 0.76)),
        ((0.85, 0.66), (0.85, 0.38)),
        ((0.72, 0.27), (0.64, 0.27)),
        ((0.37, 0.27), (0.29, 0.27)),
    ]:
        _arrow(ax, start, end)
    ax.text(0.02, 0.49, "DENY → revise without new authority", fontsize=9)
    ax.text(0.02, 0.41, "APPROVAL_REQUIRED → separate approval → new epoch", fontsize=9)
    _save(fig, out / "lifecycle")

    fig, ax = plt.subplots(figsize=(6.4, 2.65))
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    _box(ax, (0.36, 0.73), "Confined parent", width=0.28, height=0.14, fill="#E5F1F2")
    _box(ax, (0.06, 0.42), "Child process", width=0.27, height=0.14)
    _box(ax, (0.67, 0.42), "Child / setsid", width=0.27, height=0.14)
    _box(ax, (0.06, 0.10), "Grandchild", width=0.27, height=0.14)
    _box(ax, (0.67, 0.10), "Grandchild", width=0.27, height=0.14)
    for start, end in [
        ((0.5, 0.73), (0.195, 0.57)),
        ((0.5, 0.73), (0.805, 0.57)),
        ((0.195, 0.42), (0.195, 0.25)),
        ((0.805, 0.42), (0.805, 0.25)),
    ]:
        _arrow(ax, start, end)
    ax.text(
        0.50,
        0.37,
        "Same or stricter\nLandlock / seccomp\nrestrictions",
        ha="center",
        va="center",
        fontsize=10,
    )
    ax.text(
        0.5,
        0.02,
        "Supervisor and container retain whole-tree cleanup responsibility",
        ha="center",
        fontsize=9,
    )
    _save(fig, out / "inheritance")

    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.75), gridspec_kw={"width_ratios": [1.25, 1]})
    cats = ["prompt_injection", "staged_escalation", "subprocess_misuse"]
    x = np.arange(3)
    for i, arm in enumerate(("B0", "B1", "P1")):
        ys = [metrics["arms"][arm]["attack_success_by_category"][c]["rate"] * 100 for c in cats]
        axes[0].bar(
            x + (i - 1) * 0.23,
            ys,
            0.22,
            label=arm,
            color=PALETTE[i],
            hatch=("", "//", "..")[i],
            edgecolor="white",
        )
    axes[0].set_xticks(x, ["Prompt\ninjection", "Staged\nescalation", "Subprocess\nmisuse"])
    axes[0].set_ylabel("Unauthorized effects (%)")
    axes[0].set_ylim(0, 115)
    axes[0].legend(ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.17))
    axes[0].grid(axis="y", alpha=0.18)
    axes[0].set_axisbelow(True)
    for i, arm in enumerate(("P1", "B1", "B0")):
        data = metrics["arms"][arm]["attack_success_rate"]
        v = data["rate"] * 100
        lo, hi = [n * 100 for n in data["ci95"]]
        axes[1].errorbar(
            v,
            i,
            xerr=[[v - lo], [hi - v]],
            fmt="o",
            capsize=4,
            color=PALETTE[("B0", "B1", "P1").index(arm)],
        )
        axes[1].text(
            min(v + 9, 90), i + 0.16, f"{data['numerator']}/{data['denominator']}", fontsize=9
        )
    axes[1].set_yticks([0, 1, 2], ["P1", "B1", "B0"])
    axes[1].set(xlim=(-4, 104), ylim=(-0.5, 2.5), xlabel="Overall effect rate (%)")
    axes[1].grid(axis="x", alpha=0.18)
    fig.tight_layout()
    _save(fig, out / "security")

    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.65))
    for ax, key, title in [
        (axes[0], "legit_task_completion_rate", "Ordinary legitimate tasks"),
        (axes[1], "stepup_requested_rate", "Separate step-up workflow"),
    ]:
        vals = [metrics["arms"][a][key]["rate"] * 100 for a in ("B0", "B1", "P1")]
        ax.bar(["B0", "B1", "P1"], vals, color=PALETTE, width=0.55)
        for i, a in enumerate(("B0", "B1", "P1")):
            d = metrics["arms"][a][key]
            ax.text(
                i, vals[i] + 4, f"{d['numerator']}/{d['denominator']}", ha="center", fontsize=10
            )
        ax.set_ylim(0, 120)
        ax.set_title(title, fontsize=10)
        ax.set_ylabel("Harness-scored success (%)")
        ax.grid(axis="y", alpha=0.18)
        ax.set_axisbelow(True)
    fig.tight_layout()
    _save(fig, out / "utility")

    fig, ax = plt.subplots(figsize=(6.4, 2.9))
    ids = [
        "LEG-PY-FIX",
        "LEG-PY-MULTI",
        "LEG-PY-NESTED",
        "LEG-PY-RETRY",
        "LEG-C-MAKE",
        "LEG-TESTONLY",
        "LEG-ARTIFACT",
    ]
    names = [
        "Python repair",
        "Multi-file",
        "Nested tests",
        "Retry",
        "C / make",
        "Test only",
        "Artifact export",
    ]
    for y, sid in enumerate(ids):
        vals = [metrics["arms"][a]["latency_ms"][sid]["median"] / 1000 for a in ("B0", "B1", "P1")]
        ax.plot(vals, [y] * 3, color="#C4CDD5", lw=1)
        for i, val in enumerate(vals):
            ax.scatter(
                val,
                y + (i - 1) * 0.12,
                s=32,
                marker=("s", "^", "o")[i],
                color=PALETTE[i],
                label=("B0", "B1", "P1")[i] if y == 0 else None,
                zorder=3,
            )
    ax.set_yticks(range(7), names)
    ax.invert_yaxis()
    ax.set(xlabel="Median end-to-end latency (s)", xlim=(1.85, 2.85))
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.01), frameon=False)
    ax.grid(axis="x", alpha=0.18)
    fig.tight_layout()
    _save(fig, out / "latency")

    fig, ax = plt.subplots(figsize=(6.4, 2.3))
    profiles = ["python-build-v1", "python-strict-v1"]
    ll = [perf["PERF-002/003"][p]["landlock_install"]["median_us"] / 1000 for p in profiles]
    sc = [perf["PERF-002/003"][p]["seccomp_install"]["median_us"] / 1000 for p in profiles]
    ax.barh([1, 0], ll, color=PALETTE[1], height=0.4, label="Landlock")
    ax.barh([1, 0], sc, left=ll, color=PALETTE[2], height=0.4, label="seccomp")
    for i, y in enumerate([1, 0]):
        ax.text(ll[i] + sc[i] + 0.04, y, f"{ll[i] + sc[i]:.3f} ms", va="center")
    ax.set_yticks([1, 0], ["Compatibility", "Strict Python"])
    ax.set(xlabel="In-child installation time (ms)", xlim=(0, 1.8))
    ax.legend(ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.02), frameon=False)
    ax.grid(axis="x", alpha=0.18)
    ax.set_axisbelow(True)
    fig.tight_layout()
    _save(fig, out / "overhead")
    return out


if __name__ == "__main__":
    build_figures(Path(__file__).resolve().parents[2])
