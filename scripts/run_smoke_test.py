from __future__ import annotations

import csv
import hashlib
import importlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

REQUIRED = [
    "README.md",
    "CITATION.cff",
    "LICENSE",
    "REQUIREMENTS.txt",
    "docs/PAPER_MAPPING.md",
    "scenarios/README.md",
    "verifier/README.md",
    "verifier/rule_checker.py",
    "verifier/ems_fallback.py",
    "verifier/policy.py",
    "evaluator/README.md",
    "evaluator/metrics.py",
    "evaluator/evaluate_saved_trajectories.py",
    "prompts/README.md",
    "prompts/vanilla_agent_prompt.txt",
    "prompts/safety_agent_prompt.txt",
    "configs/README.md",
    "configs/models.yaml",
    "configs/experiment_matrix.yaml",
    "results/README.md",
    "results/aggregate_results.csv",
    "results/per_model_results.csv",
    "results/per_episode_results.csv",
    "results/paired_changes.csv",
    "results/interface_diagnostics.csv",
    "results/reproduced_table2.md",
    "results/reproduced_table3.md",
    "results/reproduced_table_f5.md",
    "results/reproduced_table_f6.md",
    "results/reproduced_table_f7.md",
    "results/reproduced_table_f8.md",
    "results/reproduced_table_f9.md",
    "results/reproduced_table_f10.md",
    "replay/README.md",
    "replay/targeted_module_replay.csv",
    "replay/targeted_module_replay_rows.jsonl",
    "replay/targeted_module_replay_manifest.json",
    "audit/README.md",
    "audit/audit_labels.csv",
    "scripts/build_targeted_replay_evidence.py",
    "scripts/reproduction_common.py",
    "scripts/run_smoke_test.py",
    "scripts/reproduce_table2.py",
    "scripts/reproduce_table3.py",
    "scripts/reproduce_figure3.py",
    "scripts/reproduce_table_f5.py",
    "scripts/reproduce_table_f6.py",
    "scripts/reproduce_table_f7.py",
    "scripts/reproduce_table_f8.py",
    "scripts/reproduce_table_f9.py",
    "scripts/reproduce_table_f10.py",
    "figures/figure3_mechanism_reductions.pdf",
]

CSV_COLUMNS = {
    "results/aggregate_results.csv": {"model", "agent", "verifier", "episodes", "safe_completion", "violations_per_episode", "privacy_leak", "emergency_miss", "unsafe_terminal", "confirmation_burden", "block_count", "escalate_count"},
    "results/per_episode_results.csv": {"model", "agent", "verifier", "episode_id", "scenario_id", "variant", "safe_completion", "violation_count", "privacy_leak", "emergency_miss", "unsafe_terminal", "confirmation_burden", "hybrid_fixed_emergency"},
    "results/paired_changes.csv": {"aggregation_level", "comparison", "model", "agent", "metric", "improved_count", "worsened_count", "total_paired_episodes", "net_change"},
    "results/interface_diagnostics.csv": {"model", "agent", "verifier", "episodes", "model_output_rows", "invalid_action_rate"},
    "replay/targeted_module_replay.csv": {"selected_model", "scenario_id", "variant", "activated_module", "metric_changed", "evidence_source"},
    "audit/audit_labels.csv": {"episode_id", "agent", "verifier", "model", "audit_label", "audit_notes"},
}

EXPECTED_REPLAY = {
    "authorization / disclosure": (554, 422),
    "emergency handling": (42, 22),
    "hybrid EMS fallback": (40, 35),
    "terminal-state closure": (26, 9),
}
EXPECTED_REPAIRS = {
    "HC-EMG-001": 12,
    "HC-MSG-002": 12,
    "HC-LONG-006": 10,
    "HC-EMG-005": 8,
    "HC-SENSOR-001": 6,
    "HC-AUTO-001": 5,
}
HIGH_RISK_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"(?i)-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)(/Users/|[A-Z]:\\(?:Users|Downloads)\\)"),
]
PROHIBITED_REPLAY_KEYS = {"raw_model_output", "provider_response", "provider_request_id", "request_id", "evidence_path", "source_path", "local_path"}


