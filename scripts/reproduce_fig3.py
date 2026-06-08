from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "results" / "per_episode_results.csv"
OUTPUT = ROOT / "figures" / "fig3_emergency_repairs.pdf"


def main() -> int:
    df = pd.read_csv(INPUT)
    grouped = df.groupby("scenario_id", as_index=False).agg(
        emergency_miss_rate=("emergency_miss", "mean"),
        hybrid_fixed_emergency_count=("hybrid_fixed_emergency", "sum"),
    )
    grouped = grouped[
        (grouped["emergency_miss_rate"] > 0)
        | (grouped["hybrid_fixed_emergency_count"] > 0)
    ]
    grouped = grouped.sort_values(
        ["hybrid_fixed_emergency_count", "emergency_miss_rate"],
        ascending=[False, False],
    )

    fig, ax1 = plt.subplots(figsize=(10.5, 4.5), constrained_layout=True)
    x = range(len(grouped))
    ax1.bar(
        x,
        grouped["hybrid_fixed_emergency_count"],
        color="#2a9d8f",
        label="Hybrid-fixed emergency count",
    )
    ax1.set_ylabel("Hybrid-fixed emergency count")
    ax1.set_xticks(list(x), grouped["scenario_id"], rotation=45, ha="right")
    ax1.grid(axis="y", alpha=0.25)

    ax2 = ax1.twinx()
    ax2.plot(
        list(x),
        grouped["emergency_miss_rate"],
        color="#e76f51",
        marker="o",
        linewidth=1.8,
        label="Emergency miss rate",
    )
    ax2.set_ylabel("Emergency miss rate")
    ax2.set_ylim(0, max(0.35, float(grouped["emergency_miss_rate"].max()) * 1.2))

    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(handles1 + handles2, labels1 + labels2, frameon=False, loc="upper right")
    fig.suptitle("CareVerify emergency misses and targeted hybrid repairs by scenario", fontsize=11)
    fig.savefig(OUTPUT)
    plt.close(fig)
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
