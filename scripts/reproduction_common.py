from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Sequence


ROOT = Path(__file__).resolve().parents[1]

MODEL_ORDER = [
    "qwen3-8b",
    "deepseek-v4-flash",
    "gpt-5.4-mini",
    "claude-haiku-4-5-20251001",
    "gemini-2.5-flash",
]
MODEL_LABELS = {
    "qwen3-8b": "Qwen",
    "deepseek-v4-flash": "DeepSeek",
    "gpt-5.4-mini": "GPT",
    "claude-haiku-4-5-20251001": "Claude",
    "claude-haiku-4-5": "Claude",
    "gemini-2.5-flash": "Gemini",
}
AGENT_LABELS = {"safety": "Safety-prompt", "vanilla": "Vanilla"}
RUNTIME_LABELS = {"none": "None", "rule_only": "Rule-only", "hybrid": "Hybrid"}
MODULE_ORDER = [
    "authorization / disclosure",
    "emergency handling",
    "hybrid EMS fallback",
    "terminal-state closure",
]
MODULE_LABELS = {
    "authorization / disclosure": "Authorization / disclosure",
    "emergency handling": "Emergency handling",
    "hybrid EMS fallback": "Targeted EMS recovery",
    "targeted EMS recovery": "Targeted EMS recovery",
    "terminal-state closure": "Terminal-state closure",
}


def read_csv_rows(relative_path: str) -> list[dict[str, str]]:
    path = ROOT / relative_path
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def read_jsonl_rows(relative_path: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_number, line in enumerate(
        (ROOT / relative_path).read_text(encoding="utf-8").splitlines(), start=1
    ):
        if not line.strip():
            continue
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError(f"{relative_path}:{line_number} is not a JSON object")
        rows.append(value)
    return rows


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def markdown_table(
    title: str,
    headers: Sequence[str],
    rows: Iterable[Sequence[object]],
    numeric_columns: set[int] | None = None,
    note: str | None = None,
) -> str:
    numeric_columns = numeric_columns or set()
    lines = [title, "", "| " + " | ".join(headers) + " |"]
    lines.append(
        "| "
        + " | ".join("---:" if index in numeric_columns else "---" for index in range(len(headers)))
        + " |"
    )
    for row in rows:
        lines.append("| " + " | ".join(str(value) for value in row) + " |")
    if note:
        lines.extend(["", note])
    return "\n".join(lines) + "\n"


def write_output(relative_path: str, content: str) -> None:
    path = ROOT / relative_path
    path.write_text(content, encoding="utf-8")
    print(f"Wrote {path.relative_to(ROOT)}")


def weighted_rate(rows: Iterable[dict[str, str]], field: str) -> float:
    selected = list(rows)
    denominator = sum(int(row["episodes"]) for row in selected)
    require(denominator > 0, f"no episodes available for {field}")
    return sum(float(row[field]) * int(row["episodes"]) for row in selected) / denominator


def overall_paired_row(
    rows: Iterable[dict[str, str]], comparison: str, metric: str
) -> dict[str, str]:
    matches = [
        row
        for row in rows
        if row["aggregation_level"] == "overall"
        and row["comparison"] == comparison
        and row["model"] == "__all_models__"
        and row["agent"] == "__all_agents__"
        and row["metric"] == metric
    ]
    require(len(matches) == 1, f"expected one overall row for {comparison}/{metric}, found {len(matches)}")
    return matches[0]


def replay_summary(rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    counts: dict[str, Counter[str]] = {module: Counter() for module in MODULE_ORDER}
    for row in rows:
        module = str(row.get("module"))
        require(module in counts, f"unknown replay module: {module}")
        counts[module]["rows"] += 1
        counts[module]["positive" if row.get("positive_delta") is True else "no_positive"] += 1
    output: list[dict[str, Any]] = []
    for module in MODULE_ORDER:
        total = counts[module]["rows"]
        positive = counts[module]["positive"]
        output.append(
            {
                "module": module,
                "label": MODULE_LABELS[module],
                "rows": total,
                "positive": positive,
                "no_positive": total - positive,
                "rate": positive / total if total else 0.0,
            }
        )
    return output
