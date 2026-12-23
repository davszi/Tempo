# Experiment: line-level versus per-move FSRS under the decided grading rule

Protocol, fixed before the run: [PLAN.md](PLAN.md). Decisions behind it:
[move recall record](../../../docs/topics/move-recall/move-recall.md) and
[training approaches](../../../docs/topics/move-recall/approaches.md).
Run on 2026-11-16; this record written on 2026-11-17.

**Kind.** Investigation; Q1–Q3 confirmatory with the bar in PLAN.md, the
rest exploratory. **Everything here is simulated players**; nothing is
measured on people.

## Results

Test clients of the three populations (seeds 20261111, 20261121, 20261131),
22,851 scored reviews, 92.7% passed; hold-out: 180 new clients, 22,703
reviews. Log-loss of the predicted pass chance, lower is better, mean over
the seeds ([results/tables.md](results/tables.md),
[results/scores.json](results/scores.json)):

| Arm | Test | Hold-out | RMSE vs hidden pass chance | AUC | Median abs. days error |
|---|---|---|---|---|---|
| Untrained (FSRS-6 defaults) | 0.2123 | 0.2202 | 0.0773 | 0.832 | 6.42 |
| A1, py-fsrs, line | 0.2033 | 0.2115 | 0.0642 | 0.836 | 8.47 |
| A1c, line | 0.2029 | 0.2112 | 0.0628 | 0.835 | 11.48 |
| A1c-pass, per move | 0.1902 | 0.1980 | 0.0415 | 0.868 | 5.53 |
| A1c-acc, per move | 0.1900 | 0.1982 | 0.0417 | 0.868 | 5.75 |
| A1c-R, per move, hidden truth (reference) | 0.1898 | 0.1982 | 0.0405 | 0.868 | 6.05 |
| Perfect (hidden pass chance) | 0.1848 | 0.1910 | 0 | 0.878 | — |

**Verdicts (bar of PLAN.md).**

| Question | Comparison | Change in test log-loss (b − a) | 95 % interval | Per seed | Verdict |
|---|---|---|---|---|---|
| Q1 meaning of R | A1c → A1c-pass | −0.0121 | [−0.0143, −0.0099] | −0.0129, −0.0125, −0.0107 | established |
| Q2 training target | A1c-pass → A1c-acc | −0.0002 | [−0.0004, +0.0001] | −0.0003, −0.0003, +0.0000 | no difference shown |
| Q2, first 60 days only | A1c-pass → A1c-acc | −0.0000 | [−0.0004, +0.0003] | +0.0003, −0.0006, +0.0001 | no difference shown |
| Q3 trainer | A1 → A1c | −0.0003 | [−0.0006, −0.0000] | −0.0003, −0.0007, +0.0001 | inconclusive |

What they establish, on these simulated players:

1. **Per-move recall predicts the pass outcome better than line-level
   recall** (Q1), in all three populations and on hold-out. Against the
   perfect predictor, the line-level arms close 33–34 % of the gap from the
   defaults and the per-move arms 80–81 % (hold-out 30–31 % and 75–76 %). The
   rest is player variation: every simulated player has its own 21 weights,
   and one shared set cannot match them all.
