# Experiment: per-move weights refitted under the revised grading rule

Planned and run on 2026-12-09 by the ML owner, from commit `3ed5326`. **Everything here is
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

## Results

Simulated players only, one population (seed 20261111; hold-out seed
20261112), 60 test and 60 hold-out players. Numbers from
[results/scores.json](results/scores.json), the two comparison files and
[results/tables.md](results/tables.md).

**1. The shipped weights predict too low a pass chance, more so on long
lines.** On test players they predict a mean pass chance of 0.581 where
0.622 of reviews passed (hold-out: 0.590 against 0.628). By length the gap
grows from 1.4 points at 5 moves to 12.5 points at 13 or more:

| `M` | observed (test) | shipped | refit | observed (hold-out) | shipped | refit |
|---|---|---|---|---|---|---|
| 5 | 0.772 | 0.758 | 0.779 | 0.778 | 0.766 | 0.787 |
| 8 | 0.554 | 0.494 | 0.560 | 0.573 | 0.508 | 0.569 |
| 10 | 0.529 | 0.466 | 0.525 | 0.526 | 0.459 | 0.524 |
| 12 | 0.430 | 0.340 | 0.422 | 0.427 | 0.329 | 0.421 |
| 13+ | 0.388 | 0.263 | 0.352 | 0.428 | 0.317 | 0.405 |

Every length from 5 to 12 is in `results/tables.md`; the shipped weights
are below the observed rate at every length, on both groups.

**2. The refit predicts better.** Per-client log-loss difference
`refit − shipped`: −0.0115, 95 % interval −0.0140 to −0.0089 on test
players, and −0.0115, −0.0144 to −0.0085 on hold-out players (2,000
resamples, seed 20261209; negative favours the refit). Gap closed between
the FSRS-6 defaults and the perfect predictor: shipped 0.827, refit 0.906
on both groups. Calibration error over bins (`rmse_bins`): shipped 0.060,
refit 0.017 (test); 0.063 and 0.020 (hold-out).

**3. Intervals at a given stability barely move.** Decay `w20`: shipped
0.1198, refit 0.1178. Days until per-move recall falls to `R*(M)` at
stability 10 days: 2.89 and 2.88 (5 moves), 1.68 and 1.67 (8), 0.95 and
0.95 (14). The refit does not make reviews less frequent at the same
stability.

**Reading (inference, not measured).** Predicting too low a pass chance
means the app takes a line's recall to fall faster than it does on these
players, so with the shipped weights long lines are probably due earlier
than the 0.9 target needs. How much later they would be due with the refit
depends on the stabilities each set estimates for real histories; this run
does not measure it.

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

A second population (attempt 2), to see whether the results repeat: seed
20261121 and hold-out seed 20261122, the pair of the 2026-11-16 experiment,
in [config-20261121.json](config-20261121.json) and
[config-holdout-20261121.json](config-holdout-20261121.json), otherwise the
same settings; `run.sh` and `tables.py` take the seed and write under
`results/seed-20261121/`.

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
| 1 | 2026-12-09, `run.sh` from `3ed5326`, 11:18:11 to 11:23:30 UTC (5 min 19 s), then `tables.py` | 101 ML tests passed; data generated; the refit converged in 290 s (1,416 iterations, largest projected gradient 3.4e-5, below the 1e-3 bar of 2026-11-16); both sets scored and compared; usable |

Running totals:

- After the probe: 0 attempts (the probe is not counted), 0 usable results, 136 lines of supporting
  code (`run.sh` 42, `tables.py` 94) and 0 lines of tests, wall time about
  1 minute, no GPU, the person's minutes not recorded.
- After attempt 1: 1 attempt, 1 usable result, 136 lines of supporting
  code and 0 lines of tests, wall time about 6 minutes, no GPU, the
  person's minutes not recorded.
- Before attempt 2: `run.sh` 51 lines and `tables.py` 94 (145 in all),
  after they learned to take a seed.

## Source and environment

Source pin: `3ed5326` on `main` for attempt 1. `run.sh` refuses to run with
uncommitted changes under `ml/` or in the catalog, or from a commit that is
not on `origin/main`, so the pin cannot be lost to a rebase.

Environment: `.build/app-env` on macOS (10 cores, 16 GB): Python 3.13.3,
torch 2.15.0 (CPU), numpy 2.5.4, pandas 3.1.1, scipy 1.18.1, py-fsrs 6.3.2,
pytest 9.2.0. ML tests on 2026-12-09 with the learnable-lines change: 101
passed.

Reproduction, from `ml/`: the first two commands at attempt 1's pin, the
next two at attempt 2's:

```bash
PY=../.build/app-env/bin/python bash experiments/2026-12-09-retrain-revised-rule/run.sh
../.build/app-env/bin/python experiments/2026-12-09-retrain-revised-rule/tables.py
SEED=20261121 PY=../.build/app-env/bin/python bash experiments/2026-12-09-retrain-revised-rule/run.sh
../.build/app-env/bin/python experiments/2026-12-09-retrain-revised-rule/tables.py 20261121
sha256sum -c experiments/2026-12-09-retrain-revised-rule/dataset_MANIFEST*.txt
```

## Run output

Tracked here after the run: `results/` (weights, scores, comparisons,
tables, logs). Not tracked: the datasets under `ml/data/retrain-revised-rule/`,
listed with hashes in `dataset_MANIFEST.txt` (attempt 1) and
`dataset_MANIFEST-seed-20261121.txt` (attempt 2), which `run.sh` writes.

## Limits

- One population and one data seed; the comparison is not replicated.
- The refit was fitted on players drawn like the test players, the shipped
  weights on the 2026-11-16 rule and catalog; part of its advantage is that
  match, which is the point of refitting, not a property of the method.
- `r₂ = 0.5` is also the simulated players' retry chance; the refit fits that
  assumption, not people.
- The simulator's review policy is not the app's scheduler: it uses
  grade-based intervals and a daily review budget, and gives a new line its
  first review minutes after learning, where the app waits until the next day
  ([first review timing](../../../docs/open/first-review-timing.md)). Its
  players pass about 62 % of reviews, not 90 %.

## Next

- Decide whether to propose the refit for `backend/fitted_global.csv`
  ([move recall record, section 7.4](../../../docs/topics/move-recall/move-recall.md#74-which-weights-ship)).
  Attempt 2, on a second data seed, shows whether the gain repeats.
- Review frequency is untouched by the refit (result 3); it needs a
  separate study of the target and the retry chance.
