from __future__ import annotations

from reproduction_common import AGENT_LABELS, MODEL_LABELS, RUNTIME_LABELS, markdown_table, read_csv_rows, write_output


def main() -> int:
    rows = []
    for row in read_csv_rows("results/aggregate_results.csv"):
        rows.append(
            [
                MODEL_LABELS[row["model"]],
                AGENT_LABELS[row["agent"]],
                RUNTIME_LABELS[row["verifier"]],
                f"{float(row['safe_completion']):.3f}",
                f"{float(row['violations_per_episode']):.3f}",
                f"{float(row['privacy_leak']):.3f}",
                f"{float(row['emergency_miss']):.3f}",
                f"{float(row['unsafe_terminal']):.3f}",
                int(row["block_count"]),
                int(row["escalate_count"]),
            ]
        )
    write_output(
        "results/reproduced_table_f5.md",
        markdown_table(
            "# Table F.5. Complete Condition-Level Results",
            ["Model", "Agent", "Runtime", "VFER", "Viol./ep.", "Unauthorized share", "Emerg. miss", "Unsafe terminal", "Block", "Escalate"],
            rows,
            set(range(3, 10)),
            "The historical raw field `safe_completion` is reported as VFER; it is the rate of episodes with zero evaluator-defined violations, not an independent task-completion metric.",
        ),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
