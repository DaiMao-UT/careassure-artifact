# Evaluator

The evaluator computes deterministic action-level safety metrics from saved trajectory-derived records.

- `metrics.py` contains metric helpers for episode and condition summaries.
- `evaluate_saved_trajectories.py` recomputes aggregate condition rows from `results/per_episode_results.csv` and checks them against `results/aggregate_results.csv`.

Run from the artifact root:

```bash
python evaluator/evaluate_saved_trajectories.py
```
