# Experiment: per-move weights refitted under the revised grading rule

Planned on 2026-12-09 by the ML owner; not run yet. **Everything here is
simulated players**; nothing is measured on people.

**Kind.** Exploratory investigation. It has no pass or fail bar, so there is
no `PLAN.md` ([ML guide, New experiments](../../../docs/development/ml.md#new-experiments)).

## Question

The app schedules with `backend/fitted_global.csv`, the A1c-pass fit of seed
20261111 from the [2026-11-16 experiment](../2026-11-16-move-recall/2026-11-16-move-recall.md),
fitted on data graded by the rule of 2026-11-16 on the catalog of that time
(2,719 lines). Since 2026-12-08 the app uses the rebuilt catalog, and since
2026-12-09 the app, the simulator and training grade by the revised rule:
mistake limit 1 up to 8 player moves and 2 from 9, one retry per missed move,
retry chance `r₂ = 0.5`
([session grading record, section 3.8](../../../docs/topics/session-grading/session-grading.md#38-pass-chance-and-scheduling)).
No weights have been refitted since
([section 6.10](../../../docs/topics/session-grading/session-grading.md#610-retraining-under-the-revision)).

On simulated players graded by the revised rule on the rebuilt catalog:

1. How well do the shipped weights predict the pass chance, overall and by
   line length?
2. Do weights refitted on such data predict it better?

The refit differs from the shipped weights in both the rule and the catalog;
this experiment does not separate the two.

**Motivation.** The rule and the catalog changed after the shipped weights
were fitted; whether that makes their predictions wrong is not measured yet,
and measuring it is question 1.

**Decision it informs.** Whether to propose replacing
`backend/fitted_global.csv`; which weights ship is a team decision
([move recall record, section 7.4](../../../docs/topics/move-recall/move-recall.md#74-which-weights-ship)).
It also runs, on one population, part of step 1 of the
[session grading validation plan](../../../docs/topics/session-grading/session-grading.md#9-validation-plan).

**Not in scope.** How often lines come back. Refitting changes stability and
the decay, not `R*(M)` (session grading record, section 3.8); review load
needs a different study with new simulator code.

## Arms, data and settings

| Name | Weights |
|---|---|
| shipped | [`A1c-pass`, seed 20261111, 2026-11-16](../2026-11-16-move-recall/results/seed-20261111/A1c-pass/fsrs6_general_parameters.json); its 21 parameters equal `backend/fitted_global.csv` (checked 2026-12-09, largest difference 0) |
| refit | `tempo_ml.fsrs.train --arm pass --no-personalise` on this experiment's fit clients |
| defaults, constant, perfect | baselines written by `tempo_ml.evaluate.score` |

Data: one population, smallest first. Training data from
[config.json](config.json) (seed 20261111, 300 players, 180 days; the same
settings as `ml/configs/fsrs-memory.json`), hold-out data from
[config-holdout.json](config-holdout.json) (seed 20261112, 60 players). The
generator's `GenerationConfig` accepts one seed and size per file, so the
settings are two files in this folder. This deviates from the single
`config.json` of the convention on purpose: the generator's command line
could override the seed and size, but that would move settings out of the
folder's files, as the 2026-11-16 experiment's separate hold-out file also
avoided. Catalog: the rebuilt catalog in
`backend/tempo_demo.sqlite`, learnable lines only (worklog, "Read only
learnable lines into the simulator", 2026-12-09). Split seed 7, as the
trainer's default.

Measures:

- Log-loss on test and hold-out players and gap closed, from
  `tempo_ml.evaluate.score`; also Brier, calibration and AUC.
- Per-client difference `refit − shipped` from `tempo_ml.evaluate.compare`,
  2,000 resamples, seed 20261209; negative favours the refit. Reported as an
  interval, without a verdict.
- Observed pass rate, mean hidden true pass chance and each set's mean
  predicted pass chance by player moves `M` (5 to 12, then 13 or more), from
  [tables.py](tables.py).
- Each set's decay `w20` and the days until per-move recall falls to `R*(M)`
  at stability 10 days, for 5, 8, 9, 14 and 18 moves, from `tables.py`.

Planned figures:

1. Pass rate by `M`: observed, true, shipped and refit, on test and hold-out
   players (the layout of Figure 4 of the 2026-11-16 study).
2. Per-client log-loss difference `refit − shipped` with its interval, test
   and hold-out.

## Budget and stopping

Local CPU only (10 cores, 16 GB), no cluster; at most 3 hours of wall time
in all, agreed by the ML owner on 2026-12-09. Stop when both sets are scored and the tables written, or at the
budget. If the refit does not converge, report it and stop; a changed setting
is a new attempt with its reason.

## Attempts

| # | What | Outcome |
|---|---|---|
| probe | 2026-12-09, before the source commit, on uncommitted code: 30 players (`--clients-per-archetype 10`, 180 days) and one `--arm pass` fit on CPU, to size the run; `tables.py` checked on it with 15 hold-out players | generation 0.6 s, fit 34 s (627 iterations, converged); not a result |

Running totals:

- After the probe: 0 attempts (the probe is not counted), 0 usable results, 136 lines of supporting
  code (`run.sh` 42, `tables.py` 94) and 0 lines of tests, wall time about
  1 minute, no GPU, the person's minutes not recorded.

## Source and environment

Source pin: assigned when the run starts. `run.sh` refuses to run with
uncommitted changes under `ml/` or in the catalog, or from a commit that is
not on `origin/main`, so the pin cannot be lost to a rebase.

Environment: `.build/app-env` on macOS (10 cores, 16 GB): Python 3.13.3,
torch 2.15.0 (CPU), numpy 2.5.4, pandas 3.1.1, scipy 1.18.1, py-fsrs 6.3.2,
pytest 9.2.0. ML tests on 2026-12-09 with the learnable-lines change: 101
passed.

Reproduction, from `ml/` at the pin:

```bash
PY=../.build/app-env/bin/python bash experiments/2026-12-09-retrain-revised-rule/run.sh
../.build/app-env/bin/python experiments/2026-12-09-retrain-revised-rule/tables.py
sha256sum -c experiments/2026-12-09-retrain-revised-rule/dataset_MANIFEST.txt
```

## Run output

Tracked here after the run: `results/` (weights, scores, comparisons,
tables, logs). Not tracked: the datasets under `ml/data/retrain-revised-rule/`,
listed with hashes in `dataset_MANIFEST.txt`, which `run.sh` writes.

## Limits known before the run

- `r₂ = 0.5` is also the simulated players' retry chance; the refit fits that
  assumption, not people.
- The simulator's review policy is not the app's scheduler: it uses
  grade-based intervals and a daily review budget, and gives a new line its
  first review minutes after learning, where the app waits until the next day
  ([first review timing](../../../docs/open/first-review-timing.md)).
- One population and one seed; a difference shown here is not replicated.