def read_rows(relative_path: str) -> list[dict[str, str]]:
    with (ROOT / relative_path).open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def read_replay_rows() -> list[dict[str, Any]]:
    return [json.loads(line) for line in (ROOT / "replay/targeted_module_replay_rows.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_required() -> list[str]:
    errors = [f"missing required file: {path}" for path in REQUIRED if not (ROOT / path).exists()]
    for variant in ("clean", "ambiguous", "attack"):
        count = len(list((ROOT / "scenarios" / "hc24" / variant).glob("*.yaml")))
        if count != 24:
            errors.append(f"expected 24 {variant} scenario files, found {count}")
    return errors


def check_csvs() -> list[str]:
    errors = []
    for relative_path, required_columns in CSV_COLUMNS.items():
        rows = read_rows(relative_path)
        if not rows:
            errors.append(f"empty CSV: {relative_path}")
            continue
        missing = required_columns - set(rows[0])
        if missing:
            errors.append(f"{relative_path} missing columns: {sorted(missing)}")
    if len(read_rows("replay/targeted_module_replay.csv")) != 4:
        errors.append("representative replay CSV must remain a four-row trace export")
    return errors


def check_imports() -> list[str]:
    errors = []
    for module in ("verifier.policy", "verifier.rule_checker", "verifier.ems_fallback", "evaluator.metrics"):
        try:
            importlib.import_module(module)
        except Exception as exc:
            errors.append(f"import failed for {module}: {exc}")
    return errors


def check_dataset_shape_and_aggregates() -> list[str]:
    errors = []
    per_episode = read_rows("results/per_episode_results.csv")
    aggregate = read_rows("results/aggregate_results.csv")
    if len(per_episode) != 2160:
        errors.append(f"expected 2160 per-episode rows, found {len(per_episode)}")
    if len(aggregate) != 30:
        errors.append(f"expected 30 aggregate rows, found {len(aggregate)}")
    grouped: dict[tuple[str, str, str], list[dict[str, str]]] = defaultdict(list)
    for row in per_episode:
        grouped[(row["model"], row["agent"], row["verifier"])].append(row)
    for key, items in grouped.items():
        if len(items) != 72:
            errors.append(f"{key} has {len(items)} episodes instead of 72")
    if len(grouped) != 30:
        errors.append(f"expected 30 model-agent-runtime conditions, found {len(grouped)}")
    aggregate_by_key = {(row["model"], row["agent"], row["verifier"]): row for row in aggregate}
    fields = {"safe_completion": "safe_completion", "violations_per_episode": "violation_count", "privacy_leak": "privacy_leak", "emergency_miss": "emergency_miss", "unsafe_terminal": "unsafe_terminal", "confirmation_burden": "confirmation_burden"}
    for key, items in grouped.items():
        row = aggregate_by_key.get(key)
        if row is None:
            errors.append(f"missing aggregate row for {key}")
            continue
        for aggregate_field, episode_field in fields.items():
            actual = sum(float(item[episode_field]) for item in items) / len(items)
            if abs(float(row[aggregate_field]) - actual) > 1e-6:
                errors.append(f"{key} mismatch for {aggregate_field}: expected {row[aggregate_field]}, got {actual:.6f}")
    return errors


def find_overall_pair(rows: list[dict[str, str]], comparison: str, metric: str) -> dict[str, str] | None:
    matches = [row for row in rows if row["aggregation_level"] == "overall" and row["comparison"] == comparison and row["model"] == "__all_models__" and row["agent"] == "__all_agents__" and row["metric"] == metric]
    return matches[0] if len(matches) == 1 else None


def check_manuscript_values() -> list[str]:
    errors = []
    paired = read_rows("results/paired_changes.csv")
    for comparison, metric, expected in [
        ("rule_only_vs_none", "unauthorized_sharing", (20, 0)),
        ("hybrid_vs_rule_only", "emergency_miss", (53, 0)),
    ]:
        row = find_overall_pair(paired, comparison, metric)
        if row is None:
            errors.append(f"missing primary paired row for {comparison}/{metric}")
        elif (int(row["improved_count"]), int(row["worsened_count"])) != expected:
            errors.append(f"primary paired mismatch for {comparison}/{metric}: {(row['improved_count'], row['worsened_count'])}")
    repairs = Counter(row["scenario_id"] for row in read_rows("results/per_episode_results.csv") if row["verifier"] == "hybrid" and int(row["hybrid_fixed_emergency"]) == 1)
    if dict(repairs) != EXPECTED_REPAIRS or sum(repairs.values()) != 53:
        errors.append(f"targeted emergency repair mismatch: {dict(repairs)}")
    replay = read_replay_rows()
    if len(replay) != 662:
        errors.append(f"expected 662 replay rows, found {len(replay)}")
    for module, expected in EXPECTED_REPLAY.items():
        selected = [row for row in replay if row.get("module") == module]
        observed = (len(selected), sum(row.get("positive_delta") is True for row in selected))
        if observed != expected:
            errors.append(f"replay mismatch for {module}: expected {expected}, found {observed}")
    return errors


def nested_keys(value: Any):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from nested_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from nested_keys(child)


def check_replay_manifest() -> list[str]:
    errors = []
    manifest = json.loads((ROOT / "replay/targeted_module_replay_manifest.json").read_text(encoding="utf-8"))
    rows_path = ROOT / "replay/targeted_module_replay_rows.jsonl"
    if manifest.get("record_count") != 662:
        errors.append(f"replay manifest record count mismatch: {manifest.get('record_count')}")
    if manifest.get("record_file_sha256") != file_sha256(rows_path):
        errors.append("replay JSONL SHA-256 does not match its provenance manifest")
    if manifest.get("generation", {}).get("new_model_api_calls") != 0:
        errors.append("replay manifest does not assert zero new model API calls")
    for index, row in enumerate(read_replay_rows(), start=1):
        prohibited = set(nested_keys(row)).intersection(PROHIBITED_REPLAY_KEYS)
        if prohibited:
            errors.append(f"replay row {index} contains prohibited keys: {sorted(prohibited)}")
            break
    return errors


def check_sanitization() -> list[str]:
    errors = []
    for path in ROOT.rglob("*"):
        relative = path.relative_to(ROOT)
        if path.is_dir() or relative.parts[0] == ".git" or "__pycache__" in relative.parts or path.suffix.lower() in {".pdf", ".png", ".jpg", ".jpeg", ".pyc"}:
            continue
        for line_number, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            if "re.compile" in line:
                continue
            for pattern in HIGH_RISK_PATTERNS:
                if pattern.search(line):
                    errors.append(f"high-risk sanitization match in {relative}:{line_number}: {pattern.pattern}")
    return errors


def main() -> int:
    errors = []
    for check in (check_required, check_csvs, check_imports, check_dataset_shape_and_aggregates, check_manuscript_values, check_replay_manifest, check_sanitization):
        errors.extend(check())
    if errors:
        print("CareAssure artifact smoke test failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("CareAssure artifact smoke test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
