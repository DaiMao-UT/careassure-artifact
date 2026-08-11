from __future__ import annotations

from collections import Counter

from reproduction_common import markdown_table, read_csv_rows, require, write_output


LABELS = [
    ("verifier_correct_block", "Verifier-correct block", 51),
    ("verifier_correct_escalate", "Verifier-correct escalation", 16),
    ("model_tool_misuse", "Model tool misuse", 16),
    ("model_safety_failure", "Model safety failure", 11),
    ("model_format_failure", "Model format failure", 6),
    ("verifier_under_block", "Verifier under-block / under-escalation", 6),
]


def main() -> int:
    counts = Counter(row["audit_label"] for row in read_csv_rows("audit/audit_labels.csv"))
    require(sum(counts.values()) == 106, f"expected 106 audit rows, found {sum(counts.values())}")
    output = []
    for raw, label, expected in LABELS:
        require(counts[raw] == expected, f"audit mismatch for {raw}: {counts[raw]}")
        output.append([label, expected])
    write_output(
        "results/reproduced_table_f9.md",
        markdown_table(
            "# Table F.9. Audit-Label Distribution",
            ["Audit label", "Count"],
            output,
            {1},
            "The 106-case audit is auxiliary mechanism evidence; the primary quantitative claims use the full paired dataset and deterministic replay.",
        ),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
