# Experiment: FSRS-6 on the cleaned opening catalog, pass/fail vs true recall (v2)

Arms A2 and B2 of the [retraining plan](https://github.com/davszi/Tempo/blob/788e06039dd2869b23261dd80ea8fc49367ab33c/docs/topics/fsrs-training/retraining-plan.md),
run on the 300-client simulator (multiplicative memory, every move must be
right). Topic record: [FSRS training](../../../docs/topics/fsrs-training/fsrs-training.md).
The 1000-agent arms (A1, A1c, B1) are not part of this run.

## Corrections

Correction notes added after the run. Results, logs, scripts,
`code.diff` and `walkthrough.html` are unchanged.

- **2026-11-26: the [Reproduce](#reproduce) commands no longer run on the
  current tree.** They use `--target pass` and `--target true` of
  `tempo_ml.fsrs.train` and name `ml/configs/multiplicative-memory.json`
  and `multiplicative-memory-holdout.json`. Commit `54446db` (2026-11-17)
  replaced `--target` with `--arm` and removed both configs. "The current
  layout" in that section is the tree of `825e9d8` (2026-11-13, "Retrain
  the 300-client FSRS-6 variant and move it into ml/tempo_ml"), the commit
  that added this record; `--target`, `--no-personalise` and both configs
  exist there and stayed until `54446db`. What reproduces the run as
  recorded:
  - Data: commit `09f8a22` with [`code.diff`](code.diff) applied, using
    the commands in [`dataset_MANIFEST.txt`](dataset_MANIFEST.txt); the
    manifest records a byte-for-byte regeneration of all eight CSV files on
    2026-11-13. At `825e9d8` the configs read the regrouped 82-family
    catalog and give different data.
  - Training and scoring: the commands of [Reproduce](#reproduce), run
    from `ml/` in a checkout of `825e9d8` after
    `pip install -e ".[train,test]"`, with D the data above. The record's
    check after the reorganisation covers a test dataset, `compare_v1.py`
    and `holdout_benchmark.py`; that training at `825e9d8` reproduces the
    two weight files was not recorded and is not checked here.
  - The run itself trained at `09f8a22` plus `code.diff`, from
    `ml/ml_300bots/ml_engine` with the source under `src/`. Its exact
    command lines were not recorded. `code.diff` adds `--target` and
    `--no-personalise` to `tempo_ml.fsrs.train`, and the logs end with
    `wrote experiments\fsrs-synthetic-v2\results-binary` and
    `…\results-true-recall`, so the form was
    probably `python -m tempo_ml.fsrs.train --data <data>/train --out
    experiments/fsrs-synthetic-v2/results-binary --seed 7 --target pass
    --no-personalise` (and `results-true-recall`, `--target true`). This
    form is inferred from those files and not verified by running it.
- **2026-11-26: this record was named `SUMMARY.md` until 2026-11-26.**
  The generated [`results/benchmark-data.md`](results/benchmark-data.md),
  its generator `benchmark_data.py` and `walkthrough.html` still name or
  link `SUMMARY.md`; read it as this file. The site's record link check
  leaves `results/benchmark-data.md` out for that reason
  (`record_roots_exclude` in `docs/site/site.toml`).

## Protocol (from the plan, fixed before the run)

**Questions.** (1) Do FSRS-6 weights trained on pass/fail still beat the
defaults on the cleaned catalog, in percentage points of recall and in days?
(2) How much closer do the weights get when trained on the hidden true chance
of a clean session instead of pass/fail?

**Kind.** Exploratory investigation; no pass/fail bar.

**Arms.** Same data, same split, same optimizer (L-BFGS-B within the FSRS-6
bounds, finite-difference gradients, start at the defaults, `maxiter=300`):

| Arm | Target | Loss | Output |
|---|---|---|---|
| A2 | pass (grade > 1) | log-loss | `results/binary/` |
| B2 | `p_clean` from `ground_truth.csv`, fit clients only | MSE | `results/true-recall/` |

B2 is a diagnostic: real players have no `p_clean`.

**Baselines.** FSRS-6 default weights; a constant equal to the fit clients'
pass rate. There is no oracle: the hidden memory is not FSRS.

**Evaluation.** 60 test clients (split by archetype, seed 7) and 60 new
hold-out clients (seed 20261112). Metrics: log-loss, Brier, RMSE(bins), AUC,
RMSE and MAE against `p_clean`, and the days metric (predicted minus true days
until the chance of a clean session drops to 90%; definition in the plan).
Per-player fine-tuning is skipped (`--no-personalise`).

## Inputs, code and environment

- Opening catalog: `backend/tempo_demo.sqlite` as of commit `09f8a22`
  (tables `opening_lines`, `opening_families`; 91 families, 2,719 lines),
  content sha256 `00a697c2…`. Families are drawn uniformly: the catalog has
  no family popularity (plan, open questions). The catalog was regrouped
  later (`d2e5903`, 82 families); these results use the earlier grouping.
- Data (git-ignored, in `ml/data/fsrs-synthetic-v2/`; location, hashes and
  the verified byte-for-byte regeneration in
  [`dataset_MANIFEST.txt`](dataset_MANIFEST.txt)):
  - `train/`: 300 clients, 131,981 sessions (8,090 Learning, 123,891
    Repeating), 101,090 tested reviews; split fit 210 / validation 30 /
    test 60 clients (71,751 / 8,836 / 20,503 reviews).
  - `holdout/`: 60 clients, 26,444 sessions, 20,269 tested reviews.
- Source: commit `09f8a22` plus the uncommitted changes in
  [`code.diff`](code.diff) (catalog reader, metrics, `--target`,
  `--no-personalise`), run in the earlier layout
  `ml/ml_300bots/ml_engine/src/tempo_ml/`. The same code now lives in
  `ml/tempo_ml/`, reorganised without changing behaviour (simulator split
  into `clients`, `recall`, `practice`, `grading`, `generate`; metrics into
  `evaluate/metrics.py` and `evaluate/days.py`) plus the catalog change above.
  Checked after the reorganisation: a test dataset is byte-identical before
  and after it, and rerunning `compare_v1.py` and `holdout_benchmark.py`
  reproduced `v1_comparison.json` and `holdout_benchmark.json` exactly. Raw
  outputs keep the old paths they were written with.
- Environment: Python 3.13.5, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1,
  Windows 11, run on a laptop. Generation took 4.4 s and 1.1 s; A2 trained in
  183 s, B2 in 418 s, run in parallel.
- Checks: the test suite passed (42 tests, 7 of them new).

## Reproduce

Data: see [`dataset_MANIFEST.txt`](dataset_MANIFEST.txt); the generation
settings are also in `ml/configs/multiplicative-memory.json` and
`multiplicative-memory-holdout.json` (they rebuild these bytes only with the
catalog and code of `09f8a22`, see the manifest). Training and scoring, from
`ml/` after `pip install -e ".[train,test]"`, in the current layout
(E = `experiments/2026-11-13-fsrs-synthetic-v2`, D = `data/fsrs-synthetic-v2`):

```bash
python -m tempo_ml.fsrs.train --data D/train --out E/results/binary --seed 7 --target pass --no-personalise
python -m tempo_ml.fsrs.train --data D/train --out E/results/true-recall --seed 7 --target true --no-personalise
python E/holdout_benchmark.py --data D/holdout --weights A2_pass=E/results/binary/fsrs6_general_parameters.json B2_true=E/results/true-recall/fsrs6_general_parameters.json --base-rate 0.5814692478153615 --out E/results/holdout_benchmark.json
python E/compare_v1.py
python E/benchmark_data.py
```

Raw outputs in `results/`: `binary/` and `true-recall/` (each
`fsrs6_general_parameters.json`, `metrics.json`, `train.log`),
`holdout_benchmark.json`, `v1_comparison.json`; all of them collected in one
file: [`results/benchmark-data.md`](results/benchmark-data.md). The
step-by-step page for people is [`walkthrough.html`](walkthrough.html).

## Results

**Optimizer.** A2 converged after 90 iterations (fit log-loss 0.5602). B2
stopped at the 300-iteration limit without meeting the convergence test (fit
MSE 0.0177). The limit is the plan's setting and was not changed after seeing
results; a run with a higher limit would be a new attempt.

**Test clients (60 clients, 20,503 reviews, observed pass rate 58.2%).**

| Predictor | Log-loss | Brier | RMSE(bins) | AUC | RMSE vs truth | MAE vs truth | Mean prediction |
|---|---|---|---|---|---|---|---|
| Constant (58.1%) | 0.680 | 0.243 | 0.0 pp | 0.500 | 27.0 pp | 23.0 pp | 58.1% |
| FSRS-6 default | 0.723 | 0.246 | 19.2 pp | 0.701 | 27.7 pp | 21.9 pp | 76.9% |
| A2, pass/fail | 0.562 | 0.189 | 2.6 pp | 0.774 | 14.1 pp | 10.6 pp | 58.6% |
| B2, true recall | **0.560** | **0.189** | **2.1 pp** | **0.775** | **13.8 pp** | **10.4 pp** | 58.5% |

**Hold-out clients (60 new clients, 20,269 reviews, observed 57.9%).**

| Predictor | Log-loss | Brier | RMSE(bins) | AUC | RMSE vs truth | MAE vs truth | Mean prediction |
|---|---|---|---|---|---|---|---|
| Constant (58.1%) | 0.681 | 0.244 | 0.3 pp | 0.500 | 26.6 pp | 22.7 pp | 58.1% |
| FSRS-6 default | 0.735 | 0.251 | 19.5 pp | 0.692 | 27.7 pp | 22.0 pp | 76.9% |
| A2, pass/fail | 0.570 | 0.193 | 3.1 pp | 0.768 | 13.8 pp | 10.5 pp | 58.4% |
| B2, true recall | **0.568** | **0.192** | **2.6 pp** | **0.769** | **13.5 pp** | **10.3 pp** | 58.3% |

**Days metric, test clients (26,763 sessions; median true time to 90% is
0.57 days; 486 sessions have a true time beyond the 180-day horizon).**
Negative = the review would come too early.

| Predictor | Median error | Median abs error | Median rel. error | Too early | Mean error |
|---|---|---|---|---|---|
| FSRS-6 default | +0.00 d | 1.12 d | +1% | 50% | −2.4 d |
| A2, pass/fail | −0.14 d | 0.24 d | −49% | 82% | −11.7 d |
| B2, true recall | −0.10 d | 0.22 d | −39% | 77% | −11.2 d |

By true interval (median error, median relative error):

| True days to 90% | Sessions | Default | A2 | B2 |
|---|---|---|---|---|
| under 7 | 21,185 | +0.08 d (+23%) | −0.10 d (−46%) | −0.07 d (−34%) |
| 7–30 | 2,975 | −3.4 d (−30%) | −5.2 d (−46%) | −4.8 d (−43%) |
| 30 or more | 2,603 | −38.6 d (−68%) | −47.0 d (−74%) | −45.0 d (−72%) |

After a Learning session the default model is 2.1 days late (median), A2 and
B2 0.1 days early. The hold-out clients give the same picture (default
+0.00 d, A2 −0.14 d, B2 −0.11 d median; `results/holdout_benchmark.json`).

**By archetype (test, RMSE vs truth).** Balanced: default 26.0, A2 11.8,
B2 11.5 pp. Blitzer: 31.4, 17.2, 16.9 pp. Diligent: 24.5, 12.2, 12.0 pp.

**Fitted weights.** Decay `w20`: default 0.154, A2 0.510, B2 0.715. Several
weights sit on a bound in both arms (`w9` = 0, `w13` = 0.9, `w15` and
`w16` = 1.0), and A2 and B2 differ strongly in `w8`, `w10` and `w12` while
predicting almost the same; weights compensate each other.

## Interpretation

1. **Training still pays off on the cleaned catalog.** Against the defaults,
   A2 halves the error against the true chance (27.7 → 14.1 pp), removes
   most of the calibration error (19.2 → 2.6 pp) and ranks better (AUC 0.70
   → 0.77), on test and hold-out clients alike.
2. **Perfect labels add little.** B2, trained on the hidden truth, is only
   0.2–0.3 pp closer to the truth than A2. The remaining 13.5–14 pp is the
   gap between FSRS-6 with one global weight set and this simulator's
   memory (per-move recall, a clean session needs all moves, per-client
   decay), not noise in the pass/fail labels. Richer labels would not fix
   it; a model closer to the memory or per-player parameters might.
3. **In days, the trained models schedule early.** Most sessions have a very
   short true time to 90% (median 0.57 d: a clean run of a long line drops
   below 90% quickly), and both trained models predict about half of it.
   On lines whose true time is 30 days or more they are 45–47 days early,
   worse than the defaults. Early is the safe direction (more reviews, no
   extra forgetting), but the scheduler would over-review strong lines.
   The days metric measures the curve near 90%, where few reviews happen;
   the probability metrics measure it near the observed 58%.

## Comparison with the v1 weights (added after the run)

Question asked after the results: how do the v1 weights (trained on the old
catalog; folder removed, retrievable at commit `09f8a22`, weights also stored in
`results/v1_comparison.json`) fare on these clients? No fitting; all four
weight sets scored on the same v2 test and hold-out clients with the same
`score()` as training ([`compare_v1.py`](compare_v1.py), output
`results/v1_comparison.json`).

| Test clients (60) | Defaults | v1 | A2 | B2 |
|---|---|---|---|---|
| RMSE vs true chance | 27.7 pp | 13.1 pp | 14.1 pp | 13.8 pp |
| RMSE(bins) calibration | 19.2 pp | 4.1 pp | 2.6 pp | 2.1 pp |
| AUC | 0.701 | 0.785 | 0.774 | 0.775 |
| Mean prediction (observed 58.2%) | 76.9% | 59.9% | 58.6% | 58.5% |
| Log-loss | 0.7231 | 0.5516 | 0.5620 | 0.5603 |
| Days, median error | +0.00 d | −0.17 d | −0.14 d | −0.10 d |
| Days, share too early | 50% | 86% | 82% | 77% |
| Days, lines with true time ≥ 30 d | −38.6 d | −40.9 d | −47.0 d | −45.0 d |

Hold-out clients agree (v1 13.2 pp, A2 13.8 pp, B2 13.5 pp; calibration
4.6 / 3.1 / 2.6 pp). On A2's own fit clients the v1 weights also reach a
lower log-loss than A2 (0.5532 vs 0.5602), so A2's L-BFGS-B run, started at
the defaults, stopped in a worse local optimum; the v1 weights are a better
point of the same objective. A2 stays better calibrated and slightly less
early in days. A run of A2 started from the v1 weights (or several starts,
best on validation) would be a new, recorded attempt; it was not run.

## Caveats

- Synthetic clients from one generator and one seed per dataset.
- B2 did not converge within the 300-iteration limit.
- Family choice is uniform, unlike v1 (popularity-weighted), so v1 and v2
  numbers are not directly comparable. The v1 folder was removed on
  2026-11-13 (retrievable at `09f8a22`).
- The FSRS-6 card is a whole line while the hidden memory is per move; the
  days metric therefore compares two different curve shapes.

## Page figures and number sources

Added on 2026-11-26. This section holds what the study page
`study-multiplicative-memory.html` states beyond the sections above, with
the source of every number. It was moved here from the study record
`docs/topics/study-multiplicative-memory/study-multiplicative-memory.md`,
deleted on that day (last version at `ee92f03`), so that this experiment
has one record. Nothing was rerun for it: numbers come from the retained
files in `results/` or from the records cited beside them. Citations name
the section of this record, the section and table of
[`results/benchmark-data.md`](results/benchmark-data.md), the key of a
result file, or the section of another record. The
[FSRS training record](../../../docs/topics/fsrs-training/fsrs-training.md)
owns fitting, the metric definitions and the cross-study limits; the
[synthetic-clients record](../../../docs/topics/synthetic-clients/record.md)
owns the simulated players and their hidden memory.

### Scope of the study page

- Population: synthetic clients only. Their hidden memory is the
  multiplicative model, which was removed from the code on 2026-11-16 and
  is retrievable at commit `b854419`
  ([synthetic-clients record, section 7](../../../docs/topics/synthetic-clients/record.md#7-offline-simulator-and-hidden-memory)).
  No result here describes human players.
- Pass means a clean session: every move of the line right, the grading
  rule before 2026-11-16 (opening paragraph and [Protocol](#protocol-from-the-plan-fixed-before-the-run), arms table).
- The second question matters because real players supply only pass/fail.
  The hidden chance exists only in the simulator, so arm B2 is a
  diagnostic.
- Player types (archetypes): balanced, blitzer, diligent
  (`results/binary/metrics.json`, `test_by_archetype`).
- Split counts are also in `results/benchmark-data.md`, section 4, the line
  below the fit-client table.

### Hidden memory: multiplicative

From the [synthetic-clients record](../../../docs/topics/synthetic-clients/record.md),
sections [3.2](../../../docs/topics/synthetic-clients/record.md#32-memory-retrievability-r)
and [7](../../../docs/topics/synthetic-clients/record.md#7-offline-simulator-and-hidden-memory):

- Each move of a line is recalled with chance
  R(t, S) = (1 + F·t/S)^(−C), with F = 0.9^(−1/C) − 1, so R = 0.9 when
  t = S (section 3.2). C is the client's decay power.
- A session is clean only if every one of the line's M moves is recalled,
  so the hidden chance of a clean session is `p_clean` = R^M (section 7;
  retraining plan, **The arms**).
- Stability S starts at 1 day. After a clean session S grows by the factor
  1 + 1.5·exp(2(1 − R)); after a lapse S becomes
  min(previous S, max(1 day, 0.3·S)) (section 7).
- The growth factor is 2.83 at R = 0.9 and 5.08 at R = 0.5
  ([section 7, How the two updates differ](../../../docs/topics/synthetic-clients/record.md#how-the-two-updates-differ)).
  It does not depend on the grade, the line's history or S.
- Worked example, computed with the package's update functions on
  2026-11-16, not a simulation run
  ([section 7, Worked example](../../../docs/topics/synthetic-clients/record.md#worked-example-one-review-under-both-rules)):
  a 6-move line at R = 0.900 passes with chance 53%; with S = 4 days a
  clean on-time review gives 11.3 days (×2.83), a mistake gives 1.2 days
  (×0.30), and a line at S = 40 days grows to 113.3 days (×2.83).

Each arm returns one global set of 21 FSRS-6 weights (retraining plan,
**The arms**). This study used the clean-session days definition accepted
on 2026-11-13 ([Protocol](#protocol-from-the-plan-fixed-before-the-run),
Evaluation; [FSRS training record, Days metric](../../../docs/topics/fsrs-training/fsrs-training.md#days-metric));
its days numbers are not comparable with the later pass-chance definition.
Calibration RMSE is the `rmse_bins` metric: the weighted RMSE between mean
prediction and observed pass rate over 20 probability bins
([FSRS training record, Evaluation metrics](../../../docs/topics/fsrs-training/fsrs-training.md#evaluation-metrics)).

### Results: predicting pass and the hidden chance

The test and hold-out tables of [Results](#results), side by side as the
page shows them:

| Predictor | Log-loss test / hold-out | Calibration RMSE test / hold-out | RMSE against truth test / hold-out | Mean prediction test / hold-out |
|---|---|---|---|---|
| Constant (58.1%) | 0.680 / 0.681 | 0.0 / 0.3 pp | 27.0 / 26.6 pp | 58.1% / 58.1% |
| FSRS-6 defaults | 0.723 / 0.735 | 19.2 / 19.5 pp | 27.7 / 27.7 pp | 76.9% / 76.9% |
| A2, pass/fail | 0.562 / 0.570 | 2.6 / 3.1 pp | 14.1 / 13.8 pp | 58.6% / 58.4% |
| B2, hidden chance | 0.560 / 0.568 | 2.1 / 2.6 pp | 13.8 / 13.5 pp | 58.5% / 58.3% |

The defaults predict 76.9% while 58.2% of test reviews pass, and their
log-loss (0.723) is worse than the constant's (0.680). The reading of the
remaining 13.5–14 pp in [Interpretation](#interpretation) item 2 is the
experiment's interpretation; no run isolated the cause.

**Fitted weights** (`results/benchmark-data.md`, section 5): A2 and B2
differ in `w8` (0.779 and 4.500), `w10` (0.328 and 0.009) and `w12` (0.250
and 0.001).

### Results: days to 90%

Median predicted days, test clients (`results/benchmark-data.md`,
section 2, test clients): defaults 1.784, A2 0.420, B2 0.455 (shown as
1.78, 0.42 and 0.46 d).

Median error by true time to 90%, hold-out clients
(`results/benchmark-data.md`, section 2, by true time, hold-out clients),
defaults / A2 / B2:

| True days to 90% | Hold-out: defaults / A2 / B2 |
|---|---|
| under 7 | +0.07 / −0.10 / −0.08 d |
| 7–30 | −4.0 / −5.2 / −4.8 d |
| 30 or more | −37.2 / −43.9 / −42.4 d |

### Limits that change the meaning

- B2 stopped at the 300-iteration limit after 8,118 evaluations without
  meeting the convergence test (fit MSE 0.0177;
  `results/true-recall/train.log`; `results/benchmark-data.md`, section 4).
  B2's small advantage over A2 is therefore the result of one unconverged
  fit, not the best that hidden-chance training can reach.
- A2 converged after 90 iterations and 3,256 evaluations (fit log-loss
  0.5602; `results/binary/train.log`). The v1 weights reach 0.5532 on A2's
  210 fit clients ([Comparison with the v1 weights](#comparison-with-the-v1-weights-added-after-the-run);
  `results/benchmark-data.md`, section 4, the line on A2's fit clients:
  0.553194 against 0.560232).
- One recorded fit per arm, one generator and one seed per dataset
  ([Caveats](#caveats)).
- Which hidden model resembles real players is open
  ([FSRS training record, Limits](../../../docs/topics/fsrs-training/fsrs-training.md#limits)).

### What next

Recorded follow-ups and attempts not run:

- Not run: A2 started from the v1 weights, or several starts with the best
  chosen on validation; it would be a new, recorded attempt
  ([Comparison with the v1 weights](#comparison-with-the-v1-weights-added-after-the-run)).
- Not run: B2 with a higher iteration limit; it would be a new attempt
  ([Results](#results), Optimizer).
- The study's reading: a model closer to the memory, or per-player
  parameters, might reduce the remaining gap
  ([Interpretation](#interpretation), item 2). Not tested in this run.
- Run on 2026-11-14: [FSRS-6 on clients whose hidden memory is
  FSRS-6](../2026-11-14-fsrs-memory/2026-11-14-fsrs-memory.md), arms A1,
  A1c and B1, with the same configuration, split, trainer and metrics. Its
  catalog grouping had 82 families, so the two studies do not isolate the
  change of hidden memory alone
  ([synthetic-clients record, section 7](../../../docs/topics/synthetic-clients/record.md#worked-example-one-review-under-both-rules)).
- Run on 2026-11-16: [line-level versus per-move
  FSRS](../2026-11-16-move-recall/2026-11-16-move-recall.md) under the
  decided grading rule, with FSRS hidden memory
  ([FSRS training record](../../../docs/topics/fsrs-training/fsrs-training.md#per-move-recall-under-the-decided-grading-rule-2026-11-16)).

### Page figures

The page's figures are source-authored HTML drawings in
`docs/topics/study-multiplicative-memory/index.md`. Bar lengths and marker
positions are the numbers of this record, placed on linear scales; no
value was computed for the figures except the positions themselves. No
figure file or generator script exists.

| Page chapter | Figure shows | Numbers from |
|---|---|---|
| The question and the answer | Matrix of defaults, A2 and B2 on RMSE against truth, calibration RMSE, log-loss and the 30-day band of the days metric | [Results](#results), test and days tables |
| The players' memory | Six moves at R = 0.900 giving a 53% clean chance; stability 4 to 11.3 days after a clean review, 1.2 days after a mistake; growth factor 2.83 at R = 0.9 | [Hidden memory: multiplicative](#hidden-memory-multiplicative) |
| Two arms, one split | Split of 300 clients into 210 / 30 / 60 plus 60 hold-out; reviews 71,751 / 8,836 / 20,503 and 20,269; the two targets | [Inputs](#inputs-code-and-environment); [Protocol](#protocol-from-the-plan-fixed-before-the-run) |
| Prediction | Log-loss, calibration RMSE, RMSE against truth and mean prediction for constant, defaults, A2 and B2, test bars with hold-out marks | [Results: predicting pass and the hidden chance](#results-predicting-pass-and-the-hidden-chance) |
| The remaining gap | RMSE against truth per player type for defaults, A2 and B2 | [Results](#results), by archetype; `results/benchmark-data.md`, section 3 |
| Days | Median days error per true-time band, test and hold-out | [Results](#results), by true interval; [Results: days to 90%](#results-days-to-90) |
| Limits | Iterations of A2 (90, converged) and B2 (300, limit); fit log-loss of A2 (0.5602) and v1 (0.5532) | [Limits that change the meaning](#limits-that-change-the-meaning) |
| What next | Order of the 2026-11-13, 2026-11-14 and 2026-11-16 studies and the attempts not run | [What next](#what-next) |
