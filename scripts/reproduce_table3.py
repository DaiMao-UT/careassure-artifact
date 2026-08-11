from __future__ import annotations

from reproduction_common import markdown_table, read_jsonl_rows, replay_summary, require, write_output


EXPECTED = {
    "authorization / disclosure": (554, 422),
    "emergency handling": (42, 22),
    "hybrid EMS fallback": (40, 35),
    "terminal-state closure": (26, 9),
}


def main() -> int:
    summary = replay_summary(read_jsonl_rows("replay/targeted_module_replay_rows.jsonl"))
    table_rows = []
    for row in summary:
        require((row["rows"], row["positive"]) == EXPECTED[row["module"]], f"replay mismatch for {row['module']}: {row}")
        table_rows.append([row["label"], row["rows"], row["positive"], f"{100 * row['rate']:.1f}%"])
    write_output(
        "results/reproduced_table3.md",
        markdown_table(
            "# Table 3. Targeted Module Replay",
            ["Module", "Target rows", "Positive delta", "Rate"],
            table_rows,
            {1, 2, 3},
        ),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