2. **The two per-move targets are equivalent here** (Q2), also with a third
   of the history. The expectation recorded in
   [training approaches, section 6](../../../docs/topics/move-recall/approaches.md#6-expectations-and-how-they-are-tested),
   that the accuracy target would fit better and more so with less data, was
   not borne out.
3. **Trainer:** a difference of 0.0003 whose sign changes between seeds;
   inconclusive by the bar and small in any case.

**By line length** (test clients, all seeds; [tables.md](results/tables.md)):
the line-level model predicts one pass rate for every length (A1c: 81 % on
3-move lines, 94–96 % on 4–5), while the observed rate jumps where one more
mistake is allowed (73 % at 3 moves, 98 % at 4). The per-move arms follow
the observed rate (A1c-pass 72 % and 98 %).

**Timing.** Median absolute error of the days until the pass chance falls
to 0.9: per-move arms 5.5–5.8 days, A1 8.5, A1c 11.5, the untrained defaults
6.4. Training a line-level model lowers its log-loss but worsens its timing;
the per-move arms improve both. Median signed error: A1c-pass +0.25 days,
A1c +3.4.

**Gap closed on the planned scale.** PLAN.md defined the gap against A1c-R.
On that scale A1c-pass reaches 98.4 % on test and 100.8 % on hold-out:
A1c-R is trained on the hidden per-move recall, not on the pass outcome, so
it is not a ceiling. The record and the explainer page therefore also use
the perfect predictor; both scales are in [tables.md](results/tables.md).

## Arms, data and settings

As in PLAN.md: FSRS-6 hidden memory, the decided grading rule, the current
catalog (2,719 lines), app clock, split by archetype (seed 7), start at the
FSRS-6 defaults, personalisation skipped. 300 clients per population over
180 days; hold-out 60 per population; reduced data = the first 60 days,
checked to be a per-client prefix of the full data. Datasets, their hashes
and how to regenerate them: [dataset_MANIFEST.txt](dataset_MANIFEST.txt).

All 21 shared-trainer fits converged (`CONVERGENCE: RELATIVE REDUCTION OF F <= FACTR*EPSMCH`;
107–1,041 iterations; largest projected gradient 5.9e-4, below the 1e-3 bar;
17–322 s each on the A100). A1 took 147–156 s per seed on CPU.

## Attempts

| # | What | Outcome |
|---|---|---|
| 1 | Slurm job 39789 (`run.sbatch`, one A100 80GB, 8 CPUs, 32 GB, cloud-206), 47 min 12 s | 85 package tests passed on the node; 9 datasets generated; 21 shared-trainer fits converged. **A1 failed** (`ModuleNotFoundError: No module named 'tempo_ml'`: the script runs as a file and the package was not installed); the closing comparison failed the same way, so the job ended FAILED (exit 1) |
| 2 | Job 39793, CPU, A1 with `PYTHONPATH` set, 3 s | **Failed:** py-fsrs's Optimizer needs its `optimizer` extra (`tqdm` was missing on the cluster). The A1 logs of attempts 1–2 were overwritten by attempt 3; the failure lines survive in `results/logs/slurm-39793-A1.out` and in this record |
| 3 | `tqdm==4.70.1` installed (the local version); job 39797, CPU, 2 min 40 s | A1 succeeded for all seeds |
| 4 | Job 39800, CPU, `compare.py` version 1, 8 s | Succeeded; output kept unchanged in `results/compare-v1-cluster/` |
| 5 | Local (macOS), 2026-11-16 | Results and data copied back; 45 dataset hashes matched; all scores recomputed from the saved weights matched the cluster within 6e-17; seed 20261111 train regenerated byte for byte |
| 6 | Local, 2026-11-17, after merging `7ef4fe7` | The merge replaced the simulator's grading function with the identical rule of `52e9535`; all nine datasets regenerated byte for byte with the merged code |
| 7 | Local, 2026-11-17, `compare.py` version 2 | Adds the perfect predictor, both gap scales and pass rate by line length; the 2,208 numbers version 1 wrote agree within 2e-11 (cluster and macOS floating point). Version 2 output is `results/scores.json` and `results/tables.md` |

Running totals (supporting code: `run.sbatch` plus the three one-line
`--wrap` commands of jobs 39793, 39797 and 39800; counted with `wc -l`;
the experiment's own scripts `compare.py` and `train_pyfsrs.py` are not
supporting code):

- Total after attempt 1: 1 attempt, 0 usable results (A1 and the comparison missing), 69 lines of supporting code and 0 lines of tests, the person's minutes not recorded.
- Total after attempt 2: 2 attempts, 0 usable results, 71 lines of supporting code and 0 lines of tests, the person's minutes not recorded.
- Total after attempt 3: 3 attempts, 1 usable result (all fits), 72 lines of supporting code and 0 lines of tests, the person's minutes not recorded.
- Total after attempt 4: 4 attempts, 2 usable results, 73 lines of supporting code and 0 lines of tests, the person's minutes not recorded.

**Correction note, 2026-11-26: attempts 5 to 7 have no running totals.**
The list above stops at attempt 4 of 7. What this record states about
attempts 5 to 7, from the table above, without new numbers:

- Attempt 5 (local, macOS, 2026-11-16): a check, not a new result. 45
  dataset hashes matched, scores recomputed from the saved weights matched
  the cluster within 6e-17, and seed 20261111 train regenerated byte for
  byte.
- Attempt 6 (local, 2026-11-17, after merging `7ef4fe7`): a check, not a
  new result. All nine datasets regenerated byte for byte with the merged
  code.
- Attempt 7 (local, 2026-11-17): `compare.py` version 2 wrote
  `results/scores.json` and `results/tables.md`, the output the
  [Results](#results) cite; the 2,208 numbers of version 1 agree within
  2e-11.
- Not recorded for attempts 5 to 7: their wall time, the commands or
  scripts used for the checks of attempts 5 and 6 (none was kept), the
  lines of supporting code and of tests, and the person's minutes. They
  ran no cluster job, so the resource totals under
  [Source and environment](#source-and-environment) cover the cluster
  attempts only.

Changed settings during the run, with reasons: `PYTHONPATH` added to
`run.sbatch` (attempt 1); `fsrs[optimizer]` declared in `ml/pyproject.toml`
and `tqdm` installed on the cluster (attempt 2); `compare.py` extended after
the run (attempt 7), not changing any planned number.

## Source and environment

The run started from commit `b854419` plus the uncommitted change in
[code.diff](code.diff) (new files included), which is the code these
results come from. That change lands in the repository after merging
`7ef4fe7`, where the simulator's grading function is the app team's
identical implementation (`calculate_session_grade`, `52e9535`); attempt 6
shows the merged code produces the same data, and the trainer and scorer
are unchanged by the merge.

Cluster: TU Clausthal Slurm, partition `batch`; Python 3.13.3 (uv), numpy
2.5.4, pandas 3.1.1, scipy 1.18.1, torch 2.15.0+cu132 (CUDA 13.2, driver
580.196.07), fsrs 6.3.2, tqdm 4.70.1, pytest 9.2.0. Local checks: the same
versions on macOS. Resource use: one A100 for 47 min 12 s (0.8 of the agreed
3 A100-hours) plus 2 min 51 s of CPU-only jobs.

Reproduction, from `ml/` with that environment:

```bash
sbatch experiments/2026-11-16-move-recall/run.sbatch            # or run its commands by hand
python experiments/2026-11-16-move-recall/compare.py --data data/move-recall \
    --results experiments/2026-11-16-move-recall/results --out experiments/2026-11-16-move-recall/results
```

`run.sbatch` exports `PYTHONPATH`, so A1 and the comparison run inside the
job; attempts 2–4 show the separate commands that were actually used.

## Run output

Tracked here: `results/` (per seed and arm `fsrs6_general_parameters.json`
and `metrics.json`, the comparison outputs of both versions, and all logs).
Not tracked: the datasets (17 MB), listed with hashes in
[dataset_MANIFEST.txt](dataset_MANIFEST.txt). **Open: whether they stay
outside Git is the person's decision, asked on 2026-11-17 and not yet
answered;** until then this experiment is not complete.

Cluster copies owned by this run, not yet cleaned up (deletion needs the
person's approval): `~/tempo-move-recall/` on cloud-201 (3.1 GB, mostly the
Python environment, plus the datasets and results).

## Limits

- Simulated players only. Moves are recalled independently by construction,
  so `p_pass` is exact here; whether real players' mistakes cluster, and
  which per-move target then suits them, is open
  ([move recall record, section 7.3](../../../docs/topics/move-recall/move-recall.md#73-checking-the-binomial-assumption-on-real-reviews)).
- One shared set of weights per arm; personalisation was not run.
- The app schedules on line-level recall; the per-move weights need the
  per-length scheduler before they could ship (move recall record, section 3.3).
- Days results use the pass-chance definition of 2026-11-16 and are not
  comparable with the 2026-11-13 and 2026-11-14 experiments.
- The A1 logs of the failed attempts were overwritten (attempt 2).

## Next

The team decision on which weights ship (move recall record, section 7.4)
and the app's per-length scheduler. This is the third finished experiment
(2026-11-13, 2026-11-14, 2026-11-16): the kit's step-back review across
experiments is due, pending the person's go-ahead.

Update: that review ran on 2026-11-26, on the owner's request
([capability map](../../../docs/CAPABILITY_MAP.md#seen-but-not-built)).

## Page figures and number sources

Added on 2026-11-26. This section holds what the study page
`study-move-recall.html` states beyond the sections above, with the source
of every number. It was moved here from the study record
`docs/topics/study-move-recall/study-move-recall.md`, deleted on that day
(last version at `ee92f03`), so that this experiment has one record.
Nothing was rerun for it. Citations name a section of this record or of
[PLAN.md](PLAN.md), a table and row of [`results/tables.md`](results/tables.md)
(its tables have captions but no headings), or a key of a result file. The
concepts the study uses, per-move recall `R`, the mistake limit `L(M)` and
the pass chance `p_pass(R, M)`, are owned by the
[move recall record](../../../docs/topics/move-recall/move-recall.md#2-terms);
the grading rule by the
[session grading record](../../../docs/topics/session-grading/session-grading.md).

### Question and kinds of result

**Arc question** ([PLAN.md, Question and motivation](PLAN.md#question-and-motivation)).
Under the decided grading rule, a review passes with at most `L(M)`
mistakes. Does an FSRS model whose recall means one move (per-move) predict
the pass outcome better than one whose recall means the whole line
(line-level), and which per-move training approach should be used?

The motivation is design arithmetic in the move recall record: one
line-level FSRS curve fitted to four line lengths at once misses the
new-rule pass chance by up to 0.136, while FSRS recall of one move followed
by `p_pass(R, M)` fits it with no error
([move recall record, section 3.2](../../../docs/topics/move-recall/move-recall.md#32-fsrs-recall-means-one-move)).
That is arithmetic under the binomial assumption, not a measurement.

**Confirmatory questions** (PLAN.md, Question and motivation), with
comparisons, metric and bar fixed before any result:

| Question | Comparison (a → b) | Asks |
|---|---|---|
| Q1, meaning of R | A1c → A1c-pass | Does a per-move model predict the pass outcome better than the line-level model, everything else equal? |
| Q2, training target | A1c-pass → A1c-acc | Does the accuracy target predict better than pass/fail through `p_pass`? Also with only the first 60 days of history. |
| Q3, trainer | A1 → A1c | Do the official py-fsrs Optimizer and the shared trainer differ when both use the app clock? |

**Exploratory** (same section of PLAN.md): per-archetype results, the days
metric, move-recall error, the A1c-R reference, personalisation. The pass
rate by line length and the perfect-predictor gap scale were added after
the run by `compare.py` version 2 ([Attempts](#attempts), row 7); they are
exploratory too.

**Metric and bar** ([PLAN.md, Metrics and analysis](PLAN.md#metrics-and-analysis)):
log-loss of the predicted pass chance against pass/fail on the test
players' tested reviews; lower is better. Per test player, the mean
log-loss difference between the two arms over that player's reviews. A
difference is **established** when (a) the 95 % interval of a paired
bootstrap over players (2,000 resamples, test players of all three
populations pooled) excludes 0, and (b) the per-population differences have
the same sign in all three populations. (a) without (b) is
**inconclusive**; otherwise **no difference shown**. The bar is not changed
after results.

### Setup

**Arms** ([PLAN.md, Arms](PLAN.md#arms);
[move recall record, section 3.4](../../../docs/topics/move-recall/move-recall.md#34-training-arms)):

| Arm | Trainer | Trained on | R means | Predicted pass chance | Role |
|---|---|---|---|---|---|
| A1 | py-fsrs 6.3.2 Optimizer, defaults, CPU | pass/fail | the line | `R` | line-level baseline; the app's training path |
| A1c | shared trainer: L-BFGS-B, torch gradients, A100 | pass/fail | the line | `R` | line-level baseline on the shared trainer |
| A1c-pass | shared trainer | pass/fail through `p_pass(R, M)` | one move | `p_pass(R, M)` | per-move, approach 2 |
| A1c-acc | shared trainer | accuracy `(M − k)/M`, weighted by `M` | one move | `p_pass(R, M)` | per-move, approach 1 |
| A1c-R | shared trainer | hidden per-move recall, weighted by `M` | one move | `p_pass(R, M)` | simulator-only reference |

Shared to all arms (PLAN.md, Question and motivation and Arms): split by
archetype with seed 7 (fit 70 %, validation 10 %, test 20 %),
`maxiter = 2000`, `ftol = 1e-12`, `gtol = 1e-7`. "Trainer" in Q3 is a
package of differences, not one setting: optimizer, gradients, py-fsrs's
own state replay with learning steps, and py-fsrs's 64-review cap per card
(PLAN.md, Arms).

**Data** ([PLAN.md, Data](PLAN.md#data); [Arms, data and settings](#arms-data-and-settings)):

| Set | Seeds | Simulated players | Use |
|---|---|---|---|
| Train | 20261111, 20261121, 20261131 | 300 per population (100 per archetype), 180 days | fit / validation / test split |
| Hold-out | 20261112, 20261122, 20261132 | 60 new players per population, 180 days | second evaluation of each population's weights |
| Reduced | the train seeds | the same 300 players, first 60 days | Q2 with less history; scored on the full 180-day test players |

A1c-pass of seed 20261111 was fitted on 210 players and 25,798 reviews
([`results/seed-20261111/A1c-pass/fsrs6_general_parameters.json`](results/seed-20261111/A1c-pass/fsrs6_general_parameters.json),
`trained_on`). Fits: 3 populations × 5 arms + 3 × 3 reduced arms = 24
(PLAN.md, Data). The paired comparisons pool 180 test players
([`results/scores.json`](results/scores.json), `comparisons[].clients`).

### Gap closed per arm

Gap closed = `(defaults − arm) / (defaults − perfect)` in mean log-loss
(`results/tables.md`, table "Gap closed", columns vs perfect):

| Arm | Gap closed, test | Gap closed, hold-out |
|---|---|---|
| Untrained FSRS-6 defaults | 0 % by definition | 0 % by definition |
| A1 (line) | 32.7 % | 29.9 % |
| A1c (line) | 34.0 % | 30.9 % |
| A1c-pass (per move) | 80.4 % | 76.2 % |
| A1c-acc (per move) | 81.0 % | 75.4 % |
| A1c-R (per move, hidden truth) | 81.8 % | 75.6 % |
| Perfect predictor | 100 % by definition | 100 % by definition |

The planned scale, `(defaults − arm) / (defaults − A1c-R)` (PLAN.md,
Metrics and analysis), is in the same table, columns vs A1c-R; see
[Results](#results), Gap closed on the planned scale.

Reduced-data log-loss, test mean (`results/tables.md`, first table, rows
`(60 d)`): A1c 0.2036, A1c-pass 0.1905, A1c-acc 0.1905.

### Pass rate by line length

Test players of all populations; "moves" are the player's moves in the
line, 13 means 13 or more (`results/tables.md`, table "Pass rate by player
moves"; `L(M)` added from the decided rule):

| Moves | `L(M)` | Reviews | Observed | Hidden pass chance | Untrained | A1c | A1c-pass | A1c-acc |
|---|---|---|---|---|---|---|---|---|
| 3 | 0 | 2496 | 73.1 % | 72.9 % | 87.2 % | 81.2 % | 71.7 % | 71.9 % |
| 4 | 1 | 5654 | 98.0 % | 98.0 % | 94.8 % | 95.5 % | 97.9 % | 98.0 % |
| 5 | 1 | 4804 | 96.0 % | 95.9 % | 94.2 % | 94.3 % | 95.9 % | 96.1 % |
| 6 | 1 | 3990 | 92.8 % | 93.0 % | 93.2 % | 92.5 % | 92.9 % | 93.1 % |
| 7 | 1 | 2972 | 89.2 % | 89.5 % | 92.2 % | 90.7 % | 89.1 % | 89.4 % |
| 8 | 2 | 1032 | 99.0 % | 98.7 % | 94.8 % | 95.7 % | 98.7 % | 98.8 % |
| 9 | 2 | 782 | 98.7 % | 98.1 % | 94.8 % | 95.6 % | 98.1 % | 98.2 % |
| 10 | 2 | 544 | 96.7 % | 95.7 % | 93.9 % | 94.1 % | 96.3 % | 96.4 % |
| 11 | 2 | 289 | 93.1 % | 94.5 % | 93.1 % | 92.5 % | 94.1 % | 94.3 % |
| 12 | 2 | 186 | 92.5 % | 91.0 % | 91.8 % | 90.9 % | 90.6 % | 90.5 % |
| 13 | 3 | 102 | 99.0 % | 98.9 % | 95.0 % | 96.0 % | 99.0 % | 99.1 % |

`L(M)` is the mistake limit of the decided rule: 0 for up to 3 moves, 1 for
4–7, 2 for 8–12, 3 for 13 or more
([move recall record, section 2](../../../docs/topics/move-recall/move-recall.md#2-terms)).
The observed rate jumps up where one more mistake is allowed (at 4, 8 and
13 moves) and falls within each band as lines get longer. A1c-acc lies
within 0.3 percentage points of A1c-pass at every length (largest gap 0.3
at 7 moves, 89.4 % against 89.1 %; arithmetic on the table above).

### Timing per arm

Days until the hidden pass chance falls to 0.9, predicted minus true, test
players, mean over populations of the per-population median
(`results/tables.md`, first table, column "Median abs days error";
[Results](#results), Timing). Negative means the review would come too
early (`ml/tempo_ml/evaluate/days.py`, module docstring).

| Arm | Median absolute error (days) | Median signed error (days) |
|---|---|---|
| Untrained defaults | 6.42 | not quoted |
| A1 | 8.47 | not quoted |
| A1c | 11.48 | +3.4 |
| A1c-pass | 5.53 | +0.25 |
| A1c-acc | 5.75 | not quoted |
| A1c-R | 6.05 | not quoted |

The page rounds them as 11.5 and 5.5 days, as [Results](#results) does.
**Inference, not measured:** a line-level model has one decay for all
lengths, so a curve fitted to pass rates averaged over lengths places the
0.9 crossing badly for short and long lines (see the pass rate by line
length above).

### What shipped and the unresolved pairing

Checked on 2026-11-25 for the study page, and the weight comparison again
on 2026-11-26:

- `backend/fitted_global.csv` holds the A1c-pass fit of seed 20261111: its
  21 values equal the `parameters` of
  [`results/seed-20261111/A1c-pass/fsrs6_general_parameters.json`](results/seed-20261111/A1c-pass/fsrs6_general_parameters.json),
  whose header says `"recall_means": "one move"` (compared value by
  value). Commit `fd3fe89` (2026-11-17, "Use the per-move FSRS weights in
  the demo") made the change.
- The web app (`backend/web.py`, `--weights` default; `backend/hosting.py`)
  and the terminal demo load that file. `MLEngine` builds a py-fsrs
  `Scheduler` with those weights and the default desired retention
  (`backend/ml_engine.py`); py-fsrs's default is 0.9, and the app reports
  it as `target_recall`. So a line is due when the fitted recall falls to
  0.9, with no line length involved: the scheduler is still line-level
  ([project context, implementation snapshot](../../../docs/PROJECT_CONTEXT.md#implementation-snapshot-and-unresolved-differences)).
- The move recall record's invariant says per-move weights and the
  `R*(M)` scheduler ship together
  ([section 3.3](../../../docs/topics/move-recall/move-recall.md#33-the-scheduler-targets-a-09-pass-chance)).
  Design arithmetic there: per-move weights in the line-level scheduler
  would schedule 3-move lines at a pass chance of 0.729 and 14-move lines at
  0.956; the pass chance at per-move recall 0.9 is 0.886, 0.930 and 0.956 for
  6, 10 and 14 moves. These follow from `p_pass(0.9, M)` under the binomial
  assumption; they are not measured.
- The decided scheduler makes a line due at `R*(M)`: 0.9655, 0.9074, 0.8842
  and 0.8691 for 3, 6, 10 and 14 moves (same section). It is not
  implemented in the app
  ([move recall record, section 6](../../../docs/topics/move-recall/move-recall.md#6-implementation-targets)).
- Which weights ship is a team decision, together with the scheduler
  change; the experiment's input is "either per-move arm, not a line-level
  arm" ([section 7.4](../../../docs/topics/move-recall/move-recall.md#74-which-weights-ship)).
  The current pairing of per-move weights with the line-level scheduler is
  therefore an unresolved difference, not an accepted choice.

### Limits added by the study page

- Whether real players' mistakes cluster is open
  ([move recall record, section 4](../../../docs/topics/move-recall/move-recall.md#4-simulator-assumption)).
- The confirmatory comparisons pool the test players of three populations
  generated from one configuration with different seeds; the hold-out
  players repeat the evaluation, not the fit (PLAN.md, Data).
  **Inference:** agreement across populations shows the result is stable to
  resampling from that configuration, not that it holds for differently
  built players.
- The Q2 tie may not carry over to real players: the two per-move targets
  differ in how they react to clustered mistakes, accuracy keeping `R` as
  the mean move recall but overstating the pass chance, pass/fail keeping
  the pass chance calibrated but losing the per-move meaning of `R`
  ([training approaches, section 5](../../../docs/topics/move-recall/approaches.md#5-side-by-side)).

### Next, as the page states it

- The team decision on which weights ship, and the app's per-length
  scheduler (move recall record, sections 7.4 and 3.3).
- A check of the binomial assumption on real reviews, once the app records
  `M` and `k`
  ([move recall record, section 7.3](../../../docs/topics/move-recall/move-recall.md#73-checking-the-binomial-assumption-on-real-reviews)).
- The step-back review and the open dataset and cluster questions: [Next](#next)
  and [Run output](#run-output).

### Page figures

All figures and slide faces on the page are drawn in the page source
(`docs/topics/study-move-recall/index.md`, HTML and inline SVG); the page
source is their generator. Each draws only numbers of this record, at
linear scale. No script or template writes the page: each chart mark takes
its value from a CSS custom property in `index.md` (`--v`, `--a`, `--b`,
`--x`, `--y`), and the page's stylesheet `study-move-recall.css` places it
on a linear scale. To change a figure, edit those values and this record
together; there is nothing to regenerate.

| Page figure | Data in this record | Source |
|---|---|---|
| Gap closed per arm (chapter *The question and the answer*) | [Gap closed per arm](#gap-closed-per-arm) | `results/tables.md`, table "Gap closed" |
| The bar as a decision (chapter *Fixed before the run*) | [Question and kinds of result](#question-and-kinds-of-result) | PLAN.md, Metrics and analysis |
| Arms grid (chapter *Setup*) | [Setup](#setup) | PLAN.md, Arms |
| Interval plot of the verdicts (chapter *Verdicts*) | [Results](#results), verdicts | `results/tables.md`, verdict table |
| Pass rate by line length (chapter *By line length*) | [Pass rate by line length](#pass-rate-by-line-length) | `results/tables.md`, table "Pass rate by player moves" |
| Days error per arm (chapter *Timing*) | [Timing per arm](#timing-per-arm) | `results/tables.md`, first table |
| Pass chance at the due date (chapter *What shipped*) | [What shipped and the unresolved pairing](#what-shipped-and-the-unresolved-pairing) | move recall record, section 3.3 |
| Evidence matrix (chapter *Limits and next*) | [Limits](#limits), [Limits added by the study page](#limits-added-by-the-study-page), [Next](#next) | this record |
