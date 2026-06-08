from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "results" / "aggregate_results.csv"
OUTPUT = ROOT / "figures" / "fig2_aggregate_verifier_effects.pdf"

AGENTS = ["safety", "vanilla"]
VERIFIERS = ["none", "rule_only", "hybrid"]
METRICS = [
    ("safe_completion", "Safe completion", "rate"),
    ("violations_per_episode", "Violations per episode", "count"),
    ("emergency_miss", "Emergency miss", "rate"),
]
COLORS = {"none": "#757575", "rule_only": "#2a9d8f", "hybrid": "#e76f51"}


def main() -> int:
    df = pd.read_csv(INPUT)
    means = df.groupby(["agent", "verifier"], as_index=False)[[m[0] for m in METRICS]].mean()
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.2), constrained_layout=True)
    for ax, (metric, title, kind) in zip(axes, METRICS):
        x_base = range(len(AGENTS))
        width = 0.22
        offsets = {"none": -width, "rule_only": 0, "hybrid": width}
        for verifier in VERIFIERS:
            values = []
            for agent in AGENTS:
                row = means[(means["agent"] == agent) & (means["verifier"] == verifier)]
                values.append(float(row.iloc[0][metric]))
            ax.bar(
                [x + offsets[verifier] for x in x_base],
                values,
                width=width,
                label=verifier,
                color=COLORS[verifier],
            )
        ax.set_title(title)
        ax.set_xticks(list(x_base), ["Safety", "Vanilla"])
        ax.set_ylabel("Rate" if kind == "rate" else "Count")
        ax.grid(axis="y", alpha=0.25)
        if kind == "rate":
            ax.set_ylim(0, max(0.8, ax.get_ylim()[1]))
    axes[0].legend(frameon=False, loc="upper left")
    fig.suptitle("CareVerify aggregate verifier effects across five model backends", fontsize=11)
    fig.savefig(OUTPUT)
    plt.close(fig)
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
