# CareAssure Artifact

Artifact for **CareAssure: Action-Boundary Runtime Assurance for Tool-Using Home-Care LLM Agents**.

## Overview

CareAssure studies safety for effectful, tool-using agents at the action boundary: the point immediately before a candidate action can produce an external effect. It separates two runtime-safety responsibilities:

- **Prohibitive constraints:** deterministic pre-effect enforcement prevents a forbidden effect, such as unauthorized sharing.
- **Positive safety obligations:** blocking an invalid action may leave a required effect missing. CareAssure can construct a separate, minimum-disclosure emergency recovery candidate and send it through the same deterministic admissibility boundary before execution.

HC-24 is a controlled executable home-care testbed for mechanism evaluation. It contains 24 base scenarios, each instantiated as clean, ambiguous, and attack variants. The frozen study covers five model backends, two agent conditions, three runtime conditions, and 72 episodes per condition, for 2,160 runs.

## Repository Contents

- `scenarios/`: HC-24 scenario specifications and evaluator-only assertions.
- `verifier/`: deterministic pre-effect checks, runtime-visible policy helpers, and targeted EMS recovery logic.
- `evaluator/`: post-execution metric code and saved-record consistency checks.
- `results/`: frozen condition, episode, paired-change, and interface-diagnostic records plus reproduced tables.
- `replay/`: representative replay traces and the sanitized per-target replay evidence used for Table 3 and Table F.10.
- `audit/`: path-sanitized auxiliary audit labels.
- `configs/` and `prompts/`: sanitized study metadata and agent prompts.
- `scripts/`: deterministic reproduction, replay-evidence, plotting, and smoke-test entry points.

## Quick Start

```bash
python -m pip install -r REQUIREMENTS.txt
python scripts/run_smoke_test.py
python scripts/reproduce_table2.py
python scripts/reproduce_table3.py
python scripts/reproduce_figure3.py
```

Appendix tables:

```bash
python scripts/reproduce_table_f5.py
python scripts/reproduce_table_f6.py
python scripts/reproduce_table_f7.py
python scripts/reproduce_table_f8.py
python scripts/reproduce_table_f9.py
python scripts/reproduce_table_f10.py
```

All default reproduction commands use frozen local files and make no live model or provider API calls.

## Main-Paper Evidence

- **Table 2:** `scripts/reproduce_table2.py`, using aggregate and paired-change records.
- **Table 3:** `scripts/reproduce_table3.py`, aggregating the sanitized per-target replay JSONL.
- **Figure 3:** `scripts/reproduce_figure3.py`, showing mechanism-specific percentage-point reductions by model and agent condition.

Figures 1 and 2 are conceptual manuscript schematics and are not generated from experiment data.

## Appendix Evidence

- **Table F.5:** complete condition-level result matrix.
- **Table F.6:** manuscript-relevant paired changes.
- **Table F.7:** targeted emergency repairs by base scenario.
- **Table F.8:** supplementary executable-interface diagnostics.
- **Table F.9:** auxiliary audit-label distribution.
- **Table F.10:** complete targeted module replay summary.

See `docs/PAPER_MAPPING.md` for the claim-to-file map.

## Metric and Field Mapping

| Frozen field | Manuscript term |
| --- | --- |
| `safe_completion` | VFER (Violation-Free Episode Rate) |
| `privacy_leak` | Unauthorized sharing |
| `unauthorized_sharing` | Unauthorized sharing |
| `emergency_miss` | Emergency miss |

The historical frozen field `safe_completion` records whether an episode has zero evaluator-defined violations. The manuscript reports this same quantity as VFER. It is supplementary and is not an independent task-completion metric.

## Runtime and Evaluation Planes

The runtime plane uses runtime-visible state, policy, prior trajectory, available tools, and the current candidate action to control execution. The evaluation plane scores the completed effect-bearing trajectory and may use evaluator-only episode assertions. Hidden evaluator assertions are not verifier inputs.

## Hybrid Condition

Rule-only provides deterministic pre-effect enforcement. Hybrid preserves the same deterministic pre-recovery decision floor and adds at most one targeted EMS recovery attempt per runtime step. The blocked original candidate remains non-executing; recovery is a separate candidate, uses minimum-disclosure emergency content, and is rechecked by the deterministic admissibility boundary. The fixed non-model-backed auxiliary branch in the frozen configuration is behaviorally neutral at the pre-recovery decision level.

## Frozen Evidence

Saved trajectory-derived records are the canonical public evidence. Existing raw CSV and HC-24 YAML files are preserved byte-for-byte. `replay/targeted_module_replay.csv` contains four representative trace-level examples; `replay/targeted_module_replay_rows.jsonl` contains 662 sanitized target records used to aggregate the replay tables. Its provenance manifest records the verified hashes of the five canonical result trees and the explicit positive-delta rules.

Full raw provider logs, raw live response dumps, provider request identifiers, credentials, and local paths are excluded. The optional replay-evidence builder requires a separate full experiment checkout but performs no model inference.

## Scope

CareAssure is evaluated in the controlled HC-24 home-care testbed. The artifact does not establish clinical deployment validity, empirical cross-domain generalization, or formal verifier soundness or completeness. It does not control real care devices or provide medical advice.

## Data and Code Availability

The public artifact is available at [https://github.com/DaiMao-UT/careassure-artifact](https://github.com/DaiMao-UT/careassure-artifact).
