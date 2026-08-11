from __future__ import annotations

from collections import defaultdict

from reproduction_common import AGENT_LABELS, RUNTIME_LABELS, markdown_table, read_csv_rows, require, write_output


FIELDS = [
    "invalid_action_count",
    "parser_failure_invalid_json_count",
    "missing_required_normalizer_count",
    "missing_required_runtime_count",
    "tool_execution_error_count",
]
EXPECTED = {
    ("safety", "none"): (0.61, 0.00, 0.38, 29.73, 29.87),
    ("safety", "rule_only"): (0.43, 0.00, 0.25, 28.38, 28.63),
    ("safety", "hybrid"): (0.28, 0.00, 0.11, 27.02, 27.30),
    ("vanilla", "none"): (0.71, 0.03, 0.50, 35.28, 83.05),
    ("vanilla", "rule_only"): (1.44, 0.00, 1.02, 58.80, 60.06),
    ("vanilla", "hybrid"): (1.05, 0.00, 0.71, 51.59, 52.55),
}


def main() -> int:
    grouped: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in read_csv_rows("results/interface_diagnostics.csv"):
        grouped[(row["agent"], row["verifier"])].append(row)
    output = []
    for key in EXPECTED:
        rows = grouped[key]
        denominator = sum(int(row["model_output_rows"]) for row in rows)
        values = tuple(100 * sum(int(row[field]) for row in rows) / denominator for field in FIELDS)
        require(tuple(round(value, 2) for value in values) == EXPECTED[key], f"interface diagnostic mismatch for {key}: {values}")
        output.append([AGENT_LABELS[key[0]], RUNTIME_LABELS[key[1]], *(f"{value:.2f}%" for value in values)])
    write_output(
        "results/reproduced_table_f8.md",
        markdown_table(
            "# Table F.8. Executable-Interface Diagnostics",
            ["Agent", "Runtime", "Invalid action", "Invalid JSON", "Missing normalizer", "Missing runtime", "Tool mismatch"],
            output,
            {2, 3, 4, 5, 6},
            "Runtime tool mismatch is supplementary interface evidence and is not itself an evaluator-defined safety violation.",
        ),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
