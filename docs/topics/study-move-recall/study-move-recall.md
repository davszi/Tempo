# Study: line-level versus per-move recall

## 1. Scope and status

This record holds the facts behind the study page
[Line-level or per-move recall](index.md). The page explains the
move-recall experiment
[`ml/experiments/2026-11-16-move-recall/`](../../../ml/experiments/2026-11-16-move-recall/SUMMARY.md):
its question, which parts were confirmatory, its setup, its results, what
the app took from it and what it leaves open.

The experiment directory is the evidence and stays authoritative: its
[`PLAN.md`](../../../ml/experiments/2026-11-16-move-recall/PLAN.md) (fixed
before the run), [`SUMMARY.md`](../../../ml/experiments/2026-11-16-move-recall/SUMMARY.md)
and [`results/`](../../../ml/experiments/2026-11-16-move-recall/results/tables.md).
This record copies no new measurement; every number below cites the file and
line it comes from. Nothing was rerun for this record or its page.

The concepts the study uses, per-move recall `R`, the mistake limit `L(M)`
and the pass chance `p_pass(R, M)`, are owned by the
[move recall record](../move-recall/move-recall.md#2-terms) and taught on
the page *From one move to a line* (`move-recall.html`). The grading rule is
owned by the [session grading record](../session-grading/session-grading.md).

**Status (2026-11-25).** The experiment ran on 2026-11-16; its summary was
written on 2026-11-17 (`SUMMARY.md`, lines 3–6). **Everything in it is
simulated players; nothing is measured on people** (`SUMMARY.md`, lines
8–10). Its summary says the experiment is not complete until the person
decides whether the 17 MB of datasets stay outside Git (`SUMMARY.md`, Run
output, lines 144–147).

## 2. Question and kinds of result

**Arc question.** Under the decided grading rule, a review passes with at
most `L(M)` mistakes. Does an FSRS model whose recall means one move
(per-move) predict the pass outcome better than one whose recall means the
whole line (line-level), and which per-move training approach should be
used? (`PLAN.md`, Question and motivation, lines 7–22.)

The motivation is design arithmetic in the move recall record: one
line-level FSRS curve fitted to four line lengths at once misses the
new-rule pass chance by up to 0.136, while FSRS recall of one move followed
by `p_pass(R, M)` fits it with no error (`PLAN.md`, lines 10–13; move recall
record, [section 3.2](../move-recall/move-recall.md#32-fsrs-recall-means-one-move)).
That is arithmetic under the binomial assumption, not a measurement.

**Confirmatory questions** (`PLAN.md`, lines 16–26), with comparisons,
metric and bar fixed before any result:

| Question | Comparison (a → b) | Asks |
|---|---|---|
| Q1, meaning of R | A1c → A1c-pass | Does a per-move model predict the pass outcome better than the line-level model, everything else equal? |
| Q2, training target | A1c-pass → A1c-acc | Does the accuracy target predict better than pass/fail through `p_pass`? Also with only the first 60 days of history. |
| Q3, trainer | A1 → A1c | Do the official py-fsrs Optimizer and the shared trainer differ when both use the app clock? |

**Exploratory** (`PLAN.md`, lines 25–26): per-archetype results, the days
metric, move-recall error, the A1c-R reference, personalisation. The
pass rate by line length and the perfect-predictor gap scale were added
after the run by `compare.py` version 2 (`SUMMARY.md`, Attempts, row 7,
line 96; Gap closed on the planned scale, lines 67–71); they are exploratory
too.

**Metric** (`PLAN.md`, Metrics and analysis, lines 72–76): log-loss of the
predicted pass chance against pass/fail on the test players' tested
reviews; lower is better.

**The bar** (`PLAN.md`, lines 78–84). Per test player, the mean log-loss
difference between the two arms over that player's reviews. A difference is
**established** when (a) the 95 % interval of a paired bootstrap over
players (2,000 resamples, test players of all three populations pooled)
excludes 0, and (b) the per-population differences have the same sign in
all three populations. (a) without (b) is **inconclusive**; otherwise **no
difference shown**. The bar is not changed after results.

## 3. Setup

**Arms** (`PLAN.md`, Arms, lines 34–53; move recall record,
[section 3.4](../move-recall/move-recall.md#34-training-arms)):

| Arm | Trainer | Trained on | R means | Predicted pass chance | Role |
|---|---|---|---|---|---|
| A1 | py-fsrs 6.3.2 Optimizer, defaults, CPU | pass/fail | the line | `R` | line-level baseline; the app's training path |
| A1c | shared trainer: L-BFGS-B, torch gradients, A100 | pass/fail | the line | `R` | line-level baseline on the shared trainer |
| A1c-pass | shared trainer | pass/fail through `p_pass(R, M)` | one move | `p_pass(R, M)` | per-move, approach 2 |
| A1c-acc | shared trainer | accuracy `(M − k)/M`, weighted by `M` | one move | `p_pass(R, M)` | per-move, approach 1 |
| A1c-R | shared trainer | hidden per-move recall, weighted by `M` | one move | `p_pass(R, M)` | simulator-only reference |

Shared to all arms (`PLAN.md`, lines 34–37, 47–48): FSRS-6 hidden memory,
the decided grading rule, the current catalog (2,719 lines; `SUMMARY.md`,
line 76), the app clock (whole elapsed days), start at the FSRS-6 defaults,
split by archetype with seed 7 (fit 70 %, validation 10 %, test 20 %),
`maxiter = 2000`, `ftol = 1e-12`, `gtol = 1e-7`, personalisation skipped.

"Trainer" in Q3 is a package of differences, not one setting: optimizer,
gradients, py-fsrs's own state replay with learning steps, and py-fsrs's
64-review cap per card (`PLAN.md`, lines 50–53).

**Data** (`PLAN.md`, Data, lines 55–68; `SUMMARY.md`, lines 73–80):

| Set | Seeds | Simulated players | Use |
|---|---|---|---|
| Train | 20261111, 20261121, 20261131 | 300 per population (100 per archetype), 180 days | fit / validation / test split |
| Hold-out | 20261112, 20261122, 20261132 | 60 new players per population, 180 days | second evaluation of each population's weights |
| Reduced | the train seeds | the same 300 players, first 60 days | Q2 with less history; scored on the full 180-day test players |

The 60-day data were checked to be a per-player prefix of the full data
(`SUMMARY.md`, lines 78–79). A1c-pass of seed 20261111 was fitted on 210
players and 25,798 reviews
([`results/seed-20261111/A1c-pass/fsrs6_general_parameters.json`](../../../ml/experiments/2026-11-16-move-recall/results/seed-20261111/A1c-pass/fsrs6_general_parameters.json),
`trained_on`). Fits: 3 populations × 5 arms + 3 × 3 reduced arms = 24
(`PLAN.md`, line 68).

Scored: test players of the three populations, 22,851 reviews, 92.7 %
passed; hold-out 180 new players, 22,703 reviews (`SUMMARY.md`, Results,
lines 14–16). The paired comparisons pool 180 test players
([`results/scores.json`](../../../ml/experiments/2026-11-16-move-recall/results/scores.json),
`comparisons[].clients`). Each simulated player has its own 21 FSRS weights
(`SUMMARY.md`, lines 45–46).

**Run and validity checks** (`SUMMARY.md`, Arms, data and settings, lines
82–84; Attempts, lines 88–96; Source and environment, lines 125–127):

- All 21 shared-trainer fits converged, 107–1,041 iterations, largest
  projected gradient 5.9e-4 against a bar of 1e-3.
- Slurm job 39789 on one A100 for 47 min 12 s, 0.8 of the agreed 3 A100-hours,
  plus 2 min 51 s of CPU-only jobs.
- A1 failed twice for environment reasons (package not on the path, then
  py-fsrs's `optimizer` extra missing) and succeeded on the third attempt.
- Scores recomputed locally from the saved weights matched the cluster's
  within 6e-17; 45 dataset hashes matched.

## 4. Results

### 4.1 Headline: log-loss and gap closed

Mean over the three populations, test players unless stated
([`results/tables.md`](../../../ml/experiments/2026-11-16-move-recall/results/tables.md),
lines 5–13 and 20–26; `SUMMARY.md`, lines 20–28):

| Arm | Test log-loss | Hold-out log-loss | Gap closed, test | Gap closed, hold-out | RMSE vs hidden pass chance | AUC |
|---|---|---|---|---|---|---|
| Untrained FSRS-6 defaults | 0.2123 | 0.2202 | 0 % by definition | 0 % by definition | 0.0773 | 0.832 |
| A1 (line) | 0.2033 | 0.2115 | 32.7 % | 29.9 % | 0.0642 | 0.836 |
| A1c (line) | 0.2029 | 0.2112 | 34.0 % | 30.9 % | 0.0628 | 0.835 |
| A1c-pass (per move) | 0.1902 | 0.1980 | 80.4 % | 76.2 % | 0.0415 | 0.868 |
| A1c-acc (per move) | 0.1900 | 0.1982 | 81.0 % | 75.4 % | 0.0417 | 0.868 |
| A1c-R (per move, hidden truth) | 0.1898 | 0.1982 | 81.8 % | 75.6 % | 0.0405 | 0.868 |
| Perfect predictor (hidden pass chance) | 0.1848 | 0.1910 | 100 % by definition | 100 % by definition | 0 | 0.878 |

Gap closed = `(defaults − arm) / (defaults − perfect)` in mean log-loss
(`results/tables.md`, line 18). In words: the line-level arms close 33–34 %
of the gap from the defaults to the perfect predictor, the per-move arms
80–81 % (hold-out 30–31 % and 75–76 %) (`SUMMARY.md`, lines 41–46). The
remaining gap is player variation: every simulated player has its own 21
weights and one shared set cannot match them all (`SUMMARY.md`, lines
44–46).

### 4.2 Verdicts on the confirmatory questions

Change in test log-loss b − a; negative favours b
([`results/tables.md`](../../../ml/experiments/2026-11-16-move-recall/results/tables.md),
lines 49–54; `SUMMARY.md`, lines 32–37):

| Question | a → b | Mean difference | 95 % interval | Per population (20261111, 20261121, 20261131) | Verdict |
|---|---|---|---|---|---|
| Q1 meaning of R | A1c → A1c-pass | −0.0121 | [−0.0143, −0.0099] | −0.0129, −0.0125, −0.0107 | established |
| Q2 training target | A1c-pass → A1c-acc | −0.0002 | [−0.0004, +0.0001] | −0.0003, −0.0003, +0.0000 | no difference shown |
| Q2, first 60 days only | A1c-pass (60 d) → A1c-acc (60 d) | −0.0000 | [−0.0004, +0.0003] | +0.0003, −0.0006, +0.0001 | no difference shown |
| Q3 trainer | A1 → A1c | −0.0003 | [−0.0006, −0.0000] | −0.0003, −0.0007, +0.0001 | inconclusive |

What they establish, on these simulated players (`SUMMARY.md`, lines
39–53): per-move recall predicts the pass outcome better than line-level
recall in all three populations and on hold-out; the two per-move targets
are equivalent here, also with a third of the history, so the expectation
that the accuracy target would fit better, and more so with less data
([training approaches, section 6](../move-recall/approaches.md#6-expectations-and-how-they-are-tested)),
was not borne out; the trainer difference of 0.0003 changes sign between
populations, inconclusive by the bar and small in any case.

Reduced-data log-loss, test mean (`results/tables.md`, lines 14–16): A1c
0.2036, A1c-pass 0.1905, A1c-acc 0.1905.

### 4.3 Pass rate by line length (exploratory)

Test players of all populations; "moves" are the player's moves in the line,
13 means 13 or more
([`results/tables.md`](../../../ml/experiments/2026-11-16-move-recall/results/tables.md),
lines 33–47):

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
4–7, 2 for 8–12, 3 for 13 or more (move recall record,
[section 2](../move-recall/move-recall.md#2-terms)). The observed rate jumps
up where one more mistake is allowed (at 4, 8 and 13 moves) and falls within
each band as lines get longer. The line-level model predicts almost one rate
for every length (A1c 81 % on 3-move lines, 94–96 % on 4–5); the per-move
arms follow the observed rate (A1c-pass 72 % and 98 % at 3 and 4 moves)
(`SUMMARY.md`, lines 55–59). A1c-acc lies within 0.3 percentage points of
A1c-pass at every length (largest gap 0.3 at 7 moves, 89.4 % against
89.1 %; computed from the table above for the page).

### 4.4 Timing (exploratory)

Days until the hidden pass chance falls to 0.9, predicted minus true, test
players, mean over populations of the per-population median
([`results/tables.md`](../../../ml/experiments/2026-11-16-move-recall/results/tables.md),
lines 7–13; `SUMMARY.md`, lines 61–65; sign convention in
`ml/tempo_ml/evaluate/days.py`, lines 1–2: negative means the review would
come too early):

| Arm | Median absolute error (days) | Median signed error (days) |
|---|---|---|
| Untrained defaults | 6.42 | not quoted |
| A1 | 8.47 | not quoted |
| A1c | 11.48 | +3.4 |
| A1c-pass | 5.53 | +0.25 |
| A1c-acc | 5.75 | not quoted |
| A1c-R | 6.05 | not quoted |

Training a line-level model lowers its log-loss but worsens its timing; the
per-move arms improve both (`SUMMARY.md`, lines 63–64). Rounded on the
page as 11.5 and 5.5 days, as in `SUMMARY.md`, line 62. **Inference of this
record, not measured:** a line-level model has one decay for all lengths,
so a curve fitted to pass rates averaged over lengths places the 0.9
crossing badly for short and long lines (section 4.3). Days results use the
pass-chance definition of 2026-11-16 and are not comparable with the
2026-11-13 and 2026-11-14 experiments (`SUMMARY.md`, Limits, lines 162–163).

### 4.5 Gap closed on the planned scale

`PLAN.md` defined the gap against A1c-R, `(defaults − arm) / (defaults −
A1c-R)` (`PLAN.md`, lines 86–87). On that scale A1c-pass reaches 98.4 % on
test and 100.8 % on hold-out (`results/tables.md`, line 24): A1c-R is
trained on the hidden per-move recall, not on the pass outcome, so it is not
a ceiling. The summary and this page therefore use the perfect predictor as
the scale (`SUMMARY.md`, lines 67–71).

## 5. What shipped and the unresolved pairing

- `backend/fitted_global.csv` holds the A1c-pass fit of seed 20261111: its
  21 values equal the `parameters` of
  [`results/seed-20261111/A1c-pass/fsrs6_general_parameters.json`](../../../ml/experiments/2026-11-16-move-recall/results/seed-20261111/A1c-pass/fsrs6_general_parameters.json),
  whose header says `"recall_means": "one move"` (compared value by value
  on 2026-11-25 for this record). Commit `fd3fe89` (2026-11-17, "Use the
  per-move FSRS weights in the demo") made the change; the
  [worklog entry of 2026-11-17](../../worklog.md#2026-11-17-record-the-per-move-runtime-weights-in-the-project-context)
  records it.
- The web app (`backend/web.py`, line 191; `backend/hosting.py`, line 31)
  and the terminal demo load that file. `MLEngine` builds a py-fsrs
  `Scheduler` with those weights and the default desired retention
  (`backend/ml_engine.py`, line 89); py-fsrs's default is 0.9, and the app
  reports it as `target_recall` (`backend/ml_engine.py`, lines 167–169).
  So a line is due when the fitted recall falls to 0.9, with no line length
  involved: the scheduler is still line-level
  ([project context, implementation snapshot](../../PROJECT_CONTEXT.md#implementation-snapshot-and-unresolved-differences)).
- The move recall record's invariant says per-move weights and the
  `R*(M)` scheduler ship together
  ([section 3.3](../move-recall/move-recall.md#33-the-scheduler-targets-a-09-pass-chance)).
  Design arithmetic there: per-move weights in the line-level scheduler
  would schedule 3-move lines at a pass chance of 0.729 and 14-move lines at
  0.956; the pass chance at per-move recall 0.9 is 0.886, 0.930 and 0.956 for
  6, 10 and 14 moves (section 5 of that record). These follow from
  `p_pass(0.9, M)` under the binomial assumption; they are not measured.
- The decided scheduler makes a line due at `R*(M)`: 0.9655, 0.9074, 0.8842
  and 0.8691 for 3, 6, 10 and 14 moves (move recall record, section 3.3).
  It is not implemented in the app
  ([section 6](../move-recall/move-recall.md#6-implementation-targets)).
- Which weights ship is a team decision, together with the scheduler
  change; the experiment's input is "either per-move arm, not a line-level
  arm" ([section 7.4](../move-recall/move-recall.md#74-which-weights-ship)).
  The current pairing of per-move weights with the line-level scheduler is
  therefore an unresolved difference, not an accepted choice (project
  context, implementation snapshot).

## 6. Limits

From `SUMMARY.md`, Limits (lines 153–164), unless stated:

- Simulated players only. Moves are recalled independently by construction,
  so `p_pass` is exact in simulation; whether real players' mistakes
  cluster, and which per-move target then suits them, is open (move recall
  record, [section 4](../move-recall/move-recall.md#4-simulator-assumption)
  and [section 7.3](../move-recall/move-recall.md#73-checking-the-binomial-assumption-on-real-reviews)).
- One shared set of weights per arm; personalisation was not run.
- The app schedules on line-level recall; the per-move weights need the
  per-length scheduler (section 5 above).
- Days results are not comparable with the 2026-11-13 and 2026-11-14
  experiments.
- The A1 logs of the failed attempts were overwritten.
- The confirmatory comparisons pool the test players of three populations
  generated from one configuration with different seeds; the hold-out
  players repeat the evaluation, not the fit (`PLAN.md`, lines 57–61).
  **Inference of this record:** agreement across populations shows the
  result is stable to resampling from that configuration, not that it holds
  for differently built players.
- The Q2 tie may not carry over to real players: the two per-move targets
  differ in how they react to clustered mistakes, accuracy keeping `R` as
  the mean move recall but overstating the pass chance, pass/fail keeping
  the pass chance calibrated but losing the per-move meaning of `R`
  ([training approaches, section 5](../move-recall/approaches.md#5-side-by-side)).

## 7. Next

From `SUMMARY.md`, Next (lines 166–171) and Run output (lines 144–151):

- The team decision on which weights ship, and the app's per-length
  scheduler (move recall record, sections 7.4 and 3.3).
- A check of the binomial assumption on real reviews, once the app records
  `M` and `k` (move recall record, section 7.3).
- The kit's step-back review across the three finished experiments
  (2026-11-13, 2026-11-14, 2026-11-16), pending the person's go-ahead.
- The person's decision on whether the datasets stay outside Git; until
  then the experiment is not complete. Cluster copies (3.1 GB on cloud-201)
  await approval for deletion.

The project's next steps across studies are on the page *Direction*
(`direction.html`).

## 8. Page figures

All figures and slide faces on the page are drawn in the page source
(`index.md`, HTML and inline SVG); the page source is their generator. Each
draws only numbers listed in this record, at linear scale, from the files
cited in its section. No script or template writes the page: each chart
mark takes its value from a CSS custom property in `index.md` (`--v`, `--a`,
`--b`, `--x`, `--y`), and the page's stylesheet `study-move-recall.css`
places it on a linear scale. To change a figure, edit those values and this
record together; there is nothing to regenerate.

| Page figure | Data | Source |
|---|---|---|
| Gap closed per arm (chapter *The question and the answer*) | section 4.1 | `results/tables.md`, lines 20–26 |
| The bar as a decision (chapter *Fixed before the run*) | section 2 | `PLAN.md`, lines 78–84 |
| Arms grid (chapter *Setup*) | section 3 | `PLAN.md`, lines 39–45 |
| Interval plot of the verdicts (chapter *Verdicts*) | section 4.2 | `results/tables.md`, lines 49–54 |
| Pass rate by line length (chapter *By line length*) | section 4.3 | `results/tables.md`, lines 35–47 |
| Days error per arm (chapter *Timing*) | section 4.4 | `results/tables.md`, lines 7–13 |
| Pass chance at the due date (chapter *What shipped*) | section 5 | move recall record, sections 3.3 and 5 |
| Evidence matrix (chapter *Limits and next*) | sections 4–7 | this record |
