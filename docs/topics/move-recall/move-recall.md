# Move Recall Model

## 1. Scope and status

This record holds the decisions on **what FSRS recall means in TEMPO**: the
chance of recalling one player move, with the chance of passing a whole line
derived from it under the [session grading rule](../session-grading/session-grading.md).
It also holds the scheduling target, the training arms and the evaluation
that follow from that meaning. The two training approaches are described in
[Training approaches](approaches.md).

| Item | Owner |
|---|---|
| Meaning of recall, scheduling target, training arms, decisions and rationale | this record |
| The two training targets, their losses and their trade-offs | [Training approaches](approaches.md) |
| Mistake limits `L(M)` and grades | [Session grading record](../session-grading/session-grading.md) |
| Hidden memory and per-move draws in the simulator | [Synthetic-client record](../synthetic-clients/record.md) |
| Fitting, metrics and dated results | [FSRS training record](../fsrs-training/fsrs-training.md) |
| Runtime scheduling in the app | [System architecture record](../system-architecture/system-architecture.md) |

**Status: decided 2026-11-16; implemented in the simulator, training and
evaluation the same day, and in the app's scheduler and display on
2026-12-07.** The decisions in section 3 were taken on
2026-11-16 by the ML owner. The ML implementation (section 6) landed the
same day; the retraining is the experiment
[`ml/experiments/2026-11-16-move-recall/`](../../../ml/experiments/2026-11-16-move-recall/PLAN.md).
The app grades with the decided rule (`52e9535`), loads per-move weights
since `fd3fe89` and schedules each line at `R*(M)` since 2026-12-07
(section 6.1). Since 2026-12-09 the pass chance follows the revised
grading rule, with mistake limits of 1 and 2 and one retry per missed move
([session grading, section 3.8](../session-grading/session-grading.md#38-pass-chance-and-scheduling));
section 3.3 gives the current targets and keeps the table of the
2026-11-16 rule as historical. Section 7 lists what is still open.

This record answers the unresolved choice in the
[move/line recall proposal](../../open/recall-target-mismatch.md): the
observation model includes line length and per-move behavior explicitly.

## 2. Terms

| Term | Definition |
|---|---|
| `M` | Player moves in the line, as in the session grading record. |
| `k` | Mistakes in a review: player moves whose first attempt was wrong and whose one retry was right. |
| `L(M)` | Mistake limit: 1 for `M ≤ 8`, 2 for 9 or more since 2026-12-09 ([session grading, section 3.2](../session-grading/session-grading.md#32-mistake-limits-by-line-length)); under the 2026-11-16 rule 0 for `M ≤ 3`, 1 for 4–7, 2 for 8–12, 3 for 13 or more. |
| Per-move recall `R` | FSRS retrievability of one player move of the line: `R(t) = (1 + F·t/S)^(−C)`, `F = 0.9^(−1/C) − 1`. |
| Pass | A review that is not Again: at most `L(M)` mistakes and no wrong retry, i.e. grade Hard, Good or Easy. Training label `grade > 1`. |
| Retry chance `r₂` | The chance that a missed move's one retry is right; `RETRY_CHANCE = 0.5`, a starting value ([session grading, section 3.8](../session-grading/session-grading.md#38-pass-chance-and-scheduling)). |
| Pass chance `p_pass(R, M)` | `Σ_{k=0..L(M)} C(M,k) ((1−R)·r₂)^k R^(M−k)`: the chance of at most `L(M)` mistakes, each with a right retry, when each move is recalled independently with probability `R`. Before 2026-12-09 the formula had no `r₂` (retries were always right) and used the 2026-11-16 limits. |
| Accuracy | `(M − k) / M`, the share of moves right on the first attempt. Already exported as `accuracy` ([review dataset, section 2](../review-dataset/record.md)). |
| Per-move target `R*(M)` | The `R` at which `p_pass(R*, M) = 0.9`. |

## 3. Decisions

All decided 2026-11-16.

### 3.1 FSRS memory is the only hidden memory model

The simulator keeps only the FSRS-6 hidden memory
(`ml/tempo_ml/simulator/memory/fsrs.py`) and becomes its default. The
multiplicative memory model, its configs and tests are removed; the
2026-11-13 experiment that used it stays as a historical record, and the
code stays retrievable from Git at the commit that removes it.

Rationale: one memory model to keep consistent with the new grading rule.
FSRS memory updates by grade, so the open question of how memory changes
after a passed review with mistakes
([session grading, section 6.1](../session-grading/session-grading.md#61-memory-update-for-a-passed-review-with-mistakes))
has an answer there: Hard, Good and Easy are successes with their grade's
update; only Again is a lapse.

### 3.2 FSRS recall means one move

FSRS weights fitted by the new arms (section 3.4) describe the recall of
one player move. The chance of passing a line is derived from it with
`p_pass(R, M)`.

Rationale: under the new grading rule the line pass chance has a shape the
FSRS forgetting curve cannot draw, while per-move recall has exactly that
shape. Design arithmetic for one player (C = 0.5, S = 10 days, 0–40 days;
[evidence script](evidence/2026-11-16-pass-chance-arithmetic/pass_chance_arithmetic.py),
part 2):

| Curve fitted by one FSRS curve | 3 moves | 6 moves | 10 moves | 14 moves |
|---|---|---|---|---|
| No-mistake chance `R^M` (earlier rule) | exact, C = 1.5 | exact, C = 3.0 | exact, C = 5.0 | exact, C = 7.0 |
| New-rule pass chance | exact | max error 0.051 | max error 0.086 | max error 0.112 |
| Per-move recall | exact, C = 0.5 | exact, C = 0.5 | exact, C = 0.5 | exact, C = 0.5 |

The "new-rule" row is the 2026-11-16 rule; it was not recomputed for the
rule of 2026-12-09, whose pass chance is a sum of the same kind and equally
not an FSRS curve.

Under the earlier rule the shape fits but the decay grows with line length,
so one set of weights cannot fit all lengths. Under the new rule a single
FSRS curve fitted to all four lengths at once misses by up to 0.136 (the
decay reaches its bound of 20); FSRS recall followed by `p_pass` recovers
S = 10 and C = 0.5 with no error. This is arithmetic under the binomial
assumption, not a measurement.

### 3.3 The scheduler targets a 0.9 pass chance

A line is due when its pass chance falls to 0.9:
`p_pass(R, M) = 0.9`, i.e. when per-move recall falls to `R*(M)`. The
target does not depend on the player or the weights, so `R*(M)` is a fixed
table. The app's displayed recall becomes the pass chance
`p_pass(R, M)`; `target_recall` stays 0.9. The owner kept the 0.9 target
when the pass chance gained the retry chance on 2026-12-09
([session grading, section 3.8](../session-grading/session-grading.md#38-pass-chance-and-scheduling)).

**Current table (since 2026-12-09).** `R*(M)`, the pass chance at
`R = 0.9` and the interval for stability `S = 10` days, for the lengths of
the 1,466 learnable lines, with `r₂ = 0.5`; design arithmetic copied from
[session grading, section 8.6](../session-grading/session-grading.md#86-the-current-rule-in-numbers-design-arithmetic),
whose script computes it:

| M | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `L(M)` | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| `R*(M)` | 0.9599 | 0.9665 | 0.9713 | 0.9749 | 0.9768 | 0.9791 | 0.9810 | 0.9825 | 0.9839 | 0.9850 | 0.9883 |
| Pass chance at `R` = 0.9 | 0.755 | 0.709 | 0.664 | 0.622 | 0.624 | 0.591 | 0.559 | 0.528 | 0.499 | 0.471 | 0.371 |
| Days (C = 0.5, S = 10) | 3.6 | 3.0 | 2.6 | 2.2 | 2.1 | 1.8 | 1.7 | 1.5 | 1.4 | 1.3 | 1.0 |
| Days (`w20` = 0.119761, S = 10) | 2.89 | 2.33 | 1.95 | 1.68 | 1.54 | 1.37 | 1.23 | 1.12 | 1.03 | 0.95 | 0.73 |
| Learnable lines | 485 | 304 | 234 | 153 | 114 | 113 | 27 | 16 | 14 | 5 | 1 |

The learnable-line row is measured in the catalog of 2026-12-23
([session grading, section 3.2](../session-grading/session-grading.md#32-mistake-limits-by-line-length)).
`R*` is 0.8000, 0.9000, 0.9332 and 0.9499 for 1 to 4 moves, lengths no
learnable line has. The target now rises with every extra move, also
where the limit rises from 8 to 9 moves (0.9749 to 0.9768), so the
sawtooth of the historical table is gone. The 8-move line, the longest with
limit 1, still has a lower pass chance at the same recall than both
neighbours: 0.622 at 8 against 0.664 at 7 and 0.624 at 9. Every line is due at a per-move recall
between 0.96 and 0.99, so lines are due several times sooner than under the
2026-11-16 rule: 2.89 days against 12.1 on 5-move lines and 1.68 against
19.6 on 8-move lines, under the decay `w20` = 0.119761 (below the table).

**Historical table (2026-11-16 rule, until 2026-12-09).** Limits 0/1/2/3
and no retry chance, over the catalog before the 2026-12-08 rebuild.
`R*(M)` and the interval it gave for the example player
([evidence script](evidence/2026-11-16-pass-chance-arithmetic/pass_chance_arithmetic.py),
part 1; design arithmetic):

| M | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `L(M)` | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 3 | 3 | 3 |
| `R*(M)` | 0.9000 | 0.9487 | 0.9655 | 0.8574 | 0.8878 | 0.9074 | 0.9212 | 0.8531 | 0.8705 | 0.8842 | 0.8952 | 0.9043 | 0.8584 | 0.8691 | 0.8994 |
| Days (C = 0.5, S = 10) | 10.0 | 4.7 | 3.1 | 15.4 | 11.5 | 9.1 | 7.6 | 15.9 | 13.6 | 11.9 | 10.6 | 9.5 | 15.2 | 13.8 | 10.1 |
| Days (`w20` = 0.119761, S = 10) | 10.0 | 3.9 | 2.4 | 18.5 | 12.1 | 8.9 | 7.0 | 19.6 | 15.5 | 12.7 | 10.8 | 9.3 | 18.3 | 15.8 | 10.1 |
| Pass chance at `R` = 0.9 | 0.900 | 0.810 | 0.729 | 0.948 | 0.919 | 0.886 | 0.850 | 0.962 | 0.947 | 0.930 | 0.910 | 0.889 | 0.966 | 0.956 | 0.902 |
| Catalog lines | – | – | 164 | 601 | 574 | 481 | 344 | 218 | 146 | 98 | 45 | 21 | 19 | 7 | 1 |

The pass-chance row of the historical table is the same script's part 1 output (column "pass
chance at R = 0.9"), reproduced on 2026-11-25. The catalog row is the
measured count of lines per length in `backend/tempo_demo.sqlite`
([session grading, section 8.1](../session-grading/session-grading.md#81-catalog-line-lengths-measured));
the catalog has no 1- or 2-move lines and no lines of 15 to 17 moves.

The example decay `C = 0.5` is not the app's. The rows "Days (`w20` =
0.119761)" use the decay of the weights the app loaded from `fd3fe89`
(2026-11-17) to 2026-12-12, the A1c-pass fit in `backend/fitted_global.csv`,
with the same `S = 10`
([evidence script](evidence/2026-12-04-clustering-and-app-decay/clustering_and_app_decay.py),
part 2; design arithmetic, 2026-12-04). The refit the app loads since
2026-12-12 has `w20 = 0.117834`, which changes these intervals by at most
0.01 day
([refit record, result 3](../../../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md#results)).
Every decay puts a line due at the same per-move recall `R*(M)`; the decay
changes only how many days that takes.

Rationale: the team's 90% target keeps its meaning, a 90% chance to pass
the line under the current grading rule. The binomial assumption is used
only here; real reviews can check it directly (section 7.3).

**INVARIANT:** weights fitted on per-move recall and the `R*(M)` scheduler
ship together. Per-move weights in a line-level scheduler, as in the app
until 2026-12-07, scheduled 3-move lines at a pass chance of 0.729 and 14-move lines at 0.956
under the 2026-11-16 rule (the historical pass-chance row above), and under
the current rule would schedule every learnable line at 0.371 to 0.755
(the current pass-chance row); line-level weights, such as the
`backend/fitted_global.csv` shipped before `fd3fe89`, in the new scheduler
are equally wrong. A weights file records which recall it means. The app
meets this invariant since 2026-12-07 (section 6.1).

### 3.4 Training arms

Every arm uses FSRS memory, the new grading rule, the current catalog, the
app's clock (whole elapsed days of real timestamps) and the same FSRS state
replay by grade. Arms differ only in the training target and the link from
FSRS recall to the pass chance.

| Arm | Trainer | Target | FSRS recall means | Predicted pass chance | Role |
|---|---|---|---|---|---|
| A1 | py-fsrs Optimizer | pass/fail | the line | `R` | Line-level baseline, the app's current training path |
| A1c | shared trainer | pass/fail | the line | `R` | Line-level baseline on the shared trainer |
| A1c-acc | shared trainer | accuracy | one move | `p_pass(R, M)` | Approach 1 in [Training approaches](approaches.md#3-approach-1-accuracy-target) |
| A1c-pass | shared trainer | pass/fail | one move | `p_pass(R, M)` | Approach 2 in [Training approaches](approaches.md#4-approach-2-pass-chance-target) |

Both per-move approaches are trained; neither is chosen before the results.
py-fsrs cannot train either per-move arm because its loss is fixed. Training
runs on the university cluster through Slurm, with three generated
populations (seeds) of 300 players and 60 test and 60 hold-out players
each; the experiment's `PLAN.md` fixes the protocol before it runs.

### 3.5 Evaluation follows the pass meaning

All arms are scored against the same quantities so that they are comparable:

- **Pass predictions:** each arm's predicted pass chance against the
  `grade > 1` labels (log-loss, Brier, calibration, AUC) and against the
  hidden pass chance `p_pass(R_true, M)`, computed from the hidden per-move
  recall already in `ground_truth.csv` (`retrievability`).
- **Days metric:** true days are the days until the hidden pass chance
  falls to 0.9, `S/F · (R*(M)^(−1/C) − 1)` with the client's hidden S and C.
  A per-move arm predicts the same expression with its fitted S and decay;
  a line-level arm predicts its fitted S. This replaces
  `0.9^(1/M)` in the current `evaluate.days.true_days`
  ([FSRS training, days metric](../fsrs-training/fsrs-training.md#days-metric)),
  which assumes the no-mistake rule.

Days results under the new rule are not comparable with the 2026-11-13 and
2026-11-14 experiments, whose true days used the no-mistake meaning.

## 4. Simulator assumption

The simulator draws every player move of a review with the same per-move
recall `R` of the line, independently
(`SyntheticClient.review`, `ml/tempo_ml/simulator/clients.py`). So the
binomial `p_pass` is exact in simulation by construction. Real players may
make mistakes in clusters, for example after forgetting a branch point.
At a given mean per-move recall, clustering moves reviews towards no
mistakes and towards many. For lines that allow a mistake (4 moves or more)
`p_pass` then overstates the pass chance; for lines of up to 3 moves, which
allow none, it understates it. In one model of clustering, a beta-binomial
mistake count with intra-review correlation 0.05, at `R = 0.9`: 14 moves
0.956 binomial against 0.910 clustered, 6 moves 0.886 against 0.867, and
3 moves 0.729 against 0.741
([evidence script](evidence/2026-12-04-clustering-and-app-decay/clustering_and_app_decay.py),
part 1; design arithmetic). These numbers use the 2026-11-16 limits without
a retry chance; clustering was not recomputed under the current rule.
Simulation therefore cannot show how well either per-move approach handles
real players; section 7.3 says how to check it.

## 5. Rejected alternatives

| Alternative | Why not taken |
|---|---|
| Keep line-level FSRS on pass/fail only (A1, A1c) | The new-rule pass curve has a shape FSRS cannot draw (section 3.2). Kept as baselines. |
| Choose the grading rule so that the pass chance equals per-move recall | No mistake-count rule does it: the binomial tail is steeper than the identity. Near R = 0.9 the 2026-11-16 limits came close (pass chance 0.886, 0.930, 0.956 for 6, 10, 14 moves), but not at 0.8 (0.655, 0.678, 0.698) or 0.98. With the retry chance of 2026-12-09 the pass chance is far below `R` (0.709, 0.591, 0.471 at `R = 0.9`). |
| Schedule on 90% per-move recall | Changes the meaning of the team's 90% target from passing the line to recalling a move. Not taken. |
| Train only one of the two per-move approaches | Their trade-off depends on whether real mistakes cluster, which simulation cannot show (section 4). Both are trained. |

## 6. Implementation targets

The ML rows were implemented on 2026-11-16: `ml/tempo_ml/pass_chance.py`
(`mistake_limit`, `p_pass`, `per_move_target`), the arms of
`tempo_ml.fsrs.train` (`--arm line | pass | accuracy | true-recall`), the
link-aware scoring in `evaluate/metrics.py` and the days metric in
`evaluate/days.py`. The reference `p_pass` and `R*(M)` for the app are
`pass_chance.py` and its tests in `ml/tests/test_metrics.py` (enumeration
of all outcomes, and the section 3.3 table). Of the app rows, the grading
rule and browser timing landed in `52e9535`. Per-line scheduling at `R*(M)`
and the displayed pass chance are implemented (section 6.1).

| Work | Owner |
|---|---|
| Simulator: new grading rule, lapse only on Again, FSRS memory only ([session grading, section 5.1](../session-grading/session-grading.md#51-simulator-mltempo_mlsimulator)) | ML |
| Training: per-move link `p_pass(R, M)` and the accuracy target in the shared trainer; `R*(M)` and the days metric in `evaluate/` | ML |
| Retraining of the four arms on the cluster as a new dated experiment | ML |
| A reference `p_pass` and `R*(M)` implementation with test vectors for the app | ML |
| App: per-line scheduling at `R*(M)` (for example one py-fsrs `Scheduler` per line length with `desired_retention = R*(M)`), the line's `M` in `schedule_review` and `memory`, displayed recall as `p_pass` | App team |
| App: the new grading rule and browser timing ([session grading, section 5.3](../session-grading/session-grading.md#53-app-backend-frontend)) | App team |

The app changes for scheduling are needed only if a per-move arm is chosen
for the shipped weights.

### 6.1 Per-line scheduling in the app (2026-12-07)

From `fd3fe89` (2026-11-17) to 2026-12-12 the web and terminal demos
loaded the per-move A1c-pass fit of seed 20261111 as
`backend/fitted_global.csv`; its 21 values equal
[`results/seed-20261111/A1c-pass/fsrs6_general_parameters.json`](../../../ml/experiments/2026-11-16-move-recall/results/seed-20261111/A1c-pass/fsrs6_general_parameters.json),
whose `recall_means` is `one move`. Since 2026-12-12 they load the refit of
the 2026-12-09 experiment, attempt 1, whose 21 values equal
[`results/refit/fsrs6_general_parameters.json`](../../../ml/experiments/2026-12-09-retrain-revised-rule/results/refit/fsrs6_general_parameters.json),
also `recall_means` `one move` (section 7.4). Until this change the app built one
py-fsrs `Scheduler` with the default `desired_retention` of 0.9 for every
line, so a line was due when its per-move recall fell to 0.9: a pass chance
of 0.729 for 3-move lines and 0.956 for 14-move lines (section 3.3).

What the app does now (`backend/ml_engine.py`):

- `p_pass` and `per_move_target` follow `ml/tempo_ml/pass_chance.py` in the
  standard library; `backend/tests/test_line_scheduling.py` checks them
  against the section 3.3 table.
- `schedule_review` takes the review's `M` and uses a copy of the
  scheduler, with the same weights and settings, whose `desired_retention`
  is `R*(M)`. A line is due when its pass chance falls to 0.9. Stability and
  difficulty do not depend on the target, so only the date changes.
- `M` is the number of moves the player plays in that review, from the line
  and the side chosen for it: White counts odd plies, Black even plies, Both
  every ply, as in the
  [session grading rule](../session-grading/session-grading.md). Progress
  stays per line, learned from the family's side
  ([decision 4](../catalog-data/catalog-data.md#4-progress-stays-per-line),
  confirmed on 2026-12-07); taking `M` from the review played does not
  depend on it.
- Due dates already stored are not recomputed. A line moves to its own
  target at its next review.
- `POST /api/repertoire` gives each line its `moves` (`M` for the side of
  its last review, the family side before any review), its `mistake_limit`
  `L(M)`, its per-move `recall` and its `pass_chance` `p_pass(R, M)`; the
  top-level `target_recall` is the 0.9 pass-chance target.
- The browser shows the pass chance, not per-move recall, against 0.9: the
  recall ring, the memory bar, "chance to pass now", the due texts and the
  chance before a review. `passChance` in `frontend/src/lib/memory.ts`
  recomputes it each minute from the live recall, so every line is due when
  its shown chance reaches 90%. The per-move recall stays in the API.

Changed on 2026-12-09: the app's `p_pass` now follows the
[session grading record, section 3.8](../session-grading/session-grading.md#38-pass-chance-and-scheduling):
limits 1 (up to 8 moves) and 2 (9 or more), and each missed move counts
only with a right retry, chance `RETRY_CHANCE = 0.5`. The target stays a
0.9 pass chance, so `R*(M)` rises to 0.96–0.99 for catalog lengths and
lines are due far sooner. `POST /api/repertoire` sends `retry_chance`,
which the browser's `passChance` uses. The same day
`ml/tempo_ml/pass_chance.py`, the simulator, training's pass arm and the
evaluation's hidden pass chance and days metric followed, so the app and
`tempo_ml` agree again. The section 3.3 table, its days row and the
example in [Training approaches](approaches.md) were computed with the
earlier formula and are historical; under the new one the 6-move example
(`C = 0.5`, `S = 10`) is due after 3.0 days instead of 9.1
(`ml/tests/test_metrics.py`). The current values are the section 3.3
current table, added the same day.

## 7. Open items

### 7.1 Loss weighting for the accuracy target

Decided 2026-11-16: weighted by `M`, which equals the binomial likelihood of
`k`, so every move counts the same. See
[Training approaches](approaches.md#3-approach-1-accuracy-target).

### 7.2 Reference arms

Decided 2026-11-16 and part of the experiment: a simulator-only arm A1c-R
trained on the hidden per-move recall (an upper reference for the per-move
curve, as B1 was for the line-level curve), and a reduced-data run (the
first 60 of 180 days), where the two approaches are expected to differ most.

### 7.3 Checking the binomial assumption on real reviews

Once the app records `M` and `k`
([session grading, section 6.3](../session-grading/session-grading.md#63-exported-inputs)):
compare the observed pass rate of reviews at their due date with 0.9 by
line length, and the distribution of `k` with the binomial at the fitted
`R`. If mistakes cluster, correct `R*(M)` from data; the per-move weights
need not change.

### 7.4 Which weights ship

A team decision. Input from the retraining (section 8): either per-move
arm, not a line-level arm; the two per-move arms did not differ on
simulated clients. From `fd3fe89` (2026-11-17) to 2026-12-12 the demos
loaded the per-move A1c-pass fit of seed 20261111, fitted under the rule of
2026-11-16; since the change of section 6.1 the scheduler matches per-move
weights.

**Since 2026-12-12 the app loads the refit of the
[2026-12-09 experiment](../../../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md),
attempt 1 (seed 20261111)**, the per-move pass arm fitted on simulated
players graded by the rule of 2026-12-09. Decision state: on 2026-12-11 and
12 the ML owner proposed this refit in the team chat; Krunal agreed and
asked which refit; the ML owner answered the first (seed 20261111), and
Krunal replaced `backend/fitted_global.csv` in `d64931c`.

Reasons on record, all on simulated players:

- It was fitted under the grading rule of 2026-12-09, which the app uses;
  the A1c-pass fit was fitted under the earlier rule.
- It predicts the pass chance better on players it never saw: log-loss
  difference refit minus A1c-pass −0.0115 on test and on hold-out players,
  calibration error 0.017 against 0.060 on test players
  ([refit record, results 1–4](../../../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md#results)).
- In the [review-load experiment](../../../ml/experiments/2026-12-10-review-load/2026-12-10-review-load.md#results),
  results 5 and 6: on seed 20261121, whose players the refit never saw, it
  changes total reviews by +0.1% (−2.4 to +2.7) and readiness by −0.5
  points (−0.6 to −0.4); in the six worlds by −2.2% to +2.6% and −0.4 to
  −0.5 points. It under-predicts the pass chance at reviews after a line's
  first by +4.6 to +5.9 points on seed 20261121, against +6.1 to +7.9 for
  the A1c-pass fit.

Caveats:

- Simulated players only, from an exploratory investigation; nothing is
  measured on people.
- Six of its 21 weights sit at a bound of py-fsrs, against one for the
  A1c-pass fit ([FSRS memory record, section 8](../fsrs-memory/fsrs-memory.md#8-the-21-weights-and-what-fitting-means)
  lists them).
  The two attempts' refits differ widely in w4, w5, w17 and w18 though
  they score alike, so the simulated histories do not pin those weights
  down ([refit record, result 5](../../../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md#results)).
- With w4 = 1.350391 and w5 = 0.150116 a first review graded Good or Easy
  gives difficulty 1.0, the minimum, and Again or Hard 1.35 or 1.19
  ([FSRS memory record, section 4](../fsrs-memory/fsrs-memory.md#4-the-first-review)).
- It costs about half a point of readiness in that simulation (result 5
  above).
- Its w17 = 0 does not come from the players' memory but from a
  difference between the simulator and FSRS-6: in the app a second pass on
  the same day leaves the due date where it was, or the next day for a
  line below 1 day of stability (section 7.5).

### 7.5 Same-day reviews and w17 = 0

On 2026-12-13 Krunal reported in the team chat that with the refit a line
reviewed again on the same day stays due the next day, even after 10 to 15
Easy reviews in a row. Exploratory probe, 2026-12-13
([evidence script](evidence/2026-12-13-same-day-weights/same_day_weights.py),
[its output](evidence/2026-12-13-same-day-weights/same_day_weights.txt)):

- **Not missing data.** 22,397 of the 114,921 reviews in the refit's
  training data come less than a day after the previous review of the same
  line. The simulated players' same-day weights are the FSRS-6 defaults
  w17–w19 = 0.5425, 0.0912, 0.0658.
- **The fit prefers w17 = 0.** On the fit clients the refit's loss is
  0.571732 at w17 = 0 and rises to 0.607807 at w17 = 0.5. With w17–w19 held
  at the players' values and the other 18 weights refitted it is 0.580217.
- **The cause is the simulator's lapse floor.** After an Again the
  simulator keeps stability at 1 day or more unless it was already lower
  ([FSRS memory record, section 5.4](../fsrs-memory/fsrs-memory.md#54-the-simulators-lapse-floor));
  FSRS-6, the fitter and py-fsrs have no such floor. With the floor added
  to the fitted model, w17 comes back to 0.544 when started from the
  defaults and to 0.529 when started from 0, and the loss falls to
  0.567256; w18 and w19 then go to about 0. Without the floor the fit
  imitates it: with w17 = 0 and w19 = 0.637647 a same-day Again gives
  S^0.362, a large drop that never goes below 1 day when S was above it,
  as the floor does. w18
  has no effect while w17 = 0, so its bound value 2.0 is not a fitted
  result.
- **In the app.** With w17 = 0, a same-day review graded Hard, Good or Easy
  keeps a stability above 1 day, and so the due date give or take fuzz, and
  raises one below 1 day toward 1 day; an Again shrinks a stability above
  1 day. After a first Again (S = 0.21 days) repeated same-day passes reach
  S = 1 day, due the next day, which is the case Krunal reported. With the app's scheduler a line answered Again or Good and
  then Easy 10 or 15 times on the same day is due after 1 day under the
  refit, and after 1 to 28 days under the A1c-pass fit, by line length.
  The normal queue serves only due lines, at least a day apart, so a
  same-day review happens only when a player starts a review of a chosen
  line ([App & Practice, unresolved Repeating behavior](../app-practice/app-practice.md#unresolved-repeating-behavior)).

Decision state: no change was decided, and the shipped weights remain. In the chat on 2026-12-13 the ML owner
described the present behaviour (a same-day pass keeps the due date, an
Again brings the line back the next day, an early review on a later day
counts with less gain) and asked whether early reviews should count for
scheduling at all; Krunal answered that the present behaviour is fine for
now. Open: whether the simulator keeps its lapse floor or the fitted model
gets one, before the next refit; whether chosen-line reviews update the
schedule stays with the App & Practice decision.

Scope: one training population (seed 20261111), its fit split, simulated
players only; attempt 2's refit (seed 20261121) has w17 = 0.134 and was not
probed. The output was produced on 2026-12-13 from `d64931c` plus the
evidence script, on CPU; it prints its own versions.

## 8. Results (2026-11-16)

The [move-recall experiment](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md)
trained the four arms of section 3.4 plus the reference A1c-R on three
simulated populations. Per-move recall predicted the pass outcome better
than line-level recall in every population and on hold-out: against a
perfect predictor the per-move arms closed 80–81% of the gap from the
FSRS-6 defaults, the line-level arms 33–34%. A1c-pass and A1c-acc did not
differ, also with 60 of 180 days of history, so the expectation in
[training approaches, section 6](approaches.md#6-expectations-and-how-they-are-tested)
was not borne out. The line-level arms predicted about the same pass rate
for every line length, while the observed rate jumps where one more mistake
is allowed; the per-move arms followed it. Numbers, attempts and limits are
in the run's summary; simulated clients only.

## 9. Page figures

The four figures and four slide faces of the page
([`index.md`](index.md)) are inline SVG fragments in
`docs/site/fragments/move-recall/`, written by
[`draw_figures.py`](draw_figures.py) and switched between a wide and a
narrow drawing by [`move-recall.css`](move-recall.css). The script reads the
section 3.3 current table of this record (since 2026-12-09; before, the
historical table), recomputes every value it draws with `p_pass`, including
`r₂ = 0.5`, and the FSRS forgetting curve of the example player
(section 3.2), and stops when a value differs from the table. Figure 3
draws the no-mistake chance `R^M` of the earlier rule and needs no
table. Regenerate from the
repository root after changing the table or the script:

```text
python3 -I docs/topics/move-recall/draw_figures.py          # writes the fragments
python3 -I docs/topics/move-recall/draw_figures.py --check  # exits 1 when a fragment on disk differs
```

The figures are design arithmetic, not measurements; the generator adds no
data.
