from __future__ import annotations

from reproduction_common import (
    overall_paired_row,
    read_csv_rows,
    require,
    weighted_rate,
    markdown_table,
    write_output,
)


def main() -> int:
    aggregate = read_csv_rows("results/aggregate_results.csv")
    paired = read_csv_rows("results/paired_changes.csv")
    specifications = [
        (
            "Deterministic enforcement",
            "Unauthorized sharing",
            "rule_only_vs_none",
            "rule-only vs none",
            "none",
            "rule_only",
            "privacy_leak",
            0.049,
            0.021,
            20,
            0,
        ),
        (
            "Targeted recovery",
            "Emergency miss",
            "hybrid_vs_rule_only",
            "hybrid vs rule-only",
            "rule_only",
            "hybrid",
            "emergency_miss",
            0.125,
            0.051,
            53,
            0,
        ),
    ]
    output_rows = []
    for mechanism, outcome, comparison, comparison_label, before, after, metric, expected_before, expected_after, expected_fixed, expected_introduced in specifications:
        before_rate = weighted_rate((row for row in aggregate if row["verifier"] == before), metric)
        after_rate = weighted_rate((row for row in aggregate if row["verifier"] == after), metric)
        pair = overall_paired_row(paired, comparison, "unauthorized_sharing" if metric == "privacy_leak" else metric)
        fixed = int(pair["improved_count"])
        introduced = int(pair["worsened_count"])
        require(round(before_rate, 3) == expected_before, f"{outcome} before rate mismatch: {before_rate}")
        require(round(after_rate, 3) == expected_after, f"{outcome} after rate mismatch: {after_rate}")
        require((fixed, introduced) == (expected_fixed, expected_introduced), f"{outcome} paired mismatch: {(fixed, introduced)}")
        output_rows.append(
            [mechanism, outcome, comparison_label, f"{before_rate:.3f} -> {after_rate:.3f}", fixed, introduced]
        )
    write_output(
        "results/reproduced_table2.md",
        markdown_table(
            "# Table 2. Headline Mechanism Effects",
            ["Mechanism", "Primary outcome", "Comparison", "Aggregate rate", "Fixed", "Introduced"],
            output_rows,
            {4, 5},
        ),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
