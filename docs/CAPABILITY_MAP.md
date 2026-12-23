# Capability map

`docs/site/site.toml` declares `tooling_roots = ["docs/site/checks/"]` since
2026-11-26, for the browser check below. Source inspection on 2026-11-15 found
no other dedicated reusable supporting-tooling tree: `backend/`
and `frontend/` implement the app, `ml/tempo_ml/` implements the domain's
simulator/trainer/evaluation, and scripts under dated experiment folders serve
their own runs. The shared documentation tools are supplied by `.docs-kit`.

The three `ml/tempo_ml/` rows were seen in the 2026-11-26 step-back review
([lessons page, section 3](topics/lessons/lessons.md#3-the-same-code-written-again))
and built that day on the owner's approval; finished experiments keep their
own copies. `ml/tempo_ml/` is domain source, not a tooling root. Its users
run with `ml/` on the path (`python -m` from `ml/`, `pytest`'s
`pythonpath`), which the Imported by scan does not resolve, so that column
shows only imports inside the package: new experiment scripts and
`ml/tests/test_score.py`, `test_compare.py` and `test_trainers.py` use them
too.

Read [Name the need first](../.docs-kit/rules/engineering/code.md#name-the-need-first)
before adding supporting tooling. This inventory is not authorization to build
a new harness or move existing domain source.

## Capabilities

| Need | Code | State | Imported by |
|---|---|---|---|
| Check every slide face and the text size of one built page at 1600 and 390 px and capture its faces; run by hand against a loopback server with Node 22 and Playwright, which the project does not install | [`browser_checks.cjs`](site/checks/browser_checks.cjs) | exists | not scanned: no Python code |
| Fit FSRS-6 with py-fsrs's `Optimizer` on the fit clients and score it like the package trainer | [`train.py`](../ml/tempo_ml/fsrs/train.py) (`--trainer pyfsrs`) | exists | `ml/tempo_ml/evaluate/score.py` |
| Score saved weight sets on test and hold-out clients against baselines (defaults, constant, perfect predictor, gap closed) | [`score.py`](../ml/tempo_ml/evaluate/score.py) | exists | no Python imports |
| Compare two weight sets per client with a paired bootstrap | [`compare.py`](../ml/tempo_ml/evaluate/compare.py) | exists | no Python imports |
| Run the synthetic players under the app's own scheduler and record daily load, overdue lines and readiness per player and day | [`app_load.py`](../ml/tempo_ml/simulator/app_load.py) | exists | no Python imports |
| Rebuild the opening catalog tables from a list of source lines under fixed, reviewable rules. Seen 2026-12-01 in the catalog redundancy analysis; on 2026-12-02 the owner chose a reusable tool "but don't implement it yet" ([proposal, section 6](open/catalog-rebuild.md#6-the-import-tool)) | [`catalog_build.py`](../backend/catalog_build.py), settings in [`catalog_rules.py`](../backend/catalog_rules.py); built 2026-12-08 at the owner's request; since 2026-12-23 it reads the whole opening list by default | exists | `backend/catalog_switch.py`, `backend/practice_controller.py`, `backend/tests/test_catalog_build.py`, `backend/tests/test_catalog_switch.py`, `backend/tests/test_hosting.py`, `docs/topics/catalog-data/catalog_figures.py`, `docs/topics/catalog-data/evidence/unfiltered-source/compare.py`, `docs/topics/catalog-data/evidence/unfiltered-source/findings.py`, `docs/topics/catalog-data/rule_figures.py` |

## Seen but not built

| Need | Seen | Decision |
|---|---|---|
| Write a Markdown results table from a scores file | 2026-11-26 step-back review: [`benchmark_data.py`](../ml/experiments/2026-11-13-fsrs-synthetic-v2/benchmark_data.py), [`tables.py`](../ml/experiments/2026-11-14-fsrs-memory/tables.py), [`compare.py`](../ml/experiments/2026-11-16-move-recall/compare.py); `tables.py` prints its sign legend reversed | 2026-11-26, the owner: build the minimum inside each experiment; no shared writer |
| Record a generated dataset's identity and check copies against it | 2026-11-26 step-back review: three hand-written `dataset_MANIFEST.txt` in three formats; the generator already writes `manifest.json` with SHA-256 | 2026-11-26, the owner: use what exists, no tool: `dataset_MANIFEST.txt` in `sha256sum` format from `manifest.json`, checked with `sha256sum -c` ([Dataset manifests](development/ml.md#dataset-manifests)) |
| Check that a run reproduces from its source pin | 2026-11-26 step-back review: done by hand in all three experiments, no script kept | 2026-11-26, the owner: record the reproduction commands in each experiment's record; no tool ([New experiments](development/ml.md#new-experiments)) |
| Copy a chosen fit into `backend/fitted_global.csv` | 2026-11-26 step-back review: once in scope (`fd3fe89`); again 2026-12-12, the refit of the [2026-12-09 experiment](../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md), copied by Krunal in `d64931c` and checked equal | 2026-11-26, the owner: seen once; build nothing. Not revisited after the second copy |
| Run the synthetic players under the app's own scheduler and record daily load and readiness | 2026-12-10, [review-load experiment](../ml/experiments/2026-12-10-review-load/2026-12-10-review-load.md): built before this entry as `ml/tempo_ml/simulator/app_load.py` (400 lines, 17 tests in `ml/tests/test_app_load.py`), a second practice policy next to `practice.py` | 2026-12-10, the owner: keep it in the package; it is now a row above |
| Run a batch of jobs on the university Slurm cluster and collect their output | 2026-11-16, [move-recall experiment](../ml/experiments/2026-11-16-move-recall/PLAN.md) | 2026-11-16, the person: build the minimum inside the experiment (`run.sbatch`); no shared tool. Unchanged on 2026-11-26 |
