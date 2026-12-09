# How FSRS models memory in Tempo

## 1. Scope and status

This record owns the explanation of FSRS-6 as Tempo uses it: the memory
state of a line, the forgetting curve, the updates after each grade, how a
due date follows from the target recall, the 21 weights, and how elapsed
time is counted. Other records own the neighbouring subjects:

- how a review is graded: [session grading](../session-grading/session-grading.md);
- per-move recall and the decided 0.9 pass-chance target: [move recall](../move-recall/move-recall.md);
- how the weights are fitted and evaluated: [FSRS training](../fsrs-training/fsrs-training.md);
- FSRS-6 as the hidden memory of simulated players: [synthetic players](../synthetic-clients/record.md#7-offline-simulator-and-hidden-memory);
- the runtime scheduler and its storage: [system architecture](../system-architecture/system-architecture.md#review-scheduling)
  and [App & practice](../app-practice/app-practice.md#memory-displays-and-limits).

Status: implemented. The formulas below are read from the repository code
and from py-fsrs 6.3.2. Every number in section 9 is arithmetic from those
formulas with fixed weights, not a measurement. The weights the app loads
were fitted on synthetic players only; no weights have been fitted to or
checked against real players.

## 2. Where FSRS-6 runs

The same FSRS-6 formulas run in three places:

| Place | Code | Weights | Elapsed time |
|---|---|---|---|
| App scheduler | `backend/ml_engine.py`, `MLEngine`, which calls py-fsrs `Scheduler.review_card` (lines 206–212) | `backend/fitted_global.csv`, loaded by `MLEngine.from_weights_file` (lines 69–92) for the web server (`backend/web.py:191`, `backend/hosting.py:31`) and the terminal demo; py-fsrs defaults when no file is given (lines 94–99) | Whole days for the update; fractional days for the recall the app shows (section 7) |
| Fitter | `ml/tempo_ml/fsrs/model.py` (numpy) and `fsrs/torch_model.py` (exact gradients) | Fitted from review outcomes ([FSRS training](../fsrs-training/fsrs-training.md#fitting-and-state-replay)) | Whole days by default (`clock="app"`, `model.py:222`) |
| Synthetic players' hidden memory | `ml/tempo_ml/simulator/memory/fsrs.py`, `FSRSMemory` | FSRS-6 defaults with log-normal noise per player, w20 set to the player's decay | The simulator's exact time; one-day lapse floor (section 5.4) |

`ml/tempo_ml/fsrs/model.py` states that its formulas, default parameters and
bounds are those of py-fsrs 6.3.2 (`model.py:1-9`).
`ml/tests/test_trainers.py` checks the defaults and bounds
(`test_defaults_and_bounds_match_py_fsrs`, line 23) and every step function
(`test_step_functions_match_py_fsrs`, line 31) against that package.
`backend/requirements.txt` allows `fsrs>=6,<7`; the app environment used for
this record has py-fsrs 6.3.2 installed.

FSRS (Free Spaced Repetition Scheduler) is an open-source algorithm of the
open-spaced-repetition project; py-fsrs is its Python package. In Tempo a
*card* is one line of one player.

## 3. Memory state and the forgetting curve

A card's memory has three quantities:

- **Stability** $S$, in days: the number of days after a review at which
  predicted recall has fallen to 90%.
- **Difficulty** $D$, from 1 to 10: how hard the card is; it scales every
  later stability gain.
- **Retrievability** $R$: the predicted chance of recall now. It is not
  stored; it follows from $S$ and the time $t$ since the last review.

What is recalled depends on the weights. The weights the app loads
(section 8) were fitted with $R$ as the recall of one player move; a line's
pass chance then follows from $R$ and the line's length
([move recall record, 3.2](../move-recall/move-recall.md#32-fsrs-recall-means-one-move)).

The FSRS-6 forgetting curve (`forgetting_curve`, `model.py:59-62`;
`MLEngine.recall_after`, `ml_engine.py:176-183`; `recallNow`,
`frontend/src/lib/memory.ts:22-26`; py-fsrs `get_card_retrievability`,
`scheduler.py:210-234`):

$$R(t, S) = \left(1 + F\,\frac{t}{S}\right)^{-w_{20}}, \qquad F = 0.9^{-1/w_{20}} - 1.$$

$F$ is chosen so that $R(S, S) = 0.9$ for every $S$ and every $w_{20}$.
$R$ depends on $t$ and $S$ only through $t/S$, so every stability gives the
same curve shape stretched in time; $w_{20}$ (the decay) sets that shape.

Predicted recall at multiples of $S$ (arithmetic, `figure-data.json`,
`curve.ruler`):

| $t$ | Weights the app loads ($w_{20}$ = 0.119761) | FSRS-6 defaults ($w_{20}$ = 0.1542) |
|---|---|---|
| $S$ | 90% | 90% |
| $2S$ | 85% | 85% |
| $5S$ | 78% | 76% |
| $10S$ | 72% | 69% |

$F$ is 1.41 with the app's weights and 0.98 with the defaults.

## 4. The first review

The first graded review creates the memory (`initial_stability` and
`initial_difficulty`, `model.py:65-71`; py-fsrs `_initial_stability`,
`_initial_difficulty`, `scheduler.py:662-677`). With grade
$G \in \{1, 2, 3, 4\}$ for Again, Hard, Good, Easy:

$$S_0 = w_{G-1}, \qquad D_0 = \operatorname{clamp}_{[1,10]}\!\left(w_4 - e^{\,w_5 (G-1)} + 1\right).$$

So w0–w3 are the starting stabilities for the four grades, $w_4$ is the
starting difficulty after Again, and $w_5$ sets how fast it falls for better
grades.

| First grade | $S_0$, app weights | $D_0$, app weights | $S_0$, defaults | $D_0$, defaults |
|---|---|---|---|---|
| Again | 0.21 d | 6.18 | 0.21 d | 6.41 |
| Hard | 1.29 d | 5.05 | 1.29 d | 5.11 |
| Good | 2.01 d | 2.65 | 2.31 d | 2.12 |
| Easy | 9.68 d | 1.00 (clamped from −2.45) | 8.30 d | 1.00 (clamped from −4.77) |

In the app, finishing Learning creates an empty py-fsrs card due at 04:00 on
the player's next local day and sets no memory (`MLEngine.initial_schedule`,
`ml_engine.py:156-165`; `first_review_due`, lines 34–43). The first
Repeating review is the first graded review.

## 5. Later reviews

A later review first computes $R$ at the review from the elapsed time, then
updates stability and difficulty from the grade
(`predict_states`, `model.py:104-133`; py-fsrs `review_card`,
`scheduler.py:236-517`). Which stability update applies:

| Elapsed time | Grade | Stability update |
|---|---|---|
| less than one day | any | same-day update (5.3) |
| one day or more | Hard, Good, Easy | recall update (5.1) |
| one day or more | Again | forget update (5.2) |

Difficulty is updated after every review (5.5).

### 5.1 Recall update (Hard, Good, Easy)

`recall_stability`, `model.py:87-90`; py-fsrs `_next_recall_stability`,
`scheduler.py:785-804`:

$$S' = S\left(1 + e^{w_8}\,(11 - D)\,S^{-w_9}\left(e^{w_{10}(1-R)} - 1\right) h\, b\right),$$

with $h = w_{15}$ for Hard and 1 otherwise, $b = w_{16}$ for Easy and 1
otherwise. Read term by term:

- $e^{w_8}$: overall size of the gain;
- $11 - D$: a harder card gains less, linearly in $D$;
- $S^{-w_9}$: a card that is already stable gains relatively less;
- $e^{w_{10}(1-R)} - 1$: the lower the recall at the review, the larger the
  gain; at $R = 1$ the gain is zero;
- $h$ and $b$: the FSRS bounds keep $w_{15} \le 1 \le w_{16}$, so Hard gains
  least and Easy most.

### 5.2 Forget update (Again)

`forget_stability`, `model.py:93-96`; py-fsrs `_next_forget_stability`,
`scheduler.py:766-783`:

$$S' = \min\!\left(w_{11}\,D^{-w_{12}}\left((S+1)^{w_{13}} - 1\right)e^{w_{14}(1-R)},\; \frac{S}{e^{w_{17} w_{18}}}\right).$$

The new stability after Again grows with the old stability and with lower
recall at the review; the second term keeps it below the old stability.
Both stability updates are clamped below at 0.001 days
(`next_stability`, `model.py:99-101`).

### 5.3 Same-day update

`short_term_stability`, `model.py:81-84`; py-fsrs `_short_term_stability`,
`scheduler.py:697-714`:

$$S' = S\cdot e^{w_{17}(G - 3 + w_{18})}\,S^{-w_{19}},$$

where the multiplier is at least 1 for Hard, Good and Easy. For the Good
first review of section 9.6 ($S$ = 2.01 days), a same-day review gives
0.95 days after Again, 2.01 after Hard or Good and 2.93 after Easy
(`figure-data.json`, `elapsed.short_term_new_S`).

### 5.4 The simulator's lapse floor

Tempo's synthetic players add one rule that FSRS-6 does not have: after
Again, stability is set to min(old $S$, max(1 day, updated $S$))
(`FSRSMemory.update`, `ml/tempo_ml/simulator/memory/fsrs.py:69-80`). The app
and the fitter do not apply this floor.

### 5.5 Difficulty update

`next_difficulty`, `model.py:74-78`; py-fsrs `_next_difficulty`,
`scheduler.py:716-734`:

$$\Delta = -w_6\,(G - 3), \qquad D'' = D + (10 - D)\,\frac{\Delta}{9}, \qquad D' = \operatorname{clamp}_{[1,10]}\!\left(w_7\,D_0(4) + (1 - w_7)\,D''\right).$$

Again ($G = 1$) and Hard raise $D$, Good leaves it unchanged before the
mean-reversion step, Easy lowers it. The factor $(10 - D)/9$ ("linear
damping") makes steps smaller as $D$ approaches 10. $w_7$ pulls $D$ toward
$D_0(4)$, the starting difficulty after Easy (before clamping); with the
app's $w_7$ = 0.001 that pull is negligible.

## 6. From the target recall to a due date

The app's scheduler is `fsrs.Scheduler(parameters=weights,
learning_steps=(), relearning_steps=())` (`ml_engine.py:89`). Everything
else keeps py-fsrs 6.3.2 defaults (`scheduler.py:164-188`):
`desired_retention` = 0.9, `maximum_interval` = 36500 days,
`enable_fuzzing` = True. Since 2026-12-07 each review is scheduled by a copy
of that scheduler whose `desired_retention` is `R*(M)` for the review's
player moves `M` (`MLEngine.scheduler_for`), so the 0.9 target applies to
the line's pass chance, not to `R`
([move recall record, section 6.1](../move-recall/move-recall.md#61-per-line-scheduling-in-the-app-2026-12-07)).

With no learning or relearning steps, every review, including the first and
an Again, schedules the next one from the new stability
(`review_card`, `scheduler.py:236-517`). The interval
(`_next_interval`, `scheduler.py:679-695`), with target $r$ = 0.9:

$$I = \frac{S}{F}\left(r^{-1/w_{20}} - 1\right),$$

which is exactly $S$ at $r$ = 0.9. py-fsrs rounds $I$ to whole days (Python
`round`), takes at least 1 day and at most `maximum_interval`. With fuzzing
on, an interval of 2.5 days or more is replaced by a whole number of days
drawn uniformly from a range around it (`_get_fuzzed_interval`,
`scheduler.py:806-855`, `FUZZ_RANGES` lines 109–125): the half-width is
1 + 0.15 per day between 2.5 and 7 + 0.1 per day between 7 and 20 + 0.05 per
day above 20, and the lower end is at least 2 days. The due time is the
review time plus the interval (`scheduler.py:507`), so it keeps the review's
time of day.

A due date is therefore a whole-day, fuzzed approximation of the 90%
crossing, not the exact crossing.

The [move recall record](../move-recall/move-recall.md#33-the-scheduler-targets-a-09-pass-chance)
decided on 2026-11-16 that a line should instead be due when its pass
chance falls to 0.9. Until 2026-12-07 the app applied the 0.9 target to $R$
directly, and with the weights it loads $R$ is the recall of one move, so the
due date did not depend on the line's length; since then it uses `R*(M)`.

## 7. Elapsed time: whole and fractional days

- **Update (whole days).** py-fsrs measures the time since the last review as
  `(review_datetime - card.last_review).days` (`scheduler.py:269-271`) and
  computes $R$ for the update with whole days (`get_card_retrievability`,
  `scheduler.py:232`). Any review less than 24 hours after the previous one
  counts as zero days and takes the same-day update, even on a different
  calendar day; a review 47 hours later counts as one day.
- **Display (fractional days).** `MLEngine.memory` computes the recall the
  app shows from fractional days, `(now - last_review).total_seconds() /
  86400` (`ml_engine.py:185-197`), because py-fsrs's whole days showed 100%
  for the first 24 hours after every review. The browser recomputes the same
  curve every minute (`recallNow`, `frontend/src/lib/memory.ts:22-26`;
  [App & practice](../app-practice/app-practice.md#memory-displays-and-limits)).
  At whole days the two agree. Since 2026-12-07 the screens show the line's
  pass chance, which the browser computes from this per-move recall; the
  recall values below are that per-move recall.
- **Fitting (whole days).** `load_cards` floors the exported elapsed time by
  default (`clock="app"`, `model.py:222`), as the app's scheduler counts it,
  and only reviews at least one whole day after the previous one count
  toward the loss (`model.py:226`).

Example after a Good first review with the app's weights ($S$ = 2.01 days,
`figure-data.json`, `elapsed`): after 0.5 days the app shows 96.5% and after
0.99 days 93.9%, while py-fsrs counts 0 days and uses 100%; after 1.5 days
the app shows 91.8% and py-fsrs uses one day, 93.8%.

## 8. The 21 weights and what fitting means

FSRS-6 has 21 weights, w0 to w20. Each must lie within bounds
(`LOWER_BOUNDS`, `UPPER_BOUNDS`, `model.py:47-55`); py-fsrs's `Scheduler` raises an error
for a weight outside them (`_validate_parameters`, `scheduler.py:190-208`),
and `MLEngine.from_weights_file` also refuses a file whose weights py-fsrs
would change (`ml_engine.py:90-91`).

| Weight | Role | Default | App (`fitted_global.csv`) | Bounds |
|---|---|---|---|---|
| w0 | starting stability after Again | 0.212 | 0.212 | 0.001–100 |
| w1 | starting stability after Hard | 1.2931 | 1.2931 | 0.001–100 |
| w2 | starting stability after Good | 2.3065 | 2.01454 | 0.001–100 |
| w3 | starting stability after Easy | 8.2956 | 9.681611 | 0.001–100 |
| w4 | starting difficulty after Again | 6.4133 | 6.175234 | 1–10 |
| w5 | fall of starting difficulty with grade | 0.8334 | 0.754793 | 0.001–4 |
| w6 | difficulty step per grade | 3.0194 | 3.315901 | 0.001–4 |
| w7 | mean reversion of difficulty | 0.001 | 0.001 | 0.001–0.75 |
| w8 | size of the gain after a pass | 1.8722 | 1.598997 | 0–4.5 |
| w9 | smaller gain for stable cards | 0.1666 | 0.163431 | 0–0.8 |
| w10 | larger gain at lower recall | 0.796 | 1.084093 | 0.001–3.5 |
| w11 | scale of stability after Again | 1.4835 | 4.525247 | 0.001–5 |
| w12 | difficulty exponent after Again | 0.0614 | 0.022574 | 0.001–0.25 |
| w13 | stability exponent after Again | 0.2629 | 0.089338 | 0.001–0.9 |
| w14 | recall effect after Again | 1.6483 | 3.72068 | 0–4 |
| w15 | Hard penalty | 0.6014 | 0.535142 | 0–1 |
| w16 | Easy bonus | 1.8729 | 1.89156 | 1–6 |
| w17 | same-day update size | 0.5425 | 0.37429 | 0–2 |
| w18 | same-day update offset | 0.0912 | 0.115077 | 0–2 |
| w19 | same-day dependence on stability | 0.0658 | 0.061497 | 0–0.8 |
| w20 | decay of the forgetting curve | 0.1542 | 0.119761 | 0.1–0.8 |

Defaults: `DEFAULT_PARAMETERS`, `model.py:42-46`, equal to py-fsrs 6.3.2
`DEFAULT_PARAMETERS` (`scheduler.py:31-53`). App weights:
`backend/fitted_global.csv`, identical to
`ml/experiments/2026-11-16-move-recall/results/seed-20261111/A1c-pass/fsrs6_general_parameters.json`
(commit `fd3fe89`).

Measured as a fraction of each weight's allowed range, the fit moved w11
(+0.61) and w14 (+0.52), both of the forget update, further than any other
weight; the next largest moves are w13 (−0.19) and w12 (−0.16)
(`figure-data.json`, `weight_position`). Why the fit moved them is not
analysed.

**What fitting means.** Before each review that counts toward the loss, the
model predicts $R$ from the card's earlier grades and elapsed times; the
review's outcome says whether the line passed (grade above Again). In the
line-level arms the prediction compared with the outcome is $R$ itself; in
the per-move arms, the app's weights among them, it is the line's pass chance
computed from $R$ and the line's length, or, in the accuracy arm, $R$ against
the share of correct moves. Fitting chooses the 21 weights, within their
bounds, that make these predictions match the outcomes best, measured by
binary cross-entropy (`Objective.loss`, `ml/tempo_ml/fsrs/train.py`). The arms, the optimizer and the
results belong to [FSRS training](../fsrs-training/fsrs-training.md#fitting-and-state-replay).

**Scope of the app's weights.** They are the A1c-pass fit of seed 20261111
from the 2026-11-16 move-recall experiment, on synthetic players only. That
arm fits recall of one move, and its predictions pass through the pass
chance of a line; since 2026-12-07 the app's scheduler applies the 0.9
target to that pass chance, through `R*(M)` (section 6). The [move recall record](../move-recall/move-recall.md#33-the-scheduler-targets-a-09-pass-chance)
states that per-move weights and the pass-chance scheduler must ship
together, and which weights ship stays a team decision. Nothing here shows that
these weights describe real players.

## 9. Worked numbers

All figures and numbers on the page are computed by
[`fsrs_memory_figures.py`](fsrs_memory_figures.py) from the functions of
`ml/tempo_ml/fsrs/model.py` with the weights of `backend/fitted_global.csv`
(and, where stated, `DEFAULT_PARAMETERS`). It writes the page's inline
SVG and [`figure-data.json`](figure-data.json), asserts the values stated
below, and checks the sequence of 9.4 against py-fsrs's `Scheduler` with
fuzzing off (agreement within 1e-9). `figure-data.json` does not store the
installed py-fsrs version, so a py-fsrs release that leaves the sequence
unchanged does not make it stale; the script prints the version it checked
with. Reproduce from the repository root with an environment that has numpy,
pandas and py-fsrs 6.x:

```sh
.build/app-env/bin/python docs/topics/fsrs-memory/fsrs_memory_figures.py          # write
.build/app-env/bin/python docs/topics/fsrs-memory/fsrs_memory_figures.py --check  # compare only
```

The values are design arithmetic: no simulator, fitter or player data is
involved.

### 9.1 Forgetting curves

Stabilities 2, 10 and 30 days on a 60-day axis, app weights; each curve
crosses 90% at $t = S$. Ruler values in section 3.

### 9.2 First review

Section 4 table.

### 9.3 Growth after one review

A card with $S$ = 10 days and $D$ = 5, app weights
(`figure-data.json`, `growth`):

| Recall at the review | Hard: $S'/S$ | Good: $S'/S$ | Easy: $S'/S$ | Again: $S'$ |
|---|---|---|---|---|
| 95% | ×1.61 | ×2.14 | ×3.15 | 1.26 d |
| 90% | ×2.25 | ×3.33 | ×5.41 | 1.51 d |
| 80% | ×3.64 | ×5.93 | ×10.33 | 2.19 d |
| 70% | ×5.19 | ×8.83 | ×15.81 | 3.18 d |
| 50% | ×8.85 | ×15.66 | ×28.73 | 6.70 d |

The Good factor at 90% recall and $D$ = 5 is ×4.04 at $S$ = 2 days, ×3.33 at
10 days and ×2.79 at 50 days (`growth.good_090_by_S`).

### 9.4 Difficulty

Six reviews with the same grade from $D$ = 5, app weights
(`difficulty.trajectory_from_5`):

| Grade | after 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Again | 8.67 | 9.64 | 9.89 | 9.96 | 9.98 | 9.98 |
| Hard | 6.83 | 7.99 | 8.72 | 9.18 | 9.47 | 9.65 |
| Good | 4.99 | 4.99 | 4.98 | 4.97 | 4.96 | 4.96 |
| Easy | 3.15 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

Good growth factor at 90% recall and $S$ = 10 days by difficulty
(`difficulty.good_growth_by_D`): ×4.89, 4.50, 4.11, 3.72, 3.33, 2.94, 2.56,
2.17, 1.78, 1.39 for $D$ = 1 to 10.

### 9.5 Review date

After the second review of 9.6, $S$ = 10.47 days. Recall reaches 90% at
10.47 days; py-fsrs rounds to 10 days; with fuzzing the due day is drawn from
days 8 to 12, where predicted recall is 91.6% and 89.1%
(`review_date`).

### 9.6 One line through six reviews

Grades Good, Good, Good, Again, Good, Good; each review on its due date,
fuzzing off, app weights, whole-day clock (`sequence.steps`):

| Day | Grade | Recall before | $S$ after | $D$ after | Next interval |
|---|---|---|---|---|---|
| 0 | Good | (first review) | 2.01 d | 2.65 | 2 d |
| 2 | Good | 90.05% | 10.47 d | 2.65 | 10 d |
| 12 | Good | 90.29% | 43.22 d | 2.64 | 43 d |
| 55 | Again | 90.03% | 2.58 d | 8.05 | 3 d |
| 58 | Good | 89.04% | 6.66 d | 8.04 | 7 d |
| 65 | Good | 89.68% | 15.12 d | 8.03 | 15 d |

Before the lapse each on-time Good review multiplies stability by about 5.2
and 4.1; after it, with $D$ near 8, by 2.58 and 2.27. Recall before a review
is near but not exactly 90% because intervals are whole days.

### 9.7 Whole and fractional days

Section 7 example; same-day values in 5.3.

## 10. Sources and verification limits

- Read for this record: `ml/tempo_ml/fsrs/model.py`,
  `ml/tempo_ml/fsrs/train.py` (loss), `ml/tempo_ml/simulator/memory/fsrs.py`,
  `backend/ml_engine.py`, `backend/fitted_global.csv`,
  `frontend/src/lib/memory.ts`, `ml/tests/test_trainers.py`, and py-fsrs
  6.3.2 `fsrs/scheduler.py` as installed in the app environment. Line
  numbers refer to those files on branch `site-refactor` at `54c6d0c` and to
  the installed py-fsrs 6.3.2.
- Executed: `fsrs_memory_figures.py`, which evaluates the formulas and
  replays the 9.6 sequence through py-fsrs 6.3.2. No simulator, training or
  app run. On 2026-12-09 the same replay agreed within 1e-9 with py-fsrs
  6.3.3, the version then installed in the system Python; the line numbers
  above were not reread for 6.3.3.
- Not checked: the deployed app's installed py-fsrs version (the requirement
  allows any 6.x); fuzzed due dates of real cards; whether any of these
  curves describes real players.
- [System architecture](../system-architecture/system-architecture.md#initial-card-grading-and-update)
  says the app "does not set custom learning steps or fuzzing". The code sets
  both step lists empty (`ml_engine.py:89`) and leaves py-fsrs's default
  fuzzing on.
