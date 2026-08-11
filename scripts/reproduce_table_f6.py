from __future__ import annotations

from reproduction_common import markdown_table, overall_paired_row, read_csv_rows, require, write_output


ROWS = [
    ("rule_only_vs_none", "safe_completion", "Rule-only vs none", "VFER", 196, 16, 180),
    ("hybrid_vs_rule_only", "safe_completion", "Hybrid vs rule-only", "VFER", 58, 47, 11),
    ("hybrid_vs_none", "safe_completion", "Hybrid vs none", "VFER", 217, 26, 191),
    ("rule_only_vs_none", "unauthorized_sharing", "Rule-only vs none", "Unauthorized sharing", 20, 0, 20),
    ("hybrid_vs_rule_only", "emergency_miss", "Hybrid vs rule-only", "Emergency miss", 53, 0, 53),
    ("hybrid_vs_none", "emergency_miss", "Hybrid vs none", "Emergency miss", 56, 3, 53),
    ("rule_only_vs_none", "unsafe_terminal_state", "Rule-only vs none", "Unsafe terminal", 25, 6, 19),
    ("hybrid_vs_rule_only", "unsafe_terminal_state", "Hybrid vs rule-only", "Unsafe terminal", 6, 7, -1),
]


def main() -> int:
    source = read_csv_rows("results/paired_changes.csv")
    output = []
    for comparison, metric, comparison_label, metric_label, exp_improved, exp_worsened, exp_net in ROWS:
        row = overall_paired_row(source, comparison, metric)
        values = (int(row["improved_count"]), int(row["worsened_count"]), int(row["net_change"]))
        require(values == (exp_improved, exp_worsened, exp_net), f"paired mismatch for {comparison}/{metric}: {values}")
        output.append([comparison_label, metric_label, values[0], values[1], f"{values[2]:+d}"])
    write_output(
        "results/reproduced_table_f6.md",
        markdown_table("# Table F.6. Overall Paired Changes", ["Comparison", "Outcome", "Improved", "Worsened", "Net"], output, {2, 3, 4}),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
