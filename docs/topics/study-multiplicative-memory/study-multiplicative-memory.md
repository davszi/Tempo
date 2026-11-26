# Study: fitting FSRS-6 when memory is multiplicative

This record holds the facts behind the study page
`study-multiplicative-memory.html`. It restates no new measurement. Every
number comes from the retained files of the experiment
[2026-11-13-fsrs-synthetic-v2](../../../ml/experiments/2026-11-13-fsrs-synthetic-v2/SUMMARY.md)
(arms A2 and B2) or from the records cited beside it. Nothing was rerun for
this record. The [FSRS training record](../fsrs-training/fsrs-training.md)
owns fitting, the metric definitions and the cross-study limits; the
[synthetic-clients record](../synthetic-clients/record.md) owns the
simulated players and their hidden memory.

## Scope

- Kind: historical, exploratory experiment with no pass/fail bar
  (SUMMARY, Protocol, line 15).
- Population: synthetic clients only. Their hidden memory is the
  multiplicative model, which was removed from the code on 2026-11-16 and
  is retrievable at commit `b854419`
  ([synthetic-clients record, section 7](../synthetic-clients/record.md#7-offline-simulator-and-hidden-memory), line 194).
  No result here describes human players.
- Pass means a clean session: every move of the line right, the grading
  rule before 2026-11-16 (SUMMARY, opening lines 3–5; arms table, line 22).

## The question

The study asked two questions, fixed in the
[retraining plan at commit 788e060](https://github.com/davszi/Tempo/blob/788e06039dd2869b23261dd80ea8fc49367ab33c/docs/topics/fsrs-training/retraining-plan.md)
before the run (SUMMARY, Protocol, lines 10–13):

1. Do FSRS-6 weights trained on pass/fail still beat the default weights on
   the cleaned catalog, in percentage points of recall and in days?
2. How much closer do the weights get when they are trained on the hidden
   true chance of a clean session instead of pass/fail?

The second question matters because real players supply only pass/fail.
The hidden chance exists only in the simulator, so arm B2 is a diagnostic
(SUMMARY, line 25).

## Setup

### Players and split

| Fact | Value | Source |
|---|---|---|
| Clients in the training dataset | 300 | SUMMARY, Inputs, line 46 |
| Sessions | 131,981 (8,090 Learning, 123,891 Repeating) | SUMMARY, lines 46–47 |
| Tested reviews | 101,090 | SUMMARY, line 47 |
| Split, clients | fit 210, validation 30, test 60 | SUMMARY, line 48; `results/benchmark-data.md`, line 163 |
| Split, tested reviews | 71,751 / 8,836 / 20,503 | Same |
| Split rule | by archetype, seed 7 | SUMMARY, Protocol, line 30 |
| Hold-out clients | 60 new clients, seed 20261112; 26,444 sessions, 20,269 tested reviews | SUMMARY, lines 30–31 and 49 |
| Player types (archetypes) | balanced, blitzer, diligent | `results/binary/metrics.json`, `test_by_archetype` |
| Catalog | 91 families, 2,719 lines; families drawn uniformly | SUMMARY, Inputs, lines 38–42 |
| Observed pass rate, test clients | 58.2% | SUMMARY, line 96 |
| Observed pass rate, hold-out clients | 57.9% | SUMMARY, line 105 |

### Hidden memory: multiplicative

From the [synthetic-clients record](../synthetic-clients/record.md),
sections 3.2 and 7:

- Each move of a line is recalled with chance
  R(t, S) = (1 + F·t/S)^(−C), with F = 0.9^(−1/C) − 1, so R = 0.9 when
  t = S (section 3.2). C is the client's decay power.
- A session is clean only if every one of the line's M moves is recalled,
  so the hidden chance of a clean session is `p_clean` = R^M (section 7,
  line 228; retraining plan, **The arms**).
- Stability S starts at 1 day. After a clean session S grows by the factor
  1 + 1.5·exp(2(1 − R)); after a lapse S becomes
  min(previous S, max(1 day, 0.3·S)) (section 7, line 194).
- The growth factor is 2.83 at R = 0.9 and 5.08 at R = 0.5 (section 7,
  line 243). It does not depend on the grade, the line's history or S.
- Worked example, computed with the package's update functions on
  2026-11-16, not a simulation run (section 7, **Worked example**, lines
  250–272): a 6-move line at R = 0.900 passes with chance 53%; with
  S = 4 days a clean on-time review gives 11.3 days (×2.83), a mistake gives
  1.2 days (×0.30), and a line at S = 40 days grows to 113.3 days (×2.83).

FSRS-6 instead treats the whole line as one card with one recall curve, so
the days metric compares two different curve shapes (SUMMARY, Caveats,
lines 200–201). The study has no oracle: the hidden memory is not FSRS
(SUMMARY, line 28).

### Arms

Both arms use the same data, split and optimizer: L-BFGS-B within the FSRS-6
bounds, finite-difference gradients, start at the default weights,
`maxiter=300` (SUMMARY, Protocol, lines 17–23). Each returns one global set
of 21 FSRS-6 weights (retraining plan, **The arms**). Per-player
fine-tuning was skipped (`--no-personalise`, SUMMARY, line 34).

| Arm | Target | Loss | Output |
|---|---|---|---|
| A2 | pass/fail of each session (grade > 1) | log-loss | `results/binary/` |
| B2 | hidden `p_clean` of the fit clients | mean squared error | `results/true-recall/` |

Baselines: the FSRS-6 default weights, and a constant equal to the fit
clients' pass rate, 58.1% (SUMMARY, lines 27–28 and 100).

### Metrics

Definitions live in the
[FSRS training record, Evaluation metrics](../fsrs-training/fsrs-training.md#evaluation-metrics).
This study used the clean-session days definition accepted on 2026-11-13:
predicted minus true days until the chance of a clean session drops to 90%;
negative means the review comes early (SUMMARY, line 33; FSRS training
record, **Days metric**). Its days numbers are not comparable with the later
pass-chance definition.

## Results: predicting pass and the hidden chance

Test clients: 60 clients, 20,503 reviews (SUMMARY, lines 96–103).
Hold-out clients: 60 new clients, 20,269 reviews (lines 105–112).

| Predictor | Log-loss test / hold-out | Calibration RMSE test / hold-out | RMSE against truth test / hold-out | Mean prediction test / hold-out |
|---|---|---|---|---|
| Constant (58.1%) | 0.680 / 0.681 | 0.0 / 0.3 pp | 27.0 / 26.6 pp | 58.1% / 58.1% |
| FSRS-6 defaults | 0.723 / 0.735 | 19.2 / 19.5 pp | 27.7 / 27.7 pp | 76.9% / 76.9% |
| A2, pass/fail | 0.562 / 0.570 | 2.6 / 3.1 pp | 14.1 / 13.8 pp | 58.6% / 58.4% |
| B2, hidden chance | 0.560 / 0.568 | 2.1 / 2.6 pp | 13.8 / 13.5 pp | 58.5% / 58.3% |

AUC on test clients: constant 0.500, defaults 0.701, A2 0.774, B2 0.775
(SUMMARY, lines 100–103). Calibration RMSE is the `rmse_bins` metric: the weighted RMSE
between mean prediction and observed pass rate over 20 probability bins.

Reading, from SUMMARY, Interpretation, items 1–2 (lines 146–155):

- Against the defaults, A2 halves the error against the hidden chance
  (27.7 to 14.1 pp), removes most of the calibration error (19.2 to
  2.6 pp) and ranks better (AUC 0.70 to 0.77), on test and hold-out clients
  alike.
- The defaults predict 76.9% while 58.2% of test reviews pass, and their
  log-loss (0.723) is worse than the constant's (0.680).
- B2, trained on the hidden chance itself, is only 0.2–0.3 pp closer to the
  truth than A2. The study reads the remaining 13.5–14 pp as the gap between
  FSRS-6 with one global weight set and this simulator's memory (per-move
  recall, a clean session needs all moves, per-client decay), not as noise
  in the pass/fail labels. This reading is the experiment's interpretation;
  no run isolated the cause.

### By player type

RMSE against truth, test clients (SUMMARY, lines 136–137;
`results/benchmark-data.md`, section 3):

| Player type | Defaults | A2 | B2 |
|---|---|---|---|
| balanced | 26.0 pp | 11.8 pp | 11.5 pp |
| blitzer | 31.4 pp | 17.2 pp | 16.9 pp |
| diligent | 24.5 pp | 12.2 pp | 12.0 pp |

### Fitted weights

From SUMMARY, Results, lines 139–142, and `results/benchmark-data.md`,
section 5, lines 177–189:

- Decay `w20`: defaults 0.154, A2 0.510, B2 0.715.
- Both arms put several weights on a bound: `w9` = 0, `w13` = 0.9,
  `w15` = 1.0 and `w16` = 1.0.
- A2 and B2 differ strongly in `w8` (0.779 and 4.500), `w10` (0.328 and
  0.009) and `w12` (0.250 and 0.001) while predicting almost the same:
  weights compensate each other.

## Results: days to 90%

Test clients, 26,763 sessions; median true time to 90% is 0.57 days; 486
sessions have a true time beyond the 180-day horizon (SUMMARY, lines
114–122):

| Predictor | Median error | Share too early | Median predicted days |
|---|---|---|---|
| FSRS-6 defaults | +0.00 d | 50% | 1.78 d |
| A2 | −0.14 d | 82% | 0.42 d |
| B2 | −0.10 d | 77% | 0.46 d |

Median predicted days: `results/benchmark-data.md`, section 2, test table
(1.784, 0.420, 0.455). Hold-out clients, all sessions: median error
+0.00 d (defaults), −0.14 d (A2), −0.11 d (B2) (SUMMARY, lines 133–134).

Median error by true time to 90%, test clients (SUMMARY, lines 126–130),
and hold-out clients (`results/benchmark-data.md`, section 2, lines 87–98):

| True days to 90% | Test sessions | Defaults | A2 | B2 | Hold-out: defaults / A2 / B2 |
|---|---|---|---|---|---|
| under 7 | 21,185 | +0.08 d | −0.10 d | −0.07 d | +0.07 / −0.10 / −0.08 d |
| 7–30 | 2,975 | −3.4 d | −5.2 d | −4.8 d | −4.0 / −5.2 / −4.8 d |
| 30 or more | 2,603 | −38.6 d | −47.0 d | −45.0 d | −37.2 / −43.9 / −42.4 d |

Median relative error by band, test clients: under 7 days +23% / −46% /
−34%; 7–30 days −30% / −46% / −43%; 30 days or more −68% / −74% / −72%
(defaults / A2 / B2; SUMMARY, lines 128–130).

Reading, from SUMMARY, Interpretation, item 3 (lines 156–163):

- Most sessions have a very short true time to 90%, median 0.57 days: a
  clean run of a long line drops below 90% quickly. Both trained models
  predict about half of it.
- On lines whose true time is 30 days or more, the trained models are
  45–47 days early, worse than the defaults.
- Early is the safe direction (more reviews, no extra forgetting), but a
  scheduler using these weights would over-review strong lines.
- The days metric measures the curve near 90%, where few reviews happen; the
  probability metrics measure it near the observed 58%.

## Limits that change the meaning

- Synthetic multiplicative memory. The players and their memory are
  generated; the multiplicative model is not FSRS and was removed on
  2026-11-16. Which hidden model resembles real players is open
  ([FSRS training record, Limits](../fsrs-training/fsrs-training.md#limits)).
- One recorded fit per arm, one generator and one seed per dataset (SUMMARY,
  Caveats, line 195).
- B2 did not converge. It stopped at the 300-iteration limit after 8,118
  evaluations without meeting the convergence test (fit MSE 0.0177). The
  limit is the plan's setting and was not changed after seeing results; a
  run with a higher limit would be a new attempt (SUMMARY, lines 91–94;
  `results/true-recall/train.log`). B2's small advantage over A2 is
  therefore the result of one unconverged fit, not the best that hidden-chance
  training can reach.
- A2 converged after 90 iterations (3,256 evaluations, fit log-loss 0.5602;
  `results/binary/train.log`). Yet the earlier v1 weights, trained on the old
  catalog, reach a lower log-loss on A2's own 210 fit clients: 0.5532
  against 0.5602. A2's run, started at the defaults, stopped in a worse local
  optimum (SUMMARY, Comparison with the v1 weights, lines 186–189;
  `results/benchmark-data.md`, line 154). A2 stays better calibrated than
  v1 and slightly less early in days (SUMMARY, lines 189–190).
- The FSRS-6 card is a whole line while the hidden memory is per move, so
  the days metric compares two different curve shapes (SUMMARY, line 200).
- Family choice is uniform over the 91-family grouping; the catalog was later
  regrouped to 82 families (SUMMARY, lines 40–42).

## What next

Recorded follow-ups and attempts not run:

- Not run: A2 started from the v1 weights, or several starts with the best
  chosen on validation; it would be a new, recorded attempt (SUMMARY, lines
  190–191).
- Not run: B2 with a higher iteration limit; it would be a new attempt
  (SUMMARY, lines 93–94).
- The study's reading: a model closer to the memory, or per-player
  parameters, might reduce the remaining gap (SUMMARY, line 155). Not tested
  in this run.
- Run on 2026-11-14: [FSRS-6 on clients whose hidden memory is
  FSRS-6](../../../ml/experiments/2026-11-14-fsrs-memory/SUMMARY.md), arms
  A1, A1c and B1, with the same configuration, split, trainer and metrics.
  Its catalog grouping had 82 families, so the two studies do not isolate
  the change of hidden memory alone
  ([synthetic-clients record, section 7](../synthetic-clients/record.md#worked-example-one-review-under-both-rules)).
- Run on 2026-11-16: [line-level versus per-move
  FSRS](../../../ml/experiments/2026-11-16-move-recall/SUMMARY.md) under the
  decided grading rule, with FSRS hidden memory
  ([FSRS training record](../fsrs-training/fsrs-training.md#per-move-recall-under-the-decided-grading-rule-2026-11-16)).

## Page figures and number sources

The page's figures are source-authored HTML drawings in
`docs/topics/study-multiplicative-memory/index.md`. Bar lengths and marker
positions are the numbers in the tables above, placed on linear scales; no
value was computed for the figures except the positions themselves. No
figure file or generator script exists.

| Page chapter | Figure shows | Numbers from |
|---|---|---|
| The question and the answer | Matrix of defaults, A2 and B2 on RMSE against truth, calibration RMSE, log-loss and the 30-day band of the days metric | Results tables above (SUMMARY, lines 100–103 and 130) |
| The players' memory | Six moves at R = 0.900 giving a 53% clean chance; stability 4 to 11.3 days after a clean review, 1.2 days after a mistake; growth factor 2.83 at R = 0.9 | Hidden memory section above (synthetic-clients record, lines 243 and 266–272) |
| Two arms, one split | Split of 300 clients into 210 / 30 / 60 plus 60 hold-out; reviews 71,751 / 8,836 / 20,503 and 20,269; the two targets | Players and split; Arms |
| Prediction | Log-loss, calibration RMSE, RMSE against truth and mean prediction for constant, defaults, A2 and B2, test bars with hold-out marks | Results: predicting pass and the hidden chance |
| The remaining gap | RMSE against truth per player type for defaults, A2 and B2 | By player type |
| Days | Median days error per true-time band, test and hold-out | Results: days to 90% |
| Limits | Iterations of A2 (90, converged) and B2 (300, limit); fit log-loss of A2 (0.5602) and v1 (0.5532) | Limits that change the meaning |
| What next | Order of the 2026-11-13, 2026-11-14 and 2026-11-16 studies and the attempts not run | What next |
