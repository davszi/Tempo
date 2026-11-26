# Capability map

`docs/site/site.toml` declares `tooling_roots = ["docs/site/checks/"]` since
2026-11-26, for the browser check below. Source inspection on 2026-11-15 found
no other dedicated reusable supporting-tooling tree: `backend/`
and `frontend/` implement the app, `ml/tempo_ml/` implements the domain's
simulator/trainer/evaluation, and scripts under dated experiment folders serve
their own runs. The shared documentation tools are supplied by `.docs-kit`.

Read [Name the need first](../.docs-kit/rules/engineering/code.md#name-the-need-first)
before adding supporting tooling. This inventory is not authorization to build
a new harness or move existing domain source.

## Capabilities

| Need | Code | State | Imported by |
|---|---|---|---|
| Check every slide face and the text size of one built page at 1600 and 390 px and capture its faces; run by hand against a loopback server with Node 22 and Playwright, which the project does not install | [`browser_checks.cjs`](site/checks/browser_checks.cjs) | exists | not scanned: no Python code |

## Seen but not built

| Need | Seen | Decision |
|---|---|---|
| Fit FSRS-6 with py-fsrs's `Optimizer` on the fit clients and score it like the package trainer | 2026-11-26 step-back review: two diverging copies, [`train_pyfsrs.py` (11-14)](../ml/experiments/2026-11-14-fsrs-memory/train_pyfsrs.py) and [(11-16)](../ml/experiments/2026-11-16-move-recall/train_pyfsrs.py), plus the removed `ml_1000bots/fit_global.py`; the 11-16 copy's first attempt failed on the package path | Open. Review recommends building once by extending `tempo_ml.fsrs.train` |
| Score saved weight sets on test and hold-out clients against baselines (defaults, constant, perfect predictor, gap closed) | 2026-11-26 step-back review: four scorers, [`holdout_benchmark.py`](../ml/experiments/2026-11-13-fsrs-synthetic-v2/holdout_benchmark.py), [`compare_v1.py`](../ml/experiments/2026-11-13-fsrs-synthetic-v2/compare_v1.py), [`score_all.py`](../ml/experiments/2026-11-14-fsrs-memory/score_all.py) and [`compare.py`](../ml/experiments/2026-11-16-move-recall/compare.py); `tempo_ml/evaluate/metrics.py` covers part | Open. Review recommends building once in `tempo_ml/evaluate/` with tests |
| Compare two weight sets per client with a paired bootstrap | 2026-11-26 step-back review: two different estimators under one name, [`score_all.py`](../ml/experiments/2026-11-14-fsrs-memory/score_all.py) (review-weighted ratio, 1,000 resamples) and [`compare.py`](../ml/experiments/2026-11-16-move-recall/compare.py) (mean of per-client differences, 2,000 resamples) | Open. Review recommends one named estimator in `tempo_ml/evaluate/`; verdict bars stay per experiment |
| Write a Markdown results table from a scores file | 2026-11-26 step-back review: [`benchmark_data.py`](../ml/experiments/2026-11-13-fsrs-synthetic-v2/benchmark_data.py), [`tables.py`](../ml/experiments/2026-11-14-fsrs-memory/tables.py), [`compare.py`](../ml/experiments/2026-11-16-move-recall/compare.py); `tables.py` prints its sign legend reversed | Open. Review recommends the minimum inside each experiment |
| Record a generated dataset's identity and check copies against it | 2026-11-26 step-back review: three hand-written `dataset_MANIFEST.txt` in three formats; the generator already writes `manifest.json` with SHA-256 | Open. Review recommends using what exists (`sha256sum` format from `manifest.json`, `sha256sum -c`) |
| Check that a run reproduces from its source pin | 2026-11-26 step-back review: done by hand in all three experiments, no script kept | Open. Review recommends recording the commands in the record; no tool yet |
| Copy a chosen fit into `backend/fitted_global.csv` | 2026-11-26 step-back review: once in scope (`fd3fe89`) | Open. Review recommends recording as seen once, building nothing |
| Run a batch of jobs on the university Slurm cluster and collect their output | 2026-11-16, [move-recall experiment](../ml/experiments/2026-11-16-move-recall/PLAN.md) | 2026-11-16, the person: build the minimum inside the experiment (`run.sbatch`); no shared tool |
