# ML setup and reproducibility

TEMPO machine-learning code: synthetic clients, dataset generation, FSRS-6
training and evaluation. Method, results and decisions:
[FSRS training](../topics/fsrs-training/fsrs-training.md).

Use Python 3.12 or later in an isolated environment. The `train` extra installs
SciPy, pandas, torch and py-fsrs 6.3.2 with its optimizer; the `test` extra
installs the same and pytest. Torch computes the shared trainer's exact
gradients, on a CUDA GPU when one is available (`--device`). Py-fsrs supplies
the tests' reference formulas and the trainer's `--trainer pyfsrs` fit, not
the package's L-BFGS-B fit.

```bash
cd ml
python -m pip install -e ".[train,test]"
python -m pytest

# generate a synthetic dataset (reads backend/tempo_demo.sqlite), then fit FSRS-6 on it
python -m tempo_ml.simulator.generate --config configs/fsrs-memory.json --out data/<name>
python -m tempo_ml.fsrs.train --data data/<name> --out experiments/<date>-<name>/results/<arm> --seed 7 --arm pass --no-personalise
# the same split and outputs, fitted with py-fsrs's Optimizer (arm line, app clock)
python -m tempo_ml.fsrs.train --data data/<name> --out experiments/<date>-<name>/results/A1 --trainer pyfsrs

# score saved weights against the baselines, then compare two of them client by client
python -m tempo_ml.evaluate.score --data data/<name> --holdout data/<holdout> \
    --weights A1=experiments/<date>-<name>/results/A1/fsrs6_general_parameters.json \
    --out experiments/<date>-<name>/results/scores.json
python -m tempo_ml.evaluate.compare --scores experiments/<date>-<name>/results/scores.json \
    --a defaults --b A1 --resamples 2000 --seed <seed from PLAN.md>
```

