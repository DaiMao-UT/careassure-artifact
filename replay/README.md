# Replay

Offline deterministic replay provides mechanism-attribution evidence from saved candidate actions; it is not an aggregate model-performance benchmark and requires no new model inference.

- `targeted_module_replay.csv` is the unchanged four-row representative trace export.
- `targeted_module_replay_rows.jsonl` contains 662 sanitized per-target replay comparisons used by Main Table 3 and Appendix Table F.10.
- `targeted_module_replay_manifest.json` records source-tree hashes, replay-code revision, sanitization scope, positive-delta rules, and derived module counts.

The public JSONL omits raw model outputs, provider records, request identifiers, credentials, local absolute paths, and private logs. `scripts/build_targeted_replay_evidence.py` can regenerate it when supplied with the complete frozen experiment source; ordinary table reproduction reads the committed JSONL directly.
