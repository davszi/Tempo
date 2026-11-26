# Study record: fitting FSRS-6 when the hidden memory is FSRS-6 (2026-11-14)

## Scope

This record holds what the study page `study-fsrs-memory.html` states about
the 2026-11-14 experiment, with the retained source of every number. The
experiment record itself is
[`ml/experiments/2026-11-14-fsrs-memory/SUMMARY.md`](../../../ml/experiments/2026-11-14-fsrs-memory/SUMMARY.md)
(below: SUMMARY); its full tables are
[`results/tables.md`](../../../ml/experiments/2026-11-14-fsrs-memory/results/tables.md)
(below: tables.md) and its raw values `results/scores.json` and
`results/*/metrics.json`. The experiment record is historical and is not
edited. [FSRS training](../fsrs-training/fsrs-training.md#fsrs-memory-arms-a1-a1c-and-b1)
owns fitting, metrics and the scoped conclusions;
[Synthetic Players](../synthetic-clients/record.md#7-offline-simulator-and-hidden-memory)
owns the hidden memory model.

Status: one historical run, synthetic clients only. This record and its page
ran nothing: no generation, training or scoring. Numbers are copied from the
retained files; the few derived values are labelled as arithmetic.

Source pin of the experiment: commit `ea3d01d` (the landing commit SUMMARY
refers to; identified in the
[FSRS training record](../fsrs-training/fsrs-training.md#historical-evidence-gaps)).

## Question

SUMMARY, Protocol, lines 14–19, asks three questions:

1. When the clients' memory follows FSRS-6 itself, does a global FSRS-6 fit
   on pass/fail beat the defaults, and by how much of the gap to a perfect
   predictor?
2. Does training on the hidden true chance of a clean session (B1) add
   anything over pass/fail (A1c), with the same trainer?
3. Does the official py-fsrs optimizer (A1) differ from the shared trainer
   (A1c)?

Kind: exploratory, no pass/fail bar (SUMMARY lines 21–24). The calendar-day
comparison was added after A1 was first scored (same lines; see
[Attempts and changed settings](#attempts-and-changed-settings)). Decision it
informs: whether the pass/fail target that real players can supply is
enough, and which trainer the app should use (SUMMARY lines 26–27).

## Setup

| Fact | Value | Source |
|---|---|---|
| Clients in the training dataset | 300 (100 per archetype), 180 days, seed 20261111 | `dataset_MANIFEST.txt`, `[train]`; SUMMARY line 63 |
| Sessions / tested reviews | 283,149 / 216,271 | SUMMARY lines 63–64 |
| Fit clients | 210, 149,972 reviews | SUMMARY line 64 |
| Validation clients | 30, unused | SUMMARY line 64 |
| Test clients | 60, 44,560 tested reviews (split by archetype, seed 7) | SUMMARY lines 43, 64 |
| Hold-out clients | 60 new clients (seed 20261112), 58,480 sessions, 44,484 tested reviews | SUMMARY lines 44, 65 |
| Opening catalog | 82 families, 2,719 lines | SUMMARY lines 55–58 |
| Clients, sides and lines | byte-identical to the multiplicative configs on the same catalog; only hidden memory differs | SUMMARY lines 66–68 |
| Observed pass rate, test clients | 38.4% | SUMMARY line 91; tables.md line 9 |
| Observed pass rate, hold-out clients | 37.7% | tables.md line 67 |

**Hidden memory.** Each client's 21 weights are the FSRS-6 defaults with
log-normal noise (sd 0.15) on w0–w16; w17–w19 stay at the defaults, w0–w3
are sorted, w20 is the client's decay C, and all are clipped to the FSRS-6
bounds (SUMMARY lines 69–74). Stability and difficulty follow the graded
FSRS-6 update; after a lapse the stability stays at least 1 day (same
lines). Recall is decided per move; a line passes with probability R^M
(SUMMARY lines 152–153). The archetypes' decay C is 0.65, 0.50 and 0.35
([Synthetic Players record, section 4](../synthetic-clients/record.md#4-benchmark-archetypes-stage-1-demo-profiles));
the clients' true median is 0.500 (SUMMARY lines 121–122). The FSRS-6 bound
on decay is 0.1 to 0.8 (`ml/tempo_ml/fsrs/model.py` lines 50 and 54).

**Pass.** Under the grading rule of the time a pass meant a review without
mistakes (grade > 1), and the hidden true chance of a clean session is
`p_clean` = R^M ([training approaches](../move-recall/approaches.md), lines
175–188; SUMMARY lines 33–35).

**Arms** (SUMMARY lines 29–37). All start at the FSRS-6 defaults and fit on
the same 210 fit clients; each returns one global set of 21 weights.

| Arm | Trainer | Target | Loss | Clock it trains on |
|---|---|---|---|---|
| A1 | py-fsrs 6.3.2 `Optimizer`, default settings (Adam, lr 0.04, 5 epochs, batch 512) | pass/fail | log-loss | whole calendar days (`train_pyfsrs.py` lines 10–17) |
| A1c | `tempo_ml.fsrs.train`, L-BFGS-B within the FSRS-6 bounds, `maxiter=300` | pass/fail | log-loss | exact elapsed time `t_days` (`score_all.py` lines 6–9) |
| B1 | as A1c | hidden `p_clean`, fit clients only | MSE | exact elapsed time |

B1 is a diagnostic: real players have no `p_clean` (SUMMARY line 37).

**Baselines** (SUMMARY lines 40–41): the FSRS-6 default weights; a constant
equal to the fit clients' pass rate (39.07%, `scores.json` `base_rate`
0.3907, shown as 39.1% in tables.md line 9); a perfect predictor that
outputs the hidden `p_clean`.

**Scoring** (SUMMARY lines 43–49): `tempo_ml.evaluate.metrics.score` on
tested reviews at least one day after the previous session. Paired 95%
intervals: 1,000 resamples of whole clients (`score_all.py`, bootstrap
seed 0). Metric definitions:
[FSRS training record, evaluation metrics](../fsrs-training/fsrs-training.md#evaluation-metrics).

**Gap closed** = (defaults − arm) / (defaults − perfect), in log-loss
(SUMMARY lines 102–103).

## Prediction results

Test clients, exact clock (SUMMARY lines 93–100; tables.md lines 9–13):

| Weights | Log-loss | Calibration RMSE (bins) | RMSE vs truth | Mean predicted | Gap closed |
|---|---:|---:|---:|---:|---:|
| Constant | 0.6661 | 0.7 pp | 20.1 pp | 39.1% | |
| FSRS-6 defaults | 0.8307 | 29.9 pp | 32.5 pp | 67.7% | 0% |
| A1 | 0.7135 | 18.1 pp | 24.7 pp | 54.8% | 46% |
| A1c | 0.6084 | 2.3 pp | 12.2 pp | 38.9% | 86% |
| B1 | 0.6091 | 2.5 pp | 12.3 pp | 39.2% | 86% |
| Perfect (`p_clean`) | 0.5735 | | 0 | | 100% |

The perfect predictor's log-loss 0.5735 is stated only in SUMMARY line 100;
it is not in tables.md or `scores.json`. Arithmetic check: (0.8307 −
0.6084) / (0.8307 − 0.5735) = 0.864, which matches the 86% stated for A1c.

Hold-out clients, exact clock: defaults 0.8330, A1 0.7254, A1c 0.6101,
B1 0.6107, constant 0.6629 (SUMMARY lines 102–103; tables.md lines 67–71).
Mean predicted on hold-out clients: constant 39.1%, defaults 67.1%, A1 55.4%,
A1c 38.5%, B1 38.8%, observed 37.7%; calibration RMSE (bins) 30.0, 19.5,
2.6 and 2.8 pp for defaults, A1, A1c and B1 (tables.md lines 67–71).

Findings (SUMMARY lines 105–110): the defaults predict 67.7% where 38.4% of
reviews pass and score worse than the constant; A1c and B1 predict within
1 pp of the observed rate and close 86% of the gap.

## True-chance target

Paired log-loss gain of B1 over A1c (positive would favour B1; sign as
computed by `score_all.paired`, see
[clock, presentation and uncertainty limits](../fsrs-training/fsrs-training.md#clock-presentation-and-uncertainty-limits)):

| Clients, clock | Gain | 95% interval | Source |
|---|---:|---:|---|
| Test, exact | −0.0008 | −0.0012 to −0.0004 | tables.md line 22 |
| Hold-out, exact | −0.0006 | −0.0010 to −0.0002 | tables.md line 80 |
| Test, calendar | −0.0004 | −0.0008 to −0.0000 | tables.md line 51 |
| Hold-out, calendar | −0.0001 | −0.0005 to +0.0002 | tables.md line 109 |

For scale, the gain of A1c over the defaults on test clients, exact clock,
is +0.2223 (+0.2099 to +0.2348; tables.md line 20). SUMMARY lines 111–112:
B1 is slightly worse, not better.

## Clock convention

py-fsrs counts elapsed time in whole calendar days between review
timestamps. `train_pyfsrs.review_logs` stamps each session at midnight of
`floor(simulation day)` (`train_pyfsrs.py` lines 10–17, 37–43). The shared
trainer and the exact-clock scoring use the exact elapsed time `t_days`.
The two clocks differ for same-day and overnight gaps (`train_pyfsrs.py`
lines 15–17). Calendar scoring replaces elapsed values with differences of
floored days but keeps the exact-clock review set, so both clocks score the
same reviews
([FSRS training record](../fsrs-training/fsrs-training.md#clock-presentation-and-uncertainty-limits)).

Illustration (arithmetic of `floor`, not data): a session on day 2.2 and the
next on day 2.7 are 0.5 days apart on the exact clock and 0 days apart on
the calendar clock; a session on day 3.9 and the next on day 4.1 are 0.2
days apart exactly and 1 day apart on the calendar.

Log-loss, test clients (tables.md lines 10–13 and 39–42):

| Weights | Exact clock | Calendar clock |
|---|---:|---:|
| FSRS-6 defaults | 0.8307 | 0.9003 |
| A1 | 0.7135 | 0.6127 |
| A1c | 0.6084 | 0.6117 |
| B1 | 0.6091 | 0.6121 |

Hold-out clients, calendar clock: A1 0.6133, A1c 0.6145, B1 0.6146,
defaults 0.9086 (tables.md lines 97–100).

Paired gain of A1c over A1 (positive favours A1c):

| Clients, clock | Gain | 95% interval | Source |
|---|---:|---:|---|
| Test, exact | +0.1052 | +0.0921 to +0.1188 | tables.md line 23 |
| Test, calendar | +0.0010 | −0.0006 to +0.0028 | tables.md line 52 |
| Hold-out, calendar | −0.0012 | −0.0027 to +0.0005 | tables.md line 110 |

SUMMARY lines 111–115: A1 trails only because of the clock; on calendar days
the trainer does not matter; the clock used for training and for scheduling
must be the same. The FSRS training record scopes this: the comparison did
not establish a trainer advantage on the calendar-day clock, and calendar
scoring does not establish that the live app uses the same clock for every
scheduler operation
([conclusions](../fsrs-training/fsrs-training.md#fsrs-memory-arms-a1-a1c-and-b1),
[clock limits](../fsrs-training/fsrs-training.md#clock-presentation-and-uncertainty-limits)).

## Days to a 90% pass chance

Median of predicted minus true days, test clients, exact clock (tables.md
lines 27–32; negative = too early). Session counts per band from
`scores.json`, `sets.test.exact.<weights>.days.bands.*.sessions` (same for
every weight set: 57,800 sessions in all).

| Weights | All sessions | < 7 d | 7–30 d | ≥ 30 d | Share too early |
|---|---:|---:|---:|---:|---:|
| Sessions in band | 57,800 | 55,973 | 1,154 | 673 | |
| FSRS-6 defaults | +0.01 | −0.01 | +54.2 | +236.4 | 49.3% |
| A1 | −0.01 | −0.01 | −5.5 | −18.0 | 53.5% |
| A1c | −0.09 | −0.09 | −4.1 | −21.0 | 89.3% |
| B1 | −0.09 | −0.09 | −3.0 | −10.8 | 89.7% |

On the calendar clock A1's share too early is 90.3% (tables.md line 59).
SUMMARY lines 116–119 states "about 89%" for trained weights; on the exact
clock that holds for A1c and B1, not for A1. The days metric measures a
curve crossing, not reviews saved
([FSRS training record, days metric](../fsrs-training/fsrs-training.md#days-metric)).

## Fitted weights

Fitted decay C (w20; SUMMARY lines 121–122; `scores.json` `weights`):
A1 0.499, A1c 0.591, B1 0.563; clients' true median 0.500; FSRS-6 default
0.154 (`scores.json` default w20 0.1542).

The clients' C is the decay of one move's recall; the fitted w20 is the
decay of one curve fitted to whole-line passes. Their closeness is therefore
not by itself recovery of the clients' memory (inference from the model
definitions; not analysed in the experiment).

All 21 weights (`scores.json` `weights`, rounded to 3 decimals; 0.000 marks a value below 0.0005):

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

w15's upper bound is 1.0 (`ml/tempo_ml/fsrs/model.py` line 54, 16th upper
bound); all three fits end there. A1c and B1 reach test log-loss 0.6084 and
0.6091 with these different weight vectors. The clients' own weights are in
the git-ignored `memory_weights.csv` (`dataset_MANIFEST.txt`); no retained
file compares fitted weights with them, so weight recovery was not measured.
That different weight vectors give nearly the same log-loss suggests the
data do not determine every weight (inference; not analysed in the
experiment).

Optimizer (SUMMARY lines 124–126; `results/binary.log`,
`results/true-recall.log`): A1c stopped at the 300-iteration limit without
converging (412 s); B1 converged after 242 iterations (322 s); A1 took 219 s
including data preparation (`results/pyfsrs/metrics.json`
`seconds_fit` 219.2).

## Attempts and changed settings

From SUMMARY, Attempts and changes, lines 130–148:

1. A1 was first scored only on the exact clock (0.7135) and looked far
   worse than A1c. Because py-fsrs trains on calendar days, every arm was
   then also scored on calendar days; both clocks are reported. This was a
   change after the first result, not part of the fixed protocol.
2. Before this run the question was explored in the separate 1,000-client
   simulator `ml/ml_1000bots/` (removed on 2026-11-14; last committed state
   at `825e9d8`), which decided recall once per line. Its exploratory
   variants were not committed and their code and outputs are not kept:
   - per-move recall alone: lines locked up (6% pass, 92% relearning
     sessions) because a lapse could drive stability to 0.01 days; a
     1-day lapse floor removed this;
   - a re-implementation of the A2/B2 practice policy with FSRS memory:
     37% pass, A1c and B1 gap closed 85–86%, B1 no better than A1c; on a
     second machine A1 was identical while A1c and B1 reached different
     weights with log-loss within 0.0003;
   - the same policy with recall once per line: 92% pass, and no arm beat
     the defaults (the defaults were within 0.003 log-loss of perfect).
3. That re-implementation drew opening families by popularity, unlike the
   package, so it is superseded by this run.

These exploratory observations are not reproducible from retained artifacts
([FSRS training record, historical evidence gaps](../fsrs-training/fsrs-training.md#historical-evidence-gaps)).
They explain why the run uses a 1-day lapse floor and per-move recall; they
are not evidence for the run's results.

## Limits

From SUMMARY, Caveats, lines 152–162, and the FSRS training record's
[limits](../fsrs-training/fsrs-training.md#limits):

- Synthetic clients only. Which memory model resembles real players is
  open.
- The hidden memory uses the same model family as the fit, per move. This
  is the most favourable setting for fitting, so the gains are a best case,
  not an expectation for real players (inference from the setup). It is not
  identical: a line passes with probability R^M, stability has a 1-day
  lapse floor and is updated with the whole session's grade, and each
  client has its own weights while each arm returns one global set. The
  fitted model at the run's commit applies the FSRS-6 forget update after a
  lapse with a stability minimum of 0.001 days, not 1 day
  (`git show ea3d01d:ml/tempo_ml/fsrs/model.py`, lines 86–94).
- A1c did not converge within 300 iterations; stricter tolerances might
  change A1c slightly.
- One run per arm. In the unretained earlier exploration, reruns moved
  A1c and B1 log-loss by up to 0.0003, so smaller differences between arms
  are not meaningful (SUMMARY lines 156–158).
- The 2026-11-13 study used 91 families and this one 82, so the two
  studies are not a controlled comparison of the hidden memory alone
  ([FSRS training record](../fsrs-training/fsrs-training.md#historical-evidence-gaps)).
- Trained weights describe synthetic clients and must not ship as
  real-player weights.

## What came next

- The line-level mismatch (R^M falls faster on longer lines, so one FSRS
  curve cannot fit all line lengths) led to the decision that FSRS recall
  means one move
  ([move recall record, section 3.2](../move-recall/move-recall.md#32-fsrs-recall-means-one-move))
  and to the 2026-11-16 experiment comparing line-level and per-move FSRS
  under the decided grading rule
  ([`ml/experiments/2026-11-16-move-recall/SUMMARY.md`](../../../ml/experiments/2026-11-16-move-recall/SUMMARY.md),
  line 1). Its page is `study-move-recall.html`.
- FSRS memory became the only hidden memory model on 2026-11-16
  ([move recall record, section 3.1](../move-recall/move-recall.md#31-fsrs-memory-is-the-only-hidden-memory-model)).
- Which weights the app ships remains open
  ([FSRS training record, open choices](../fsrs-training/fsrs-training.md#open-research-and-implementation-choices)).
  The project direction is on `direction.html`.

## Page presentation and numeric sources

The page `index.md` is generated. `build_page.py` in this folder holds the
page text and writes `index.md`; `figures.py` draws the inline SVG figures
and slide-face drawings from values copied out of this record; `page.css`
holds their shared styles. Regenerate from the repository root with
`python docs/topics/study-fsrs-memory/build_page.py`; `--check` exits with
an error when `index.md` differs from the generator's output. Each plotted
value is a number from the tables above. Axis ranges, the day-ruler
illustration and the 21 equal ticks on the setup face (a count, not values)
are presentation choices, not data.

| Page figure | Values drawn | Source |
|---|---|---|
| Gap to a perfect predictor (chapter `question`) | exact-clock test log-loss of defaults, constant, A1, A1c, B1, perfect; gap closed 46%, 86% | Prediction results |
| Study design flow (chapter `setup`) | client, session and review counts; noise sd 0.15; arms | Setup |
| Mean predicted pass chance (chapter `overestimate`) | mean predicted, observed 38.4%, calibration RMSE, RMSE vs truth | Prediction results |
| Paired B1 − A1c intervals (chapter `target`) | four gains and intervals; A1c vs defaults +0.2223 | True-chance target |
| Clock illustration and slope chart (chapter `clock`) | floor illustration; exact and calendar log-loss | Clock convention |
| Days error by band (chapter `days`) | band medians, session counts, share too early | Days to a 90% pass chance |
| Decay C line and weight table (chapter `weights`) | fitted and true C, selected weights | Fitted weights |
| Attempts timeline (chapter `attempts`) | 6%, 92%, 0.01 days, 37%, 85–86%, 0.0003, 0.003, 0.7135 | Attempts and changed settings |
| Hidden versus fitted model (chapter `limits`) | R^M, 1-day floor, 21 weights, sd 0.15 | Setup; Limits |
