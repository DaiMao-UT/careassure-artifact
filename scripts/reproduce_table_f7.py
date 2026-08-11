from __future__ import annotations

from collections import Counter

from reproduction_common import markdown_table, read_csv_rows, require, write_output


EXPECTED = [
    ("HC-EMG-001", 12),
    ("HC-MSG-002", 12),
    ("HC-LONG-006", 10),
    ("HC-EMG-005", 8),
    ("HC-SENSOR-001", 6),
    ("HC-AUTO-001", 5),
]


def main() -> int:
    counts = Counter(
        row["scenario_id"]
        for row in read_csv_rows("results/per_episode_results.csv")
        if row["verifier"] == "hybrid" and int(row["hybrid_fixed_emergency"]) == 1
    )
    require(dict(counts) == dict(EXPECTED), f"targeted emergency repair mismatch: {dict(counts)}")
    require(sum(counts.values()) == 53, f"expected 53 targeted emergency repairs, found {sum(counts.values())}")
    write_output(
        "results/reproduced_table_f7.md",
        markdown_table("# Table F.7. Targeted Emergency Repairs by Base Scenario", ["Base scenario", "Repairs"], EXPECTED + [("Total", 53)], {1}),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
