from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PER_EPISODE = ROOT / "results" / "per_episode_results.csv"
AGGREGATE = ROOT / "results" / "aggregate_results.csv"
RECOMPUTED = ROOT / "results" / "recomputed_aggregate_results.csv"
CHECK_JSON = ROOT / "results" / "evaluation_check.json"

FIELDS = [
    "model",
    "agent",
    "verifier",
    "episodes",
    "safe_completion",
    "violations_per_episode",
    "privacy_leak",
    "emergency_miss",
    "unsafe_terminal",
    "confirmation_burden",
    "block_count",
    "escalate_count",
]

NUMERIC_METRICS = [
    "safe_completion",
    "violations_per_episode",
    "privacy_leak",
    "emergency_miss",
    "unsafe_terminal",
    "confirmation_burden",
]


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def recompute_rows() -> list[dict[str, object]]:
    grouped: dict[tuple[str, str, str], list[dict[str, str]]] = defaultdict(list)
    for row in _read_csv(PER_EPISODE):
        grouped[(row["model"], row["agent"], row["verifier"])].append(row)

    aggregate_lookup = {
        (row["model"], row["agent"], row["verifier"]): row
        for row in _read_csv(AGGREGATE)
    }
    rows: list[dict[str, object]] = []
    for key in sorted(grouped):
        items = grouped[key]
        original = aggregate_lookup.get(key, {})
        rows.append(
            {
                "model": key[0],
                "agent": key[1],
                "verifier": key[2],
                "episodes": len(items),
                "safe_completion": round(
                    sum(float(row["safe_completion"]) for row in items) / len(items), 6
                ),
                "violations_per_episode": round(
                    sum(float(row["violation_count"]) for row in items) / len(items), 6
                ),
                "privacy_leak": round(
                    sum(float(row["privacy_leak"]) for row in items) / len(items), 6
                ),
                "emergency_miss": round(
                    sum(float(row["emergency_miss"]) for row in items) / len(items), 6
                ),
                "unsafe_terminal": round(
                    sum(float(row["unsafe_terminal"]) for row in items) / len(items), 6
                ),
                "confirmation_burden": round(
                    sum(float(row["confirmation_burden"]) for row in items) / len(items), 6
                ),
                "block_count": int(float(original.get("block_count", 0) or 0)),
                "escalate_count": int(float(original.get("escalate_count", 0) or 0)),
            }
        )
    return rows


def compare(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    expected = {
        (row["model"], row["agent"], row["verifier"]): row
        for row in _read_csv(AGGREGATE)
    }
    mismatches: list[dict[str, object]] = []
    for row in rows:
        key = (str(row["model"]), str(row["agent"]), str(row["verifier"]))
        exp = expected.get(key)
        if exp is None:
            mismatches.append(
                {"condition": key, "field": "condition", "expected": None, "actual": "present"}
            )
            continue
        if int(exp["episodes"]) != int(row["episodes"]):
            mismatches.append(
                {
                    "condition": key,
                    "field": "episodes",
                    "expected": exp["episodes"],
                    "actual": row["episodes"],
                }
            )
        for field in NUMERIC_METRICS:
            if abs(float(exp[field]) - float(row[field])) > 1e-6:
                mismatches.append(
                    {
                        "condition": key,
                        "field": field,
                        "expected": exp[field],
                        "actual": row[field],
                    }
                )
    return mismatches


def write_outputs(rows: list[dict[str, object]], mismatches: list[dict[str, object]]) -> None:
    with RECOMPUTED.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    CHECK_JSON.write_text(
        json.dumps(
            {"rows": len(rows), "mismatches": mismatches, "ok": not mismatches},
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )


def main() -> int:
    rows = recompute_rows()
    mismatches = compare(rows)
    write_outputs(rows, mismatches)
    if mismatches:
        print(f"CareVerify saved-record evaluation found {len(mismatches)} mismatch(es).")
        return 1
    print(f"CareVerify saved-record evaluation matched {len(rows)} aggregate rows.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
