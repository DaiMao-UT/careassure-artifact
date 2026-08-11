# Evaluator

The evaluator operates after execution on effect-bearing trajectories. This evaluation plane is separate from runtime control: evaluator-only assertions may score the completed trajectory but are not inputs to the runtime verifier.

- `metrics.py` contains deterministic episode and condition metric helpers.
- `evaluate_saved_trajectories.py` recomputes condition-level aggregates from `results/per_episode_results.csv` and compares them with the frozen aggregate table.

Run from the artifact root:

```bash
python evaluator/evaluate_saved_trajectories.py
```

The historical `safe_completion` field means zero evaluator-defined violations and is reported in the manuscript as VFER, not as independent task completion.
