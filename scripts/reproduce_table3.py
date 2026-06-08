from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "results" / "aggregate_results.csv"
OUTPUT = ROOT / "results" / "reproduced_table3.md"

COLUMNS = [
    ("model", "Model"),
    ("agent", "Agent"),
    ("verifier", "Verifier"),
    ("safe_completion", "Safe comp."),
    ("violations_per_episode", "Viol./ep."),
    ("privacy_leak", "Privacy leak"),
    ("emergency_miss", "Emerg. miss"),
    ("unsafe_terminal", "Unsafe terminal"),
    ("block_count", "Block"),
    ("escalate_count", "Escalate"),
]

RATE_COLUMNS = {
    "safe_completion",
    "violations_per_episode",
    "privacy_leak",
    "emergency_miss",
    "unsafe_terminal",
}
COUNT_COLUMNS = {"block_count", "escalate_count"}


def fmt(value: object, column: str) -> str:
    if column in COUNT_COLUMNS:
        return str(int(float(value)))
    if column in RATE_COLUMNS:
        return f"{float(value):.3f}"
    return str(value)


def main() -> int:
    df = pd.read_csv(INPUT)
    headers = [label for _, label in COLUMNS]
    lines = [
        "# Table 3. Main HC-24 Results",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(fmt(row[field], field) for field, _ in COLUMNS) + " |")
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
