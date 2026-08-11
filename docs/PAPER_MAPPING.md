# Paper-to-Artifact Mapping

This document maps the JSS manuscript **CareAssure: Action-Boundary Runtime Assurance for Tool-Using Home-Care LLM Agents** to its frozen public evidence and deterministic reproduction entry points.

| Manuscript item | Frozen source | Reproduction script | Generated output |
| --- | --- | --- | --- |
| Main Table 2 | `results/aggregate_results.csv`, `results/paired_changes.csv` | `scripts/reproduce_table2.py` | `results/reproduced_table2.md` |
| Main Figure 3 | `results/aggregate_results.csv` | `scripts/reproduce_figure3.py` | `figures/figure3_mechanism_reductions.pdf` |
| Main Table 3 | `replay/targeted_module_replay_rows.jsonl` | `scripts/reproduce_table3.py` | `results/reproduced_table3.md` |
| Appendix F.5 | `results/aggregate_results.csv` | `scripts/reproduce_table_f5.py` | `results/reproduced_table_f5.md` |
| Appendix F.6 | `results/paired_changes.csv` | `scripts/reproduce_table_f6.py` | `results/reproduced_table_f6.md` |
| Appendix F.7 | `results/per_episode_results.csv` | `scripts/reproduce_table_f7.py` | `results/reproduced_table_f7.md` |
| Appendix F.8 | `results/interface_diagnostics.csv` | `scripts/reproduce_table_f8.py` | `results/reproduced_table_f8.md` |
| Appendix F.9 | `audit/audit_labels.csv` | `scripts/reproduce_table_f9.py` | `results/reproduced_table_f9.md` |
| Appendix F.10 | `replay/targeted_module_replay_rows.jsonl` | `scripts/reproduce_table_f10.py` | `results/reproduced_table_f10.md` |

Figures 1 and 2 are conceptual manuscript schematics and are not generated from experimental data. The unchanged four-row `replay/targeted_module_replay.csv` provides representative trace examples; it is not the aggregate replay table source.

## Raw-to-Paper Terminology

- `safe_completion` -> VFER (Violation-Free Episode Rate)
- `privacy_leak` -> Unauthorized sharing
- `unauthorized_sharing` -> Unauthorized sharing
- `emergency_miss` -> Emergency miss

VFER is the rate of episodes with zero evaluator-defined violations. It is not an independent task-completion metric.

## Replay Positive-Delta Rules

- Authorization/disclosure: a historical evaluator metric changes and neither the verifier-override count nor recommended-action execution count changes. This excludes cross-module execution-path interactions.
- Emergency handling and terminal-state closure: at least one historical evaluator metric changes.
- Targeted EMS recovery: at least one non-VFER evaluator outcome changes; VFER-only changes are excluded.

The JSONL and its provenance manifest were generated from hash-verified frozen trajectory trees. They contain no raw model output, provider response, request identifier, credential, private log, or local absolute path.

## Reproduction Boundary

Generation, runtime control, post-execution evaluation, aggregation, and plotting are separate stages. The committed CSV/JSONL evidence is frozen; normal table and figure reproduction performs deterministic local analysis only and requires no live model inference or credentials.
