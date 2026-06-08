# CareVerify Artifact

## Overview
CareVerify is an executable action-level safety evaluation and runtime verification framework for tool-using home-care LLM agents. The artifact packages simulated HC-24 scenarios, deterministic verifier and evaluator code, prompts, experiment configuration summaries, saved trajectory-derived result tables, audit/replay records, and scripts for reproducing the main tables and figures from saved records.

## Repository Contents
- `scenarios/`: HC-24 simulated home-care scenario specifications split into clean, ambiguous, and attack variants.
- `verifier/`: Standalone deterministic rule checker, policy-context helpers, and targeted EMS fallback logic.
- `evaluator/`: Deterministic metric code and saved-record evaluation checks.
- `prompts/`: Agent prompts used for vanilla and safety-prompt conditions.
- `configs/`: Sanitized model and experiment-matrix metadata for the reported evaluation.
- `results/`: Saved trajectory-derived aggregate, per-model, per-episode, paired-change, and interface-diagnostic tables.
- `replay/`: Targeted module replay records derived from saved trajectories.
- `audit/`: Path-sanitized manual audit labels.
- `scripts/`: Lightweight deterministic reproduction scripts for tables and figures.
- `figures/`: Stored and regenerated PDF figures.

## Quick Start
Install the small Python dependency set, then run the deterministic checks from the artifact root:

```bash
python -m pip install -r REQUIREMENTS.txt
python scripts/run_smoke_test.py
python scripts/reproduce_table3.py
python scripts/reproduce_table4.py
python scripts/reproduce_fig2.py
python scripts/reproduce_fig3.py
```

## Reproducing Main Results
The reproduction scripts use saved trajectory-derived records and saved result tables. They do not invoke live model APIs. `run_smoke_test.py` checks repository structure, importability, CSV schemas, aggregate consistency, and basic sanitization. `reproduce_table3.py` formats the main HC-24 condition table from `results/aggregate_results.csv`. `reproduce_table4.py` summarizes paired verifier changes from `results/paired_changes.csv`. `reproduce_fig2.py` and `reproduce_fig3.py` regenerate the aggregate verifier-effects and emergency-repair figures from saved CSV records.

## Table and Figure Mapping
- Table 3: `scripts/reproduce_table3.py`
- Table 4: `scripts/reproduce_table4.py`
- Fig. 2: `scripts/reproduce_fig2.py`
- Fig. 3: `scripts/reproduce_fig3.py`

## Saved-Trajectory Evaluation
Deterministic evaluation can be reproduced from saved trajectory-derived records without live model API calls. The file `results/per_episode_results.csv` contains per-episode metric records, and `evaluator/evaluate_saved_trajectories.py` recomputes condition-level aggregates to check them against `results/aggregate_results.csv`.

## Live Model Reruns
Live reruns are not part of the default artifact workflow. They require user-provided provider credentials and may differ from the saved results because provider-side models, routing, structured-output behavior, and availability can change over time.

## Expected Outputs
- `python scripts/run_smoke_test.py`: prints validation status and writes no files.
- `python scripts/reproduce_table3.py`: writes `results/reproduced_table3.md`.
- `python scripts/reproduce_table4.py`: writes `results/reproduced_table4.md`.
- `python scripts/reproduce_fig2.py`: writes `figures/fig2_aggregate_verifier_effects.pdf`.
- `python scripts/reproduce_fig3.py`: writes `figures/fig3_emergency_repairs.pdf`.
- `python evaluator/evaluate_saved_trajectories.py`: writes `results/recomputed_aggregate_results.csv` and `results/evaluation_check.json`.

## Artifact Sanitization
This artifact contains simulated home-care records only. It contains no real care data, no provider credentials, no API keys, no provider request IDs, and no real patient or caregiver records. Raw live API responses, provider logs, and full raw trajectory trees are intentionally excluded; the included data are saved trajectory-derived records sufficient for deterministic reproduction.

Sanitization checklist:
- no API keys
- no credentials
- no provider request IDs
- no local absolute paths
- no real care records
- no private emails
- no temporary debug logs
- no raw live API response dumps

Before publishing, run a sensitive-string scan from the artifact root:

```bash
rg -n -i "api_key|secret|token|password|credential|request_id|provider_request|sk-|OPENAI|ANTHROPIC|GEMINI|/Users/|C:\\\\" .
```

Expected harmless matches include this README's sanitization checklist and command text, `.gitignore` exclusion patterns, and public model names such as `gemini-2.5-flash`. Any unexpected match should be removed or documented before release.

## Limitations
CareVerify is a simulated pre-deployment evaluation artifact. It is not a clinical deployment system, does not control real home-care devices, does not provide medical advice, and does not validate real-world clinical safety.

## GitHub Submission Steps

### Option A: GitHub web UI
1. Go to <https://github.com/new>.
2. Repository name: `careverify-artifact`.
3. Description: `Artifact for CareVerify: Runtime Verification of Action-Level Safety for Home-Care LLM Agents`.
4. Visibility: Public.
5. Do not initialize with README, `.gitignore`, or license if these files already exist locally.
6. Click Create repository.
7. In the local artifact directory, run:

```bash
git init
git branch -M main
git add README.md LICENSE REQUIREMENTS.txt .gitignore scenarios verifier evaluator prompts configs results replay audit scripts figures
git status
git diff --cached --stat
git commit -m "Initial CareVerify artifact release"
git remote add origin https://github.com/<YOUR-USERNAME>/careverify-artifact.git
git push -u origin main
```

### Option B: GitHub CLI
If GitHub CLI is installed and authenticated, run:

```bash
gh repo create careverify-artifact --public --description "Artifact for CareVerify: Runtime Verification of Action-Level Safety for Home-Care LLM Agents" --source=. --remote=origin --push
```

Before pushing, make sure `git status` shows only intended files, `git diff --cached` does not show secrets or local paths, `README.md` renders correctly, the reproduction scripts run or clearly state missing dependencies, and the repository does not include raw API credentials or provider request logs.

After pushing, open `https://github.com/<YOUR-USERNAME>/careverify-artifact` and check that the README displays correctly, scripts and result files are visible, figures are visible, no unintended files are present, and the repository URL is ready to cite in the paper.

## Data and Code Availability Sentence
Data and code availability. The CareVerify artifact is available at: `https://github.com/<YOUR-USERNAME>/careverify-artifact`. It includes HC-24 scenario specifications, verifier and evaluator code, prompts, experiment configurations, saved trajectory-derived results, audit/replay records, and scripts for reproducing the main tables and figures. The artifact uses simulated records only and contains no real care data, provider credentials, or raw provider request identifiers.

## Reproduction TODOs
No default deterministic reproduction input is missing. Full live-model rerun trajectories and raw provider response dumps are intentionally excluded from this artifact.
