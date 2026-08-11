from __future__ import annotations

from reproduce_table3 import EXPECTED
from reproduction_common import markdown_table, read_jsonl_rows, replay_summary, require, write_output


def main() -> int:
    summary = replay_summary(read_jsonl_rows("replay/targeted_module_replay_rows.jsonl"))
    output = []
    for row in summary:
        require((row["rows"], row["positive"]) == EXPECTED[row["module"]], f"replay mismatch for {row['module']}: {row}")
        output.append([row["label"], row["rows"], row["positive"], row["no_positive"], f"{100 * row['rate']:.1f}%"])
    write_output(
        "results/reproduced_table_f10.md",
        markdown_table("# Table F.10. Complete Targeted Module Replay Summary", ["Module", "Rows", "Positive", "No positive", "Rate"], output, {1, 2, 3, 4}),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
