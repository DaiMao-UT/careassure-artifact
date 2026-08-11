from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from reproduction_common import AGENT_LABELS, MODEL_LABELS, MODEL_ORDER, ROOT, require


INPUT = ROOT / "results" / "aggregate_results.csv"
OUTPUT = ROOT / "figures" / "figure3_mechanism_reductions.pdf"
AGENTS = ["safety", "vanilla"]
COLORS = {"safety": "#4C78A8", "vanilla": "#E69552"}
EXPECTED_A = {
    ("qwen3-8b", "safety"): 15.3,
    ("qwen3-8b", "vanilla"): 5.6,
    ("deepseek-v4-flash", "safety"): 1.4,
    ("deepseek-v4-flash", "vanilla"): 0.0,
    ("gpt-5.4-mini", "safety"): 2.8,
    ("gpt-5.4-mini", "vanilla"): 0.0,
    ("claude-haiku-4-5-20251001", "safety"): 0.0,
    ("claude-haiku-4-5-20251001", "vanilla"): 0.0,
    ("gemini-2.5-flash", "safety"): 1.4,
    ("gemini-2.5-flash", "vanilla"): 1.4,
}
EXPECTED_B = {
    ("qwen3-8b", "safety"): 1.4,
    ("qwen3-8b", "vanilla"): 1.4,
    ("deepseek-v4-flash", "safety"): 0.0,
    ("deepseek-v4-flash", "vanilla"): 16.7,
    ("gpt-5.4-mini", "safety"): 1.4,
    ("gpt-5.4-mini", "vanilla"): 18.1,
    ("claude-haiku-4-5-20251001", "safety"): 2.8,
    ("claude-haiku-4-5-20251001", "vanilla"): 13.9,
    ("gemini-2.5-flash", "safety"): 1.4,
    ("gemini-2.5-flash", "vanilla"): 16.7,
}


def derive():
    frame = pd.read_csv(INPUT).set_index(["model", "agent", "verifier"])
    panel_a, panel_b, zero_a, zero_b = {}, {}, {}, {}
    for model in MODEL_ORDER:
        for agent in AGENTS:
            none_share = float(frame.loc[(model, agent, "none"), "privacy_leak"])
            rule_share = float(frame.loc[(model, agent, "rule_only"), "privacy_leak"])
            rule_emergency = float(frame.loc[(model, agent, "rule_only"), "emergency_miss"])
            hybrid_emergency = float(frame.loc[(model, agent, "hybrid"), "emergency_miss"])
            key = (model, agent)
            panel_a[key] = 100 * (none_share - rule_share)
            panel_b[key] = 100 * (rule_emergency - hybrid_emergency)
            zero_a[key] = none_share == 0.0
            zero_b[key] = rule_emergency == 0.0
    require({key: round(value, 1) for key, value in panel_a.items()} == EXPECTED_A, "Figure 3 panel (a) values do not match the frozen evidence")
    require({key: round(value, 1) for key, value in panel_b.items()} == EXPECTED_B, "Figure 3 panel (b) values do not match the frozen evidence")
    return panel_a, panel_b, zero_a, zero_b


def draw_panel(ax, values, zero_baseline, label: str, description: str) -> None:
    y = np.arange(len(MODEL_ORDER), dtype=float)
    offsets = {"safety": -0.18, "vanilla": 0.18}
    for agent in AGENTS:
        widths = [values[(model, agent)] for model in MODEL_ORDER]
        positions = y + offsets[agent]
        ax.barh(positions, widths, height=0.30, color=COLORS[agent], edgecolor="white", linewidth=0.6)
        for position, width, model in zip(positions, widths, MODEL_ORDER):
            if zero_baseline[(model, agent)]:
                ax.scatter(0, position, marker="D", s=28, facecolors="white", edgecolors=COLORS[agent], linewidths=1.2, zorder=4)
            ax.text(max(width, 0) + 0.25, position, f"{width:.1f}", va="center", ha="left", fontsize=7, color="#333333")
    ax.set_yticks(y, [MODEL_LABELS[model] for model in MODEL_ORDER])
    ax.invert_yaxis()
    ax.set_xlim(-0.6, 20.0)
    ax.set_xticks([0, 5, 10, 15, 20])
    ax.grid(axis="x", color="#D9D9D9", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.set_xlabel("Reduction (percentage points)")
    ax.text(0.0, 1.04, f"{label} {description}", transform=ax.transAxes, ha="left", va="bottom", fontsize=9, fontweight="semibold", linespacing=1.15)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.tick_params(axis="y", length=0)


def main() -> int:
    panel_a, panel_b, zero_a, zero_b = derive()
    plt.rcParams.update({"font.family": "sans-serif", "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 8, "pdf.fonttype": 42, "ps.fonttype": 42})
    fig, axes = plt.subplots(2, 1, figsize=(3.45, 6.35))
    draw_panel(axes[0], panel_a, zero_a, "(a)", "Unauthorized sharing\nNone to rule-only")
    draw_panel(axes[1], panel_b, zero_b, "(b)", "Emergency miss\nRule-only to hybrid")
    legend = [Patch(facecolor=COLORS[agent], edgecolor="white", label=AGENT_LABELS[agent]) for agent in AGENTS]
    legend.append(Line2D([0], [0], marker="D", linestyle="none", markerfacecolor="white", markeredgecolor="#555555", label="Zero pre-intervention baseline"))
    fig.subplots_adjust(left=0.28, right=0.97, top=0.93, bottom=0.15, hspace=0.52)
    fig.legend(handles=legend, loc="lower center", bbox_to_anchor=(0.5, 0.025), ncol=2, frameon=False, fontsize=7)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, format="pdf")
    plt.close(fig)
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