- `tempo_ml/catalog.py`: reads the opening catalog from `backend/tempo_demo.sqlite`.
- `tempo_ml/pass_chance.py`: mistake limits `L(M)`, the pass chance `p_pass(R, M)` and the per-move target `R*(M)`.
- `tempo_ml/fsrs/`: the vectorised FSRS-6 model and input layout (`model.py`, numpy reference), its torch replay (`torch_model.py`) and the trainer (`train.py`, arms `line`, `pass`, `accuracy`, `true-recall`; `--trainer shared`, the L-BFGS-B fit, or `pyfsrs`, py-fsrs's `Optimizer` for arm `line`).
- `tempo_ml/simulator/`: virtual players. `clients.py` archetypes, per-player spread and the client; `memory/fsrs.py` the hidden FSRS-6 memory and `memory/state.py` its per-line state; `recall.py` per-move recall, retries and move times; `practice.py` repertoire, new lines and scheduling; `grading.py` the decided grading rule and the session record; `generate.py` writes a dataset.
- `tempo_ml/evaluate/`: `metrics.py` (log-loss, Brier, calibration, AUC, error against the true pass chance), `days.py` (error in days to a 90% pass chance), `score.py` (a dataset and its split, saved weights, the baselines and the gap closed, per-client log-loss) and `compare.py` (the paired bootstrap over clients).
- `configs/`: generator settings (FSRS hidden memory; the multiplicative configs were removed on 2026-11-16 and are retrievable at `b854419`). The published November 13 and 14 runs used different catalog groupings (91 and 82 families) and the earlier grading rule. Running a configuration against today's SQLite file is not, by itself, an exact historical reproduction; use each experiment's source pin, input identity and instructions.
- `experiments/<date>-<name>/`: one folder per run; `SUMMARY.md` is its record, scripts that belong only to it sit beside it. Experiments stay under `ml/experiments/`, next to the package that produces them (the owner's decision of 2026-11-26); the proposed refactor of their records and shared code is on the [lessons page](../topics/lessons/lessons.md#8-proposed-scope-of-the-experiments-refactor).
- `tests/`: `test_simulator.py`, `test_memory_models.py`, `test_trainers.py`, `test_metrics.py`, `test_score.py`, `test_compare.py`; `conftest.py` holds the tiny catalog and a tiny generated dataset (30 clients, 120 days) that the scoring and trainer tests share.
- `data/`: generated datasets, ignored by Git; each experiment's `dataset_MANIFEST.txt` says how to rebuild them.

## CLI contracts

Run from `ml/` after installation. `pyproject.toml` requires Python >=3.12
and NumPy >=1.26; `train` adds SciPy >=1.11, pandas >=2.1, torch >=2.4 and
fsrs[optimizer]==6.3.2; `test` adds the same and pytest >=8. There is no
packaged console-script entrypoint; invoke modules with `python -m`.

| Module | Required and optional arguments |
|---|---|
| `tempo_ml.simulator.generate` | Required `--out`; optional `--config`, `--seed`, `--clients-per-archetype`, `--horizon-days`, `--catalog` |
| `tempo_ml.fsrs.train` | Required `--data`, `--out`; optional `--seed` (7), `--trainer shared` or `pyfsrs` (default `shared`), `--arm line`, `pass`, `accuracy` or `true-recall` (default `line`), `--clock app` or `exact` (default `app`), `--device auto`, `cpu` or `cuda`, `--no-personalise` |
| `tempo_ml.evaluate.score` | Required `--data`, `--weights NAME=PATH …`; optional `--holdout`, `--seed` (7), `--clock app` or `exact` (default `app`), `--out` (default: print) |
| `tempo_ml.evaluate.compare` | Required `--scores FILE …`, `--a`, `--b`, `--resamples`, `--seed`; optional `--part` (`test`), `--level` (0.95), `--out` (default: print) |

Generator JSON must contain `GenerationConfig` fields; unknown keys are
rejected and lists become tuples. CLI seed, client count and horizon override
JSON. The default catalog path resolves from the source tree to
`backend/tempo_demo.sqlite`; source location matters. `--catalog` selects
another read-only SQLite catalog. Population, scheduling and memory settings
belong to [Synthetic Players](../topics/synthetic-clients/record.md#9-practice-policy-generation-and-demo-producer).

The trainer currently requires `sessions.csv`, `repertoires.csv` (line
lengths), `ground_truth.csv`, `clients.csv` and `manifest.json` for every arm. It is a
synthetic-experiment CLI, not a completed human-data fitting flow. Artifacts
and optimizer limits belong to [FSRS Training](../topics/fsrs-training/fsrs-training.md#artifacts-and-reproduction).
The `true-recall` arm is diagnostic; its weights must never replace the app's
`backend/fitted_global.csv`.

`--trainer pyfsrs` runs py-fsrs 6.3.2's `Optimizer` with its default settings
(Adam, learning rate 0.04, 5 epochs, batch 512, started at the FSRS-6
defaults) on the fit clients' sessions, on the CPU. Each session is a review
stamped at a fixed start plus its exact simulation day from
`ground_truth.csv`; py-fsrs counts whole elapsed days, as the app does. It
accepts only `--arm line` and `--clock app`, skips personalisation and writes
the shared trainer's files and keys; `trainer` in both files names the fit,
and `metrics.json` records the split. Py-fsrs returns its defaults unchanged
when the fit clients have fewer than 512 review-state reviews. On a tiny
dataset it gives the same weights and test scores as
`ml/experiments/2026-11-16-move-recall/train_pyfsrs.py` (checked on
2026-11-26).

`tempo_ml.evaluate.score` splits `--data` with the trainer's `split_clients`
and `--seed`, scores the test clients and, with `--holdout`, every client of a
second dataset; each dataset's horizon comes from its own `manifest.json`.
Beside each named weight set it scores three baselines on the same reviews:
`defaults` (FSRS-6 default parameters), `constant` (the fit clients' pass
rate) and `perfect` (each review's hidden true pass chance). It reports the
gap closed, `(defaults - x) / (defaults - perfect)` on log-loss, and each
set's per-client mean log-loss. A weight file's `recall_means` sets its link.

`tempo_ml.evaluate.compare` runs one paired bootstrap: the mean over clients
of the per-client log-loss difference `b - a`, clients resampled with
replacement. A **negative** difference favours `b`. Several `--scores` files
are pooled, each a group whose mean difference is reported separately. The
verdict rule stays in each experiment's `PLAN.md`. This is the statistic of
the 2026-11-16 experiment, not the review-weighted ratio of the 2026-11-14
one. Weights of the `pass`, `accuracy` and
`true-recall` arms describe per-move recall and need the app's per-line
scheduler ([move recall record, section 3.3](../topics/move-recall/move-recall.md#33-the-scheduler-targets-a-09-pass-chance)).

The independent demo producer runs from the repository root using the
backend environment in [project context](../PROJECT_CONTEXT.md#python-backend):

```powershell
python -m backend.synthetic_clients --output <demo-sessions.csv> --clients-per-profile 1 --sessions 12 --seed 42
```

Optional `--database <catalog.sqlite>` reads catalog lines;
`--one-line-per-family` requires that database. Counts must be positive,
input lines nonempty, output distinct from the database, and the output's
parent directory already present. Defaults use two built-in demo lines.
This CLI uses default FSRS scheduling without the runtime fitted weights
and exports no truth sidecars. [Synthetic Players](../topics/synthetic-clients/record.md#backend-demo-producer)
and [Review Dataset](../topics/review-dataset/record.md#5-generated-files-and-producer-boundaries)
explain its meaning and limits.

## Verification scope

The 2026-11-15 audit inspected metadata, both CLI parsers, every package
module, four configs and four ML test files at
`788e06039dd2869b23261dd80ea8fc49367ab33c`. It did not install dependencies,
execute these commands, generate data or rerun training/tests. Dated runs
retain their executed checks. The suite includes fitting and generator
tests; running it performs compute/data generation even though outputs go
to pytest temporary directories.


## Fresh dataset output directories

Use a fresh output directory for each independently identified generation,
especially when switching hidden-memory models. The generator overwrites its
normal files but does not clean unrelated or stale CSVs: an old
`memory_weights.csv` can remain after multiplicative generation, and all CSVs
present are hashed into the new manifest. This source-derived limitation is
explained in [Review Dataset](../topics/review-dataset/record.md#5-generated-files-and-producer-boundaries).
Preserve existing datasets and results; select a new output path instead of
removing saved data to satisfy this precondition. No historical contamination
is established by the source audit.
