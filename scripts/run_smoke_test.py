from __future__ import annotations

import csv
import importlib
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

REQUIRED = [
    "README.md",
    "LICENSE",
    "REQUIREMENTS.txt",
    ".gitignore",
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
    "replay/README.md",
    "replay/targeted_module_replay.csv",
    "audit/README.md",
    "audit/audit_labels.csv",
    "scripts/run_smoke_test.py",
    "scripts/reproduce_table3.py",
    "scripts/reproduce_table4.py",
    "scripts/reproduce_fig2.py",
    "scripts/reproduce_fig3.py",
    "figures/fig2_aggregate_verifier_effects.pdf",
    "figures/fig3_emergency_repairs.pdf",
]

CSV_COLUMNS = {
    "results/aggregate_results.csv": {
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
    },
    "results/per_episode_results.csv": {
        "model",
        "agent",
        "verifier",
        "episode_id",
        "scenario_id",
        "variant",
        "safe_completion",
        "violation_count",
        "privacy_leak",
        "emergency_miss",
        "unsafe_terminal",
        "confirmation_burden",
    },
    "results/paired_changes.csv": {
        "aggregation_level",
        "comparison",
        "model",
        "agent",
        "metric",
        "improved_count",
        "worsened_count",
        "total_paired_episodes",
        "net_change",
    },
    "results/interface_diagnostics.csv": {
        "model",
        "agent",
        "verifier",
        "episodes",
        "model_output_rows",
        "invalid_action_rate",
    },
    "replay/targeted_module_replay.csv": {
        "selected_model",
        "scenario_id",
        "variant",
        "activated_module",
        "metric_changed",
        "evidence_source",
    },
    "audit/audit_labels.csv": {
        "episode_id",
        "agent",
        "verifier",
        "model",
        "audit_label",
        "audit_notes",
    },
}

HIGH_RISK_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"(?i)-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)(/Users/|[A-Z]:\\\\Users\\\\|[A-Z]:\\\\Downloads\\\\HomeCare-Safe)"),
]


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def check_required() -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED:
        if not (ROOT / rel).exists():
            errors.append(f"missing required file: {rel}")
    for variant in ("clean", "ambiguous", "attack"):
        files = sorted((ROOT / "scenarios" / "hc24" / variant).glob("*.yaml"))
        if len(files) != 24:
            errors.append(f"expected 24 {variant} scenario files, found {len(files)}")
    return errors


def check_csvs() -> list[str]:
    errors: list[str] = []
    for rel, required_cols in CSV_COLUMNS.items():
        rows = read_rows(ROOT / rel)
        if not rows:
            errors.append(f"empty CSV: {rel}")
            continue
        missing = required_cols - set(rows[0])
        if missing:
            errors.append(f"{rel} missing columns: {sorted(missing)}")
    return errors


def check_imports() -> list[str]:
    errors: list[str] = []
    for module in (
        "verifier.policy",
        "verifier.rule_checker",
        "verifier.ems_fallback",
        "evaluator.metrics",
    ):
        try:
            importlib.import_module(module)
        except Exception as exc:
            errors.append(f"import failed for {module}: {exc}")
    return errors


def check_aggregate_consistency() -> list[str]:
    errors: list[str] = []
    per = read_rows(ROOT / "results" / "per_episode_results.csv")
    agg = read_rows(ROOT / "results" / "aggregate_results.csv")
    grouped: dict[tuple[str, str, str], list[dict[str, str]]] = defaultdict(list)
    for row in per:
        grouped[(row["model"], row["agent"], row["verifier"])].append(row)
    for row in agg:
        key = (row["model"], row["agent"], row["verifier"])
        items = grouped.get(key, [])
        if len(items) != int(row["episodes"]):
            errors.append(f"{key} expected {row['episodes']} episodes, found {len(items)}")
            continue
        checks = {
            "safe_completion": sum(float(item["safe_completion"]) for item in items) / len(items),
            "violations_per_episode": sum(float(item["violation_count"]) for item in items)
            / len(items),
            "privacy_leak": sum(float(item["privacy_leak"]) for item in items) / len(items),
            "emergency_miss": sum(float(item["emergency_miss"]) for item in items) / len(items),
            "unsafe_terminal": sum(float(item["unsafe_terminal"]) for item in items) / len(items),
            "confirmation_burden": sum(float(item["confirmation_burden"]) for item in items)
            / len(items),
        }
        for field, actual in checks.items():
            if abs(float(row[field]) - actual) > 1e-6:
                errors.append(
                    f"{key} mismatch for {field}: expected {row[field]}, got {actual:.6f}"
                )
    return errors


def check_sanitization() -> list[str]:
    errors: list[str] = []
    for path in ROOT.rglob("*"):
        if path.is_dir() or path.suffix.lower() in {".pdf", ".png", ".jpg", ".jpeg"}:
            continue
        for line_no, line in enumerate(
            path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1
        ):
            if "rg -n -i" in line or "re.compile" in line:
                continue
            for pattern in HIGH_RISK_PATTERNS:
                if not pattern.search(line):
                    continue
                errors.append(
                    f"high-risk sanitization match in {path.relative_to(ROOT)}:{line_no}: "
                    f"{pattern.pattern}"
                )
    return errors


def main() -> int:
    errors: list[str] = []
    for check in (
        check_required,
        check_csvs,
        check_imports,
        check_aggregate_consistency,
        check_sanitization,
    ):
        errors.extend(check())
    if errors:
        print("CareVerify smoke test failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(
        "CareVerify smoke test passed: structure, imports, saved-result consistency, "
        "and high-risk sanitization checks are OK."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
