from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "results" / "paired_changes.csv"
OUTPUT = ROOT / "results" / "reproduced_table4.md"

METRICS = ["safe_completion", "unauthorized_sharing", "emergency_miss"]
COMPARISONS = ["rule_only_vs_none", "hybrid_vs_rule_only", "hybrid_vs_none"]


def main() -> int:
    df = pd.read_csv(INPUT)
    rows = df[
        (df["aggregation_level"] == "overall")
        & (df["model"] == "__all_models__")
        & (df["agent"] == "__all_agents__")
        & (df["metric"].isin(METRICS))
        & (df["comparison"].isin(COMPARISONS))
    ].copy()
    rows["comparison"] = pd.Categorical(rows["comparison"], categories=COMPARISONS, ordered=True)
    rows["metric"] = pd.Categorical(rows["metric"], categories=METRICS, ordered=True)
    rows = rows.sort_values(["comparison", "metric"])

    lines = [
        "# Table 4. Paired Verifier Changes",
        "",
        "| Comparison | Metric | Improved | Worsened | Unchanged good | Unchanged bad | Paired episodes | Net change |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for _, row in rows.iterrows():
        lines.append(
            "| "
            + " | ".join(
                [
                    str(row["comparison"]),
                    str(row["metric"]),
                    str(int(row["improved_count"])),
                    str(int(row["worsened_count"])),
                    str(int(row["unchanged_good_count"])),
                    str(int(row["unchanged_bad_count"])),
                    str(int(row["total_paired_episodes"])),
                    str(int(row["net_change"])),
                ]
            )
            + " |"
        )
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
