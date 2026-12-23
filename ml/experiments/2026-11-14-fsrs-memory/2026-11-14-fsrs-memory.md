# Experiment: FSRS-6 on clients whose hidden memory is FSRS-6 (arms A1, A1c, B1)

Arms A1, A1c and B1 of the [retraining plan](https://github.com/davszi/Tempo/blob/788e06039dd2869b23261dd80ea8fc49367ab33c/docs/topics/fsrs-training/retraining-plan.md),
run on the package simulator of `ml/tempo_ml/` with the new FSRS-6 hidden
memory model (`simulator/memory/fsrs.py`). Everything else (clients, sides,
repertoires, per-move recall with retries, grading, practice policy, split,
trainer, metrics) is the code and configuration of arms A2 and B2
([2026-11-13-fsrs-synthetic-v2](../2026-11-13-fsrs-synthetic-v2/2026-11-13-fsrs-synthetic-v2.md)),
so the two experiments differ in the hidden memory model. Topic record:
[FSRS training](../../../docs/topics/fsrs-training/fsrs-training.md).

## Corrections

Correction notes added after the run. Results, logs, scripts and
`results/tables.md` are unchanged.

- **2026-11-26: the source pin is `ea3d01d`.** Where this record says
  "this experiment's landing commit" ([Inputs](#inputs-code-and-environment),
  [Reproduction](#reproduction)), it means commit `ea3d01d`
  (`ea3d01d7743dac5f513d853e1ef5c0d451e3b105`, 2026-11-14, "Add FSRS-6
  hidden memory to the simulator and remove ml_1000bots"), the commit that
  added this record (`git log --follow --diff-filter=A` on it). It is
  reachable from `main`.
- **2026-11-26: the sign legend of `results/tables.md` is reversed.**
  [`tables.py`](tables.py) line 27 prints "positive = the second-named
  weights are better" above each paired table, four times in
  `results/tables.md` (one per client set and clock). The computation says
  the opposite: [`score_all.py`](score_all.py) keys each comparison
  `f"{b} vs {x}"` and calls `paired(cards, truth, W[x], W[b])` (line 81),
  and `paired` returns the log-loss of its first weight set minus that of
  its second. A positive gain therefore means the **first-named** weights
  are better. Example, test clients, exact clock: "A1 vs default +0.1171",
  while A1's log-loss 0.7135 is lower, so better, than the defaults'
  0.8307. Read every paired table of `results/tables.md` that way; the
  numbers are right and only the legend is wrong. This record's statements
  use the correct sign: B1 against A1c, −0.0008, means B1 is worse.

## Protocol

**Questions.** (1) When the clients' memory follows FSRS-6 itself, does a
global FSRS-6 fit on pass/fail beat the defaults, and by how much of the gap
to a perfect predictor? (2) Does training on the hidden true chance of a
clean session (B1) add anything over pass/fail (A1c), with the same trainer?
(3) Does the official py-fsrs optimizer (A1) differ from the shared trainer
(A1c)?

**Kind.** Exploratory investigation; no pass/fail bar. The arms, split,
metrics and trainer settings were fixed by the retraining plan and the A2/B2
run before this run; the clock comparison in the results was added after A1
was first scored (see [attempts](#attempts-and-changes)).

**Decision it informs.** Whether the pass/fail target that real players can
supply is enough, and which trainer the app should use.

**Arms.** Same data and split; all start at the FSRS-6 defaults.

| Arm | Trainer | Target | Loss | Output |
|---|---|---|---|---|
| A1 | py-fsrs 6.3.2 `Optimizer`, default settings (Adam, lr 0.04, 5 epochs, batch 512) | pass (grade > 1) | log-loss | `results/pyfsrs/` |
| A1c | `tempo_ml.fsrs.train` (L-BFGS-B within the FSRS-6 bounds, finite differences, `maxiter=300`, default tolerances) | pass (grade > 1) | log-loss | `results/binary/` |
| B1 | as A1c | `p_clean` from `ground_truth.csv`, fit clients only | MSE | `results/true-recall/` |

B1 is a diagnostic: real players have no `p_clean`. A1c and B1 use exactly
the settings of A2 and B2, including scipy's default stopping tolerances.

**Baselines.** FSRS-6 default weights; a constant equal to the fit clients'
pass rate; a perfect predictor that outputs the hidden `p_clean`.

**Evaluation.** 60 test clients (split by archetype, seed 7) and 60 new
hold-out clients (seed 20261112), scored with `tempo_ml.evaluate.metrics.score`
on tested reviews at least one day after the previous session: log-loss,
Brier, RMSE(bins), AUC, RMSE and MAE against `p_clean`, and the days metric.
Paired 95% intervals: 1,000 resamples of whole clients (`score_all.py`).
Elapsed time is the exact `t_days` (the clock of the shared trainer and of
A2/B2); the same metrics with calendar days are reported beside them.

**Budget and stopping.** One run of each arm; about 10 minutes on one machine.

## Inputs, code and environment

- Opening catalog: `backend/tempo_demo.sqlite` as maintained by the team
  ([opening catalog structure](../../../docs/topics/catalog-data/catalog-data.md)),
  as of commit `825e9d8`: 82 families, 2,719 lines, content sha256
  `da5fc96c…` (full value in [`dataset_MANIFEST.txt`](dataset_MANIFEST.txt)).
- Configs: `ml/configs/fsrs-memory.json` and `fsrs-memory-holdout.json`, the
  multiplicative configs plus `"memory": "fsrs"`.
- Data (git-ignored, `ml/data/fsrs-memory/`; hashes and regeneration in
  [`dataset_MANIFEST.txt`](dataset_MANIFEST.txt)):
  - `train/`: 300 clients, 283,149 sessions, 216,271 tested reviews; fit 210
    clients (149,972 reviews), validation 30 (unused), test 60 (44,560).
  - `holdout/`: 60 clients, 58,480 sessions, 44,484 tested reviews.
  - `clients.csv` and `repertoires.csv` are byte-identical to those of the
    multiplicative configs on the same catalog: the clients' traits, sides and
    lines are the same; only the hidden memory differs.
- FSRS-6 memory: each client's 21 weights are the FSRS-6 defaults with
  log-normal noise (sd 0.15) on w0–w16, w17–w19 at the defaults, w0–w3
  sorted, w20 set to the client's decay C, clipped to the FSRS-6 bounds,
  drawn from their own random stream. Stability and difficulty follow the
  graded FSRS-6 update; after a lapse the stability stays at least 1 day,
  as in the multiplicative model.
- Source: this experiment's landing commit, `ea3d01d` (named on 2026-11-26,
  see [Corrections](#corrections)). Checked before landing: a clean
  checkout of `825e9d8` with exactly these changes regenerated both datasets
  byte for byte and reproduced the three weight files and `scores.json`
  exactly. The multiplicative model is unchanged by it: with
  `configs/multiplicative-memory*.json` the generator writes the same eight
  CSV files, byte for byte, before and after the change.
- Scripts here: `train_pyfsrs.py` (arm A1), `score_all.py` (every score and
  interval), `tables.py` (writes `results/tables.md`).
- Environment: Python 3.13.3, numpy 2.5.4, pandas 3.1.1, scipy 1.18.1,
  fsrs 6.3.2, torch 2.15.0, macOS 15.5, Apple M4.

## Results

Full tables, both clocks and both client sets: [`results/tables.md`](results/tables.md);
raw values: `results/scores.json`, `results/*/metrics.json`.

**Test clients, exact clock** (observed pass rate 38.4%):

| Weights | Log-loss | RMSE(bins) pp | AUC | RMSE vs truth pp | Mean predicted | Gap closed |
|---|---:|---:|---:|---:|---:|---:|
| Constant | 0.6661 | 0.7 | 0.500 | 20.1 | 39.1% | |
| FSRS-6 defaults | 0.8307 | 29.9 | 0.669 | 32.5 | 67.7% | 0% |
| A1 | 0.7135 | 18.1 | 0.618 | 24.7 | 54.8% | 46% |
| A1c | 0.6084 | 2.3 | 0.692 | 12.2 | 38.9% | 86% |
| B1 | 0.6091 | 2.5 | 0.691 | 12.3 | 39.2% | 86% |
| Perfect (`p_clean`) | 0.5735 | | | 0 | | 100% |

Gap closed = (defaults − arm) / (defaults − perfect), in log-loss. Hold-out
clients agree: defaults 0.8330, A1 0.7254, A1c 0.6101, B1 0.6107.

1. **Training fixes a large overestimate.** The defaults predict 67.7%
   where 38.4% of reviews pass, and score worse than the constant. A1c and B1
   predict within 1 pp of the observed rate and close 86% of the gap.
2. **The true-chance target adds nothing.** B1 against A1c: −0.0008 log-loss
   (95% interval −0.0012 to −0.0004) on test clients, −0.0006 on hold-out
   clients. B1 is slightly worse, not better.
3. **A1 trails only because of the clock.** py-fsrs counts whole calendar
   days. Scored on calendar days, A1 reaches 0.6127 and A1c 0.6117 (A1c − A1
   gain +0.0010, interval −0.0006 to +0.0028); on hold-out clients A1 is
   ahead (0.6133 vs 0.6145). The trainer does not matter; the clock used
   for training and for scheduling must be the same.
4. **Days.** Trained weights call about 89% of reviews early (defaults 49%).
   On lines whose true time to a 90% pass chance is 30 days or more, the
   median error is −21.0 days for A1c, −10.8 for B1 and −18.0 for A1; the
   defaults are 236 days late there.

**Fitted decay C** (w20): A1 0.499, A1c 0.591, B1 0.563; the clients' true
median 0.500, the default 0.154.

**Optimizer.** A1c stopped at the 300-iteration limit without converging
(412 s); B1 converged after 242 iterations (322 s); A1 took 219 s including
data preparation.

## Attempts and changes

- A1 was first scored only on exact time (0.7135) and looked far worse than
  A1c. Because py-fsrs trains on calendar days, every arm was then also
  scored on calendar days (`score_all.py`); both clocks are reported.
- Before this run, the same question was explored in the separate
  1,000-client simulator `ml/ml_1000bots/` (removed on 2026-11-14; its last
  committed state is at `825e9d8`). That simulator decided recall once per
  line. Its exploratory variants, none committed:
  - per-move recall alone: lines locked up (6% pass, 92% relearning
    sessions) because a lapse could drive the FSRS stability to 0.01 days;
    a 1-day lapse floor, as in the multiplicative model, removed this;
  - a re-implementation of the A2/B2 practice policy with FSRS memory:
    37% pass, A1c and B1 gap closed 85–86%, B1 no better than A1c; rerun on
    a second machine, A1 was identical while A1c and B1 reached different
    weights with log-loss within 0.0003;
  - the same policy with recall once per line: 92% pass, and no arm beat
    the defaults (the defaults were within 0.003 log-loss of perfect).
  That re-implementation drew opening families by popularity, unlike the
  package, so it is superseded by this run, which uses the package itself.
  Its code and outputs are not kept in the repository.

## Caveats

- The hidden memory is FSRS-6 for each move, so FSRS-6 is correctly specified
  per move but not per line: a line passes with probability R^M.
- A1c did not converge within 300 iterations, and A2 stopped early in its
  own run; stricter tolerances might change A1c and A2 slightly.
- One run per arm. In the earlier exploration, rerunning A1c and B1 on a
  second machine moved their log-loss by up to 0.0003, so smaller
  differences between arms are not meaningful.
- Synthetic clients only. Which memory model resembles real players is
  open.
- The A2/B2 record states its own catalog version; compare the two memory
  models with that in mind.

## Reproduction

From this experiment's landing commit, `ea3d01d` (see
[Corrections](#corrections)), in `ml/` with `pip install -e ".[train,test]"`,
`fsrs[optimizer]==6.3.2` and `torch==2.15.0`:

```bash
python -m tempo_ml.simulator.generate --config configs/fsrs-memory.json --out data/fsrs-memory/train
python -m tempo_ml.simulator.generate --config configs/fsrs-memory-holdout.json --out data/fsrs-memory/holdout
E=experiments/2026-11-14-fsrs-memory
python -m tempo_ml.fsrs.train --data data/fsrs-memory/train --out $E/results/binary --seed 7 --target pass --no-personalise
python -m tempo_ml.fsrs.train --data data/fsrs-memory/train --out $E/results/true-recall --seed 7 --target true --no-personalise
python $E/train_pyfsrs.py --data data/fsrs-memory/train --out $E/results/pyfsrs --seed 7
python $E/score_all.py --train data/fsrs-memory/train --holdout data/fsrs-memory/holdout --results $E/results
python $E/tables.py $E/results
```

## Page figures and number sources

Added on 2026-11-26. This section holds what the study page
`study-fsrs-memory.html` states beyond the sections above, with the source
of every number. It was moved here from the study record
`docs/topics/study-fsrs-memory/study-fsrs-memory.md`, deleted on that day
(last version at `ee92f03`), so that this experiment has one record.
Nothing was rerun for it: numbers are copied from the retained files in
`results/`, and the few derived values are labelled as arithmetic or
inference. Citations name the section of this record, the table and row of
`results/tables.md` (headed by client set and clock), or the key of
`results/scores.json`. [FSRS training](../../../docs/topics/fsrs-training/fsrs-training.md#fsrs-memory-arms-a1-a1c-and-b1)
owns fitting, metrics and the scoped conclusions;
[Synthetic Players](../../../docs/topics/synthetic-clients/record.md#7-offline-simulator-and-hidden-memory)
owns the hidden memory model.

### Setup details

| Fact | Value | Source |
|---|---|---|
| Clients in the training dataset | 300 (100 per archetype), 180 days, seed 20261111 | [`dataset_MANIFEST.txt`](dataset_MANIFEST.txt), `[train]`; [Inputs](#inputs-code-and-environment) |
| Observed pass rate, hold-out clients | 37.7% | `results/tables.md`, hold-out clients, exact clock, column Observed |
| Constant baseline | 39.07% (`base_rate` 0.3907), shown as 39.1% | `results/scores.json`, `base_rate`; `results/tables.md`, test clients, exact clock, row Constant |
| Bootstrap seed of the paired intervals | 0 | `score_all.py`, function `paired`, `seed=0` |
| Archetypes' decay C | 0.65, 0.50 and 0.35 | [Synthetic Players record, section 4](../../../docs/topics/synthetic-clients/record.md#4-benchmark-archetypes-stage-1-demo-profiles) |
| FSRS-6 bound on the decay w20 | 0.1 to 0.8 | `LOWER_BOUNDS` and `UPPER_BOUNDS`, last entry, in `ml/tempo_ml/fsrs/model.py` at `ea3d01d` |

**Pass.** Under the grading rule of the time a pass meant a review without
mistakes (grade > 1), and the hidden true chance of a clean session is
`p_clean` = R^M, where M is the line's number of moves
([training approaches, section 8](../../../docs/topics/move-recall/approaches.md#8-compared-with-the-2026-11-13-arms-a2-and-b2);
[Protocol](#protocol), arms table).

**Clock each arm trains on.** A1: whole calendar days (`train_pyfsrs.py`,
module docstring, and its `review_logs`). A1c and B1: the exact elapsed
time `t_days` (`score_all.py`, module docstring).

### Prediction results beyond the headline table

**Perfect predictor.** Its log-loss 0.5735 is stated only in
[Results](#results); it is not in `results/tables.md` or
`results/scores.json`. Arithmetic check: (0.8307 − 0.6084) /
(0.8307 − 0.5735) = 0.864, which matches the 86% stated for A1c.

**Hold-out clients, exact clock** (`results/tables.md`, hold-out clients,
exact clock): log-loss constant 0.6629 (defaults, A1, A1c and B1 are in
[Results](#results)). Mean predicted: constant 39.1%, defaults 67.1%, A1
55.4%, A1c 38.5%, B1 38.8%, observed 37.7%. Calibration RMSE (bins): 30.0,
19.5, 2.6 and 2.8 pp for defaults, A1, A1c and B1.

### Paired gains

Paired log-loss gains as computed by `score_all.py` (`results/scores.json`,
`sets.<clients>.<clock>.paired`; also `results/tables.md`, paired table of
each client set and clock). A positive gain favours the first-named
weights (`score_all.py`, function `paired` and its call); the legend
printed in `results/tables.md` says the opposite (see
[Corrections](#corrections)).

B1 against A1c, row `B1 vs A1c` (negative: B1 is worse):

| Clients, clock | Gain | 95% interval |
|---|---:|---:|
| Test, exact | −0.0008 | −0.0012 to −0.0004 |
| Hold-out, exact | −0.0006 | −0.0010 to −0.0002 |
| Test, calendar | −0.0004 | −0.0008 to −0.0000 |
| Hold-out, calendar | −0.0001 | −0.0005 to +0.0002 |

For scale, A1c against the defaults on test clients, exact clock (row
`A1c vs default`): +0.2223 (+0.2099 to +0.2348).

A1c against A1, row `A1c vs A1` (positive: A1c is better):

| Clients, clock | Gain | 95% interval |
|---|---:|---:|
| Test, exact | +0.1052 | +0.0921 to +0.1188 |
| Test, calendar | +0.0010 | −0.0006 to +0.0028 |
| Hold-out, calendar | −0.0012 | −0.0027 to +0.0005 |

### Clock convention

py-fsrs counts elapsed time in whole calendar days between review
timestamps. `train_pyfsrs.review_logs` stamps each session at midnight of
`floor(simulation day)` (`train_pyfsrs.py`, module docstring and
`review_logs`). The shared trainer and the exact-clock scoring use the exact
elapsed time `t_days`. The two clocks differ for same-day and overnight
gaps. Calendar scoring replaces elapsed values with differences of floored
days but keeps the exact-clock review set, so both clocks score the same
reviews
([FSRS training record](../../../docs/topics/fsrs-training/fsrs-training.md#clock-presentation-and-uncertainty-limits)).

Note of 2026-12-23: py-fsrs itself counts whole elapsed days, the full
24-hour periods between two timestamps
([FSRS memory record, section 7](../../../docs/topics/fsrs-memory/fsrs-memory.md#7-elapsed-time-whole-and-fractional-days)).
They are calendar days in this run only because the script stamps every
session at midnight. No result changes.

Illustration (arithmetic of `floor`, not data): a session on day 2.2 and the
next on day 2.7 are 0.5 days apart on the exact clock and 0 days apart on
the calendar clock; a session on day 3.9 and the next on day 4.1 are 0.2
days apart exactly and 1 day apart on the calendar.

Log-loss, test clients (`results/tables.md`, test clients, exact clock and
calendar clock):

| Weights | Exact clock | Calendar clock |
|---|---:|---:|
| FSRS-6 defaults | 0.8307 | 0.9003 |
| A1 | 0.7135 | 0.6127 |
| A1c | 0.6084 | 0.6117 |
| B1 | 0.6091 | 0.6121 |

Hold-out clients, calendar clock: A1 0.6133, A1c 0.6145, B1 0.6146,
defaults 0.9086 (`results/tables.md`, hold-out clients, calendar clock).

The FSRS training record scopes item 3 of [Results](#results): the
comparison did not establish a trainer advantage on the calendar-day clock,
and calendar scoring does not establish that the live app uses the same
clock for every scheduler operation
([conclusions](../../../docs/topics/fsrs-training/fsrs-training.md#fsrs-memory-arms-a1-a1c-and-b1),
[clock limits](../../../docs/topics/fsrs-training/fsrs-training.md#clock-presentation-and-uncertainty-limits)).

### Days to a 90% pass chance by band

Median of predicted minus true days, test clients, exact clock
(`results/tables.md`, test clients, exact clock, days table; negative = too
early). Session counts per band from `results/scores.json`,
`sets.test.exact.<weights>.days.bands.*.sessions`, the same for every
weight set: 57,800 sessions in all.

| Weights | All sessions | < 7 <span class="keep-case">d</span> | 7–30 <span class="keep-case">d</span> | ≥ 30 <span class="keep-case">d</span> | Share too early |
|---|---:|---:|---:|---:|---:|
| Sessions in band | 57,800 | 55,973 | 1,154 | 673 | |
| FSRS-6 defaults | +0.01 | −0.01 | +54.2 | +236.4 | 49.3% |
| A1 | −0.01 | −0.01 | −5.5 | −18.0 | 53.5% |
| A1c | −0.09 | −0.09 | −4.1 | −21.0 | 89.3% |
| B1 | −0.09 | −0.09 | −3.0 | −10.8 | 89.7% |

On the calendar clock A1's share too early is 90.3% (`results/tables.md`,
test clients, calendar clock, days table). [Results](#results) item 4
states "about 89%" for trained weights; on the exact clock that holds for
A1c and B1, not for A1. The days metric measures a curve crossing, not
reviews saved
([FSRS training record, days metric](../../../docs/topics/fsrs-training/fsrs-training.md#days-metric)).

### Fitted weights

Fitted decay C (w20, `results/scores.json`, `weights`): A1 0.499, A1c
0.591, B1 0.563; FSRS-6 default 0.154 (`weights.default`, w20 0.1542).

The clients' C is the decay of one move's recall; the fitted w20 is the
decay of one curve fitted to whole-line passes. Their closeness is therefore
not by itself recovery of the clients' memory (inference from the model
definitions; not analysed in the experiment).

All 21 weights (`results/scores.json`, `weights`, rounded to 3 decimals;
0.000 marks a value below 0.0005):

| Weight | Default | A1 | A1c | B1 |
|---|---:|---:|---:|---:|
| w0 (initial stability, Again) | 0.212 | 0.212 | 0.212 | 0.212 |
| w1 (initial stability, Hard) | 1.293 | 0.001 | 0.104 | 0.130 |
| w2 (initial stability, Good) | 2.307 | 0.001 | 0.251 | 0.234 |
| w3 (initial stability, Easy) | 8.296 | 2.614 | 6.509 | 10.091 |
| w4 | 6.413 | 3.867 | 4.560 | 6.993 |
| w5 | 0.833 | 0.676 | 0.808 | 0.972 |
| w6 | 3.019 | 3.548 | 2.983 | 3.243 |
| w7 | 0.001 | 0.001 | 0.001 | 0.001 |
| w8 (growth after success) | 1.872 | 0.632 | 0.831 | 0.000 |
| w9 | 0.167 | 0.000 | 0.169 | 0.062 |
| w10 | 0.796 | 0.317 | 0.315 | 0.808 |
| w11 (forget update) | 1.484 | 1.097 | 3.859 | 2.008 |
| w12 | 0.061 | 0.001 | 0.001 | 0.001 |
| w13 | 0.263 | 0.158 | 0.040 | 0.065 |
| w14 | 1.648 | 2.738 | 2.363 | 2.644 |
| w15 (Hard multiplier) | 0.601 | 1.000 | 1.000 | 1.000 |
| w16 (Easy multiplier) | 1.873 | 2.048 | 1.909 | 1.606 |
| w17 | 0.542 | 0.350 | 0.134 | 0.146 |
| w18 | 0.091 | 0.285 | 0.000 | 0.000 |
| w19 | 0.066 | 0.777 | 0.073 | 0.077 |
| w20 (decay C) | 0.154 | 0.499 | 0.591 | 0.563 |

w15's upper bound is 1.0 (`UPPER_BOUNDS`, 16th entry, in
`ml/tempo_ml/fsrs/model.py` at `ea3d01d`); all three fits end there. A1c
and B1 reach test log-loss 0.6084 and 0.6091 with these different weight
vectors. The clients' own weights are in the git-ignored
`memory_weights.csv` ([`dataset_MANIFEST.txt`](dataset_MANIFEST.txt)); no
retained file compares fitted weights with them, so weight recovery was not
measured. That different weight vectors give nearly the same log-loss
suggests the data do not determine every weight (inference; not analysed in
the experiment).

Optimizer sources: `results/binary.log` and `results/true-recall.log` for
A1c and B1; A1's 219 s is `results/pyfsrs/metrics.json`, `seconds_fit`
219.2.

### Limits added by the study page

- The hidden memory uses the same model family as the fit, per move. This
  is the most favourable setting for fitting, so the gains are a best case,
  not an expectation for real players (inference from the setup). It is not
  identical: a line passes with probability R^M, stability has a 1-day
  lapse floor and is updated with the whole session's grade, and each
  client has its own weights while each arm returns one global set. The
  fitted model at the run's commit applies the FSRS-6 forget update after a
  lapse with a stability minimum of 0.001 days, not 1 day
  (`STABILITY_MIN` and `next_stability` in `ml/tempo_ml/fsrs/model.py` at
  `ea3d01d`).
- The exploratory observations under [Attempts and changes](#attempts-and-changes)
  are not reproducible from retained artifacts
  ([FSRS training record, historical evidence gaps](../../../docs/topics/fsrs-training/fsrs-training.md#historical-evidence-gaps)).
  They explain why the run uses a 1-day lapse floor and per-move recall;
  they are not evidence for the run's results. The calendar-day scoring
  was a change after the first result, not part of the fixed protocol.
- The 2026-11-13 study used 91 families and this one 82, so the two
  studies are not a controlled comparison of the hidden memory alone
  ([FSRS training record](../../../docs/topics/fsrs-training/fsrs-training.md#historical-evidence-gaps)).
- Trained weights describe synthetic clients and must not ship as
  real-player weights.

### What came next

- The line-level mismatch (R^M falls faster on longer lines, so one FSRS
  curve cannot fit all line lengths) led to the decision that FSRS recall
  means one move
  ([move recall record, section 3.2](../../../docs/topics/move-recall/move-recall.md#32-fsrs-recall-means-one-move))
  and to the 2026-11-16 experiment comparing line-level and per-move FSRS
  under the decided grading rule
  ([2026-11-16-move-recall](../2026-11-16-move-recall/2026-11-16-move-recall.md)).
  Its page is `study-move-recall.html`.
- FSRS memory became the only hidden memory model on 2026-11-16
  ([move recall record, section 3.1](../../../docs/topics/move-recall/move-recall.md#31-fsrs-memory-is-the-only-hidden-memory-model)).
- Which weights the app ships remains open
  ([FSRS training record, open choices](../../../docs/topics/fsrs-training/fsrs-training.md#open-research-and-implementation-choices)).
  The project direction is on `direction.html`.

### Page figures

The page `docs/topics/study-fsrs-memory/index.md` is generated.
`build_page.py` in that folder holds the page text and writes `index.md`;
`figures.py` draws the inline SVG figures and slide-face drawings from
values copied out of this record; `page.css` holds their shared styles.
Regenerate from the repository root with
`python docs/topics/study-fsrs-memory/build_page.py`; `--check` exits with
an error when `index.md` differs from the generator's output. Each plotted
value is a number from this record. Axis ranges, the day-ruler illustration
and the 21 equal ticks on the setup face (a count, not values) are
presentation choices, not data.

| Page figure | Values drawn | Source in this record |
|---|---|---|
| Gap to a perfect predictor (chapter `question`) | exact-clock test log-loss of defaults, constant, A1, A1c, B1, perfect; gap closed 46%, 86% | [Results](#results) |
| Study design flow (chapter `setup`) | client, session and review counts; noise sd 0.15; arms | [Inputs](#inputs-code-and-environment), [Setup details](#setup-details) |
| Mean predicted pass chance (chapter `overestimate`) | mean predicted, observed 38.4%, calibration RMSE, RMSE vs truth | [Results](#results), [Prediction results beyond the headline table](#prediction-results-beyond-the-headline-table) |
| Paired B1 − A1c intervals (chapter `target`) | four gains and intervals; A1c vs defaults +0.2223 | [Paired gains](#paired-gains) |
| Clock illustration and slope chart (chapter `clock`) | floor illustration; exact and calendar log-loss | [Clock convention](#clock-convention) |
| Days error by band (chapter `days`) | band medians, session counts, share too early | [Days to a 90% pass chance by band](#days-to-a-90-pass-chance-by-band) |
| Decay C line and weight table (chapter `weights`) | fitted and true C, selected weights | [Fitted weights](#fitted-weights) |
| Attempts timeline (chapter `attempts`) | 6%, 92%, 0.01 days, 37%, 85–86%, 0.0003, 0.003, 0.7135 | [Attempts and changes](#attempts-and-changes) |
| Hidden versus fitted model (chapter `limits`) | R^M, 1-day floor, 21 weights, sd 0.15 | [Inputs](#inputs-code-and-environment), [Limits added by the study page](#limits-added-by-the-study-page) |
