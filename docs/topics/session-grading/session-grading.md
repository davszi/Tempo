# Session Grading

## 1. Scope and status

This record is the canonical specification of the **session grading
function**: the rule that turns one Repeating Mode review of a line into an
FSRS grade (1 Again, 2 Hard, 3 Good, 4 Easy), and of the review behaviour
that the rule assumes.

| Item | Owner |
|---|---|
| Grading specification, review behaviour, decisions, rationale, implementation targets | this record |
| Human explanation | [`index.md`](index.md) |
| Session export columns and the earlier synthetic evidence | [Review dataset record](../review-dataset/record.md), sections 2 and 3 |
| Runtime grading path in the app | [System architecture record](../system-architecture/system-architecture.md#initial-card-grading-and-update) |
| Browser timing, Repeating screens and the review endpoints | [App & Practice record](../app-practice/app-practice.md), including [review replays and leaving](../app-practice/app-practice.md#review-replays-and-leaving) |
| Synthetic move times and hidden memory | [Synthetic-client record](../synthetic-clients/record.md) |
| Pass label and fitting | [FSRS training record](../fsrs-training/fsrs-training.md) |

**Status (2026-12-09): decided and implemented in the app, the simulator,
training and evaluation; part-way lines (section 4.3) run in the app since
2026-12-15 (`9fae912`), not in the simulator. This work
regenerated no synthetic data and refitted no weights; since 2026-12-12 the
app loads weights refitted under the rule (section 6.10).** Section 3 holds the
rule and section 4 the review it grades. Bogdan (owner) accepted them on
2026-12-09 (section 7.11) as a revision of the rule decided on 2026-11-16,
which commit `52e9535` implemented and which the app ran until 2026-12-09
(section 7.10). The backend has graded and scheduled by the revision since
`a82fe44`; the simulator, `ml/tempo_ml/pass_chance.py`, training and
evaluation since `069681b`; the review flow and the Repeating screen since
`6dd53f8`. On 2026-12-09 the content of section 11, where the revision was
first written down, moved into sections 3 to 8; section 11 keeps its
heading and a map of the former section numbers. Its finished handoff
(11.10) was deleted the same day with the owner's approval.

From `fd3fe89` (2026-11-17) to 2026-12-12 the app's `backend/fitted_global.csv` was the
per-move A1c-pass fit of seed 20261111 from the dated experiment
[`ml/experiments/2026-11-16-move-recall`](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md),
trained on data graded with the 2026-11-16 rule. Since 2026-12-12 it is the
refit of the [2026-12-09 experiment](../../../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md),
attempt 1 (seed 20261111), trained on simulated data graded with the rule of
2026-12-09; why it ships is in the
[move recall record, section 7.4](../move-recall/move-recall.md#74-which-weights-ship).
Synthetic datasets and weights recorded before that experiment were graded
with the earlier rule of section 7.1. Section 5 tracks the implementation
work; section 6 lists what is still open.

The time boundaries in section 3.4 are **starting values chosen from
published orders of magnitude, not calibrated against human data**
(section 8.4), and the retry chance `r₂` of section 3.8 is a starting
value, not a measurement. Section 9 says how to check them.

## 2. Terms

| Term | Definition |
|---|---|
| Review | One Repeating Mode session on one line. A wrong move is taken back and the player retries it once, unaided. The review ends at the end of the line, or early on a second miss, on "I don't remember" or over the limit (section 4.1). |
| `M` | Number of moves the **player** plays in the line (the player's side only; every ply when the side is Both). It is passed to the grading function, never counted from the attempts. |
| Mistake | A player move whose **first** attempt was wrong and whose retry was right. |
| Second miss | A second wrong attempt on the same move. It ends the review as Again (`double_miss`). |
| `k` | Number of mistakes in the review. |
| Accuracy | `(M − k) / M` for a review played to the end. Shown to people; the rule uses `k` and `M`, not this share. |
| Mistake limit `L(M)` | The most mistakes a review of a line of length `M` may have without being Again (section 3.2). |
| Good limit `G(M)` | `max(0, L(M) − 1)`: the most mistakes a review may have and still be Good. |
| Retry chance `r₂` | The chance that a missed move's retry is right, used by the pass chance and the simulator (section 3.8). |
| Timed move | A player move that was right on its first attempt and is not the line's first player move (in a part-way line, not the first newly played move; section 4.3). |
| Move time | Browser-measured time from the moment the position is ready for the player's move to the moment the player plays it (section 3.3). |
| `T̄` | Mean of the capped move times of the timed moves (section 3.3). |
| Time band | Fast, Normal, Slow or Very slow, from `T̄` (section 3.4). |
| End reason | Why the review ended: `finished`, `double_miss`, `gave_up` or `over_limit` (section 3.5). |

## 3. The rule

### 3.1 Inputs and output

The function receives, for one review:

- `M`, the line's player move count, passed in: a review that ends early
  has played fewer moves than `M`, and a part-way line (section 4.3) plays
  fewer still;
- for each player move played: its attempts in order, each right or wrong,
  and the browser-measured time of the first attempt in milliseconds;
- whether the player pressed "I don't remember".

It returns one grade, 1 Again, 2 Hard, 3 Good or 4 Easy, and the end
reason. It optimizes nothing and has no per-player parameters. There is no
physical baseline: nothing is subtracted from any time.

### 3.2 Mistake limits by line length

| Line length `M` | Mistake limit `L(M)` | Good limit `G(M)` | Learnable lines |
|---|---|---|---|
| 8 or fewer | 1 | 0 | 1,176 (80.2%) |
| 9 or more | 2 | 1 | 290 (19.8%) |

The function is `L(M) = 1 if M ≤ 8 else 2`; every learnable line in the
catalog has at least 5 player moves, so no line is shorter than the
first band.

Learnable lines by player moves, measured on 2026-12-23 by a read-only
query of `backend/tempo_demo.sqlite`: every
`opening_lines` row with `learnable = 1`, joined to
`opening_families.family_side`, counting `(plies + 1) // 2` player moves
for White families and `plies // 2` for Black, where `plies` is the number
of moves in `moves_uci`. 1,466 lines:

| `M` | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Lines | 485 | 304 | 234 | 153 | 114 | 113 | 27 | 16 | 14 | 5 | 1 |

The catalog of 2026-12-08 had, for the same `M`, 355, 276, 210, 139, 108, 92, 27,
16, 14, 5 and 1 of 1,243 lines, 980 (78.8%) with limit 1 and 263 (21.2%) with
limit 2, measured on 2026-12-09 and reproduced at `6dd53f8` by part 1 of the
[section 8.6 script](evidence/2026-12-09-revised-arithmetic/revised_arithmetic.py),
which reads it from `backend/catalog_data/catalog_2026-12-08.sqlite`.

Against the 2026-11-16 limits (section 7.10), only 159 lines of that catalog
changed limit: the 139 lines of 8 moves (2 → 1) and the 20 lines of 13 or more (3 → 2).
Both changes make the rule stricter. A review plays one stored order of the
line (its own moves or a route); `M` is the player move count of the order
played.

### 3.3 Measuring the time

1. Measure each move time **in the browser**: start when the position with
   the player to move is shown (after the opponent's reply has been drawn),
   stop when the player's move is made (drop or second click). Do not use
   server receipt times; they include network and rendering time.
2. Keep only **timed moves**: drop every move with a mistake, and drop the
   line's first player move (it includes orienting to the board).
3. **Cap** each timed move's time at `CAP_MS = 20000`.
4. `T̄` = mean of the capped times of the timed moves.
5. If there are no timed moves, the time band is Normal.

Retry attempts never enter `T̄`; mistakes are counted once, in `k`. The
move at which a review ended early is never timed.

### 3.4 Time bands

| Constant | Value |
|---|---|
| `T_EASY_MS` | 1500 |
| `T_SLOW_MS` | 3500 |
| `T_VERY_SLOW_MS` | 8000 |
| `CAP_MS` | 20000 |

| Band | Condition |
|---|---|
| Fast | `T̄ < 1500` |
| Normal | `1500 ≤ T̄ ≤ 3500` |
| Slow | `3500 < T̄ ≤ 8000` |
| Very slow | `T̄ > 8000` |

Meaning of each boundary:

- `T_EASY_MS`: below it the line was played from recognition; the time is
  mostly the physical move.
- `T_SLOW_MS`: above it the player had to think. It only lowers reviews
  **with** mistakes below the limit (Good → Hard).
- `T_VERY_SLOW_MS`: above it the player worked the line out rather than
  remembered it. It is the only time that lowers a review **without**
  mistakes (Good → Hard).
- `CAP_MS`: stops one interruption from deciding the band.

### 3.5 Decision procedure

```text
L = mistake_limit(M)            # section 3.2; M passed in, never counted from the attempts
G = max(0, L - 1)

if a move had a second wrong attempt:   return AGAIN   # double_miss
if the player pressed "I don't remember": return AGAIN  # gave_up
if k > L:                               return AGAIN   # over_limit
band = time_band(T̄)                     # sections 3.3 and 3.4
if k == L and k > 0:                    return HARD
if k == 0:
    if band == FAST:                    return EASY
    if band in (NORMAL, SLOW):          return GOOD
    return HARD                         # VERY_SLOW
# here 0 < k <= G
if band in (FAST, NORMAL):              return GOOD
return HARD                             # SLOW or VERY_SLOW
```

The end reason is `double_miss`, `gave_up` or `over_limit` for the three
Again lines, in that order of precedence, and `finished` otherwise. Easy
requires `k == 0`; a review with mistakes is never Easy. Apart from the
limits and the three ways to end early, the procedure is the one of the
2026-11-16 rule (section 7.10).

### 3.6 Full grade table

For a review that was not ended early by a second miss or by "I don't
remember"; either of those is Again on every line.

| Line length | Mistakes `k` | Fast | Normal | Slow | Very slow |
|---|---|---|---|---|---|
| 8 or fewer | 0 | Easy | Good | Good | Hard |
| | 1 | Hard | Hard | Hard | Hard |
| | 2 (ends the review) | Again | Again | Again | Again |
| 9 or more | 0 | Easy | Good | Good | Hard |
| | 1 | Good | Good | Hard | Hard |
| | 2 | Hard | Hard | Hard | Hard |
| | 3 (ends the review) | Again | Again | Again | Again |

A review that goes over the limit ends at that mistake, so a review never
has more than `L(M) + 1` mistakes.

### 3.7 Test vectors

Times per player move in order; `x` is a move whose first attempt was wrong
and whose retry was right (its time is ignored); `xx` a second wrong
attempt; `?` the "I don't remember" button. A review that ends early lists
the moves played. The first move is never timed.

| # | `M` | Moves played (<span class="keep-case">ms</span>) | `k` | `L` | `T̄` (<span class="keep-case">ms</span>) | Band | Grade | Ended |
|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 5000, 1000, 1200, 1100, 1300 | 0 | 1 | 1150 | Fast | Easy | finished |
| 2 | 6 | 900, 2000, 2500, 3000, 2600, 2400 | 0 | 1 | 2500 | Normal | Good | finished |
| 3 | 8 | 900, 9000 ×7 | 0 | 1 | 9000 | Very slow | Hard | finished |
| 4 | 8 | 900, 30000, 1000 ×6 | 0 | 1 | 3714 | Slow | Good | finished |
| 5 | 6 | 900, 1000, x, 1200, 1100, 1300 | 1 | 1 | 1150 | Fast | Hard | finished |
| 6 | 8 | 900, x, 1000 ×6 | 1 | 1 | 1000 | Fast | Hard | finished |
| 7 | 8 | 900, x, 1000, x | 2 | 1 | — | — | Again | over_limit at move 4 |
| 8 | 10 | 900, x, 1000 ×8 | 1 | 2 | 1000 | Fast | Good | finished |
| 9 | 10 | 900, x, 4000 ×8 | 1 | 2 | 4000 | Slow | Hard | finished |
| 10 | 10 | 900, x, x, 1000 ×7 | 2 | 2 | 1000 | Fast | Hard | finished |
| 11 | 10 | 900, x, x, 1000, x | 3 | 2 | — | — | Again | over_limit at move 5 |
| 12 | 13 | 900, x, x, 2000 ×10 | 2 | 2 | 2000 | Normal | Hard | finished |
| 13 | 9 | 900, 1000, xx | — | 2 | — | — | Again | double_miss at move 3 |
| 14 | 7 | 900, 1000, ? | — | 1 | — | — | Again | gave_up at move 3 |
| 15 | 10, part-way | 3000, x, 1000 ×4 (6 new moves after 4 clean shared moves) | 1 | 2 | 1000 | Fast | Good | finished |

Vector 4 shows the cap: 30000 counts as 20000, giving
`(20000 + 6 × 1000) / 7 ≈ 3714`. Vectors 6 and 12 are Hard here and were
Good under the 2026-11-16 rule, where an 8-move line had limit 2 and a
13-move line limit 3 (section 7.10). Vector 15's first newly played move
(3000) is not timed; the app plays part-way lines since 2026-12-15 (section
4.3), the simulator does not. These vectors were
first checked on 2026-12-09 by an agent's scratch script, which was not
kept; `backend/tests/test_session_grading.py`
(`test_section_11_8_vectors`) checks all fifteen against
`MLEngine.grade_details` (section 10).

### 3.8 Pass chance and scheduling

A review is not Again when `k ≤ L(M)` and every missed move's retry is
right. With per-move recall `R` and a retry success chance `r₂`, the pass
chance is

`p_pass(R, M) = Σ_{k=0..L(M)} C(M,k) · ((1−R) · r₂)^k · R^(M−k)`

as in `backend/ml_engine.py` `p_pass` and `ml/tempo_ml/pass_chance.py`.
`r₂ = 0.5` (`RETRY_CHANCE`) is a starting value, not a measurement. The
simulator models a retry with the same chance. `per_move_target` keeps its
bisection on this `p_pass`. Before 2026-12-09 the pass chance had no `r₂`
and used the 2026-11-16 limits (section 7.10).

**`TARGET_PASS` stays 0.9** (owner, 2026-12-09: "0.9 (unchanged)", chosen
with the table below). Under this formula a pass chance of 0.9 needs
per-move recall of 0.96 to 0.99 on the catalog's lengths, so reviews
become far more frequent. The owner was shown the 0.7 and 0.8 columns and
chose 0.9. Design arithmetic, not a simulation: with the decay
`w20 = 0.119761` of the weights the app loaded until 2026-12-12 (the
A1c-pass fit), the interval until
recall falls to `R*` is
`t / S = (R*^(−1/w20) − 1) / (0.9^(−1/w20) − 1)` in units of the line's
stability `S`:

| `M` | 2026-11-16 rule, target 0.9 | Current limits, no retries | `r₂ = 0.5`, target 0.9 | `r₂ = 0.5`, target 0.8 | `r₂ = 0.5`, target 0.7 |
|---|---|---|---|---|---|
| 5 | 1.21 S | 1.21 S | 0.29 S | 0.73 S | 1.42 S |
| 8 | 1.96 S | 0.58 S | 0.17 S | 0.39 S | 0.68 S |
| 10 | 1.27 S | 1.27 S | 0.14 S | 0.32 S | 0.58 S |
| 13 | 1.83 S | 0.82 S | 0.10 S | 0.24 S | 0.41 S |

Retrained weights change `S` and `R`, not this formula. The refit the app
loads since 2026-12-12 has `w20 = 0.117834`, which changes the intervals in
days by at most 0.01 day
([refit record, result 3](../../../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md#results)). A two-move
line keeps per-move target 0.9 exactly, since
`p_pass(R, 2) = R² + 2R(1 − R) · 0.5 = R`; `R*(M)` for the lengths tested
in `backend/tests/test_line_scheduling.py` runs from 0.8 (1 move) to
0.9883 (18 moves). Section 8.6 gives `R*(M)` for every catalog length.

## 4. The review on the Repeating screen

### 4.1 Review behaviour

1. **No hints.** During a Repeating review the player never sees an arrow or
   the expected move. This replaced the hints and the relearn prompt of the
   2026-11-16 screen (section 7.10;
   [redesign plan, R21](../../open/learning-repeating-redesign.md#23-repeating)).
2. **One retry per move.** A wrong move is taken back and the player tries
   the same move again, unaided. Illegal moves are ignored and are not
   attempts.
3. **Second miss ends the review.** A second wrong attempt on the same move
   ends the review at once as Again.
4. **"I don't remember".** The screen offers this button on each player
   move. Pressing it ends the review at once as Again, whether or not the
   move already had a wrong attempt.
5. **Over the limit ends the review.** When the review's mistakes exceed
   `L(M)` (section 3.2), it ends at once as Again; the rest of the line is
   not played.
6. **Mistakes are shown only after the review.** During the review the
   player sees only that a move was wrong. After it ends, by any path, the
   corrections show each missed move with the right move. When it ended
   early, they then show the untested rest of the line
   ([redesign plan, R22](../../open/learning-repeating-redesign.md#23-repeating)).
7. **The backend decides.** The backend enforces the retry limit, ends and
   grades the review, refuses further moves in an ended review, and tells
   the browser why it ended: `double_miss`, `over_limit`, `gave_up` or
   `finished`. The browser does not hold its own copy of the rule.

Because every surviving mistaken move has exactly one wrong attempt
followed by a right one, `k` (section 2) equals the number of takebacks in
a review that is not Again.

Built in `6dd53f8`: `backend/practice_controller.py` `submit_move` keeps
each move's wrong attempts, no longer returns the expected move, and ends
the review on a second miss or over the limit; `give_up_review` serves "I
don't remember"; every response that ends a review carries `corrections`.
In the browser `frontend/src/components/LessonPage.tsx` has no hint and no
relearn prompt, offers an I don't remember button and shows the
corrections on the result card; `frontend/src/lib/grading.ts`
(`gradeExplanation`) explains each end reason. The
[App & Practice record](../app-practice/app-practice.md#review-replays-and-leaving)
holds the endpoint contract and the owner's choices.

### 4.2 Replays and leaving a review

- **Same-line replay.** Playing the same line again in the same session,
  for example after an Again and its corrections, is saved in the history
  as practice and never passed to FSRS: the player has just seen the
  answer, so a pass would overstate the memory. Built in `6dd53f8` as
  "Play it again as practice" on the result card
  (`POST /api/review/replay`); only that replay is practice, and any other
  review is graded, also a second review of the line the same day.
- **Leaving.** A review the player leaves while a wrong attempt waits for
  its retry is Again. A review left with no such pending miss is discarded
  and not graded (`POST /api/review/abandon`, called on Back and when the
  page goes away).

### 4.3 Part-way lines in a review session

**Built in the app since 2026-12-15** (`9fae912`, `next_in_opening` in
`backend/practice_controller.py`); the simulator has no part-way lines.
When a review session plays several lines that share a prefix, the next
line may skip the shared moves
([redesign plan, R20](../../open/learning-repeating-redesign.md#23-repeating)):

- **Limit from the whole line.** `L` and `G` use the full line's `M`, not
  the number of newly played moves.
- **Clean prefix only.** Shared moves count as recalled only if the earlier
  line played every one of them without a mistake. Otherwise the next line
  starts at the first shared move that was not played cleanly; if the
  earlier line ended before the shared prefix was complete, it starts at the
  first shared move the earlier line did not play cleanly or did not reach.
- **Fresh count.** `k` counts mistakes on the newly played moves only, and
  the line has its full limit `L(M)`.
- **Time from new moves.** `T̄` uses only the newly played moves, and the
  first newly played move is not timed, as a line's first move is not.
- **Graded reviews only.** "The earlier line" is the last graded review; a
  practice replay of it changes nothing (section 6.11).

### 4.4 Scope

The rule grades unassisted Repeating reviews only. Grading guided Learning
sessions is not covered (section 6.2).

## 5. Implementation targets

The 2026-11-16 rule was implemented in `52e9535` (2026-11-16) and the
regenerated data of the move-recall experiment. The 2026-12-09 revision was
implemented in three steps on 2026-12-09; the table gives each step. The
task lists written for the 2026-11-16 rule are in Git at `6dd53f8`, in this
file's sections 5.1 to 5.4.

| Step | Files | Status |
|---|---|---|
| Grading and pass chance | `backend/ml_engine.py` (`mistake_limit`, `RETRY_CHANCE`, `p_pass`, `grade_details(attempts, moves, gave_up=False)` with `ended`, `grade_session`), `backend/tests/` | Done in `a82fe44`; `POST /api/repertoire` also sends `retry_chance`, and the browser's `passChance` (`frontend/src/lib/memory.ts`) uses it |
| Simulator and evaluation | `ml/tempo_ml/simulator/grading.py`, `simulator/clients.py`, `ml/tempo_ml/pass_chance.py`, `ml/tests/` | Done in `069681b` (section 5.1 and 5.2) |
| Review flow | `backend/practice_controller.py`, `backend/web.py`, `backend/tests/test_review_flow.py` | Done in `6dd53f8`; part-way lines (section 4.3) in `9fae912` |
| Repeating screen | `frontend/src/components/LessonPage.tsx`, `frontend/src/lib/grading.ts`, `frontend/src/lib/practiceApi.ts` | Done in `6dd53f8` (section 4.1) |
| Scheduler target | `TARGET_PASS` in `backend/ml_engine.py` | Kept at 0.9 (section 3.8) |
| Retraining | Regenerated synthetic data and refitted weights | Not part of this work, by the owner's choice (section 7.11); refitted afterwards and loaded by the app since 2026-12-12 (section 6.10) |

### 5.1 Simulator (`ml/tempo_ml/simulator/`)

**Done.** `grading.py` holds `RETRY_CHANCE = 0.5`, `mistake_limit` with the
limits of section 3.2, `time_band` with the section 3.4 constants and
`calculate_session_grade(first_correct, first_times_ms, num_moves,
double_miss=False)`. `recall.py` `play_move` makes one retry, right with
`RETRY_CHANCE`, instead of the earlier up to five attempts each right with
`R`, and a simulated review ends at a second miss or over the limit
(`069681b`). `clients.py` grades from each move's first attempt and treats
a review as a lapse only when it is Again (`52e9535`). The generator's
manifest keeps `max_attempts_per_move` (now 2) and adds `retry_chance`.

The simulator's `accuracy` column is the first-attempt accuracy of the
moves played, not of all `M` moves, since a review that ends early does not
play the rest. This is the agent's reading, not decided by the owner
(section 6.7).

### 5.2 Training and evaluation (`ml/tempo_ml/fsrs/`, `ml/tempo_ml/evaluate/`)

**Done.** The pass label is `grade > 1` (`fsrs/model.py`, `load_cards`): a
pass means the review was not Again (`52e9535`). `pass_chance.py` multiplies
its coefficients by `r₂^k` with the limits of section 3.2 (`069681b`), so
training's pass arm, the generator's hidden `p_pass` and the days metric
use the pass chance of section 3.8, as the app's scheduler does
([move recall record, section 3.5](../move-recall/move-recall.md#35-evaluation-follows-the-pass-meaning)).
The accuracy arm (A1c-acc) still weights each review by `M`; it is not the
shipped arm, and its weight for reviews that ended early is open (section
6.7).

### 5.3 App (`backend/`, `frontend/`)

**Done.** Since `52e9535` `LessonPage.tsx` starts a clock when the player's
position is ready and sends each attempt's time as `response_time_ms` with
the move; `practice_controller.py` stores it, a missing time falls back to
the server's own interval, and a time outside 0 to 3,600,000 ms is rejected
(`checked_response_time`). Since `a82fe44` `ml_engine.py`
`grade_details(attempts, moves, gave_up=False)` applies section 3 with the
line's `M` and returns the grading breakdown with its end reason; since
`6dd53f8` the review flow and the screen follow section 4 (sections 4.1
and 4.2), and `frontend/src/lib/grading.ts` (`gradeExplanation`) explains
the grade and the end reason on the result screen. The terminal demo stops
at an over-limit end.

### 5.4 Data and documentation

This work regenerated no synthetic data and refitted no weights, by the
owner's choice (section 7.11). Until 2026-12-12 the app's weights came from
data graded with the 2026-11-16 rule; since then they come from data graded
with the revision (sections 1 and 6.10). The
documentation pass of 2026-12-09 moved the revision into this record's
sections 3 to 8 and rewrote the [page](index.md); the move-recall,
App & Practice and other records and pages followed the same day
([worklog](../../worklog.md)). Exporting `M`, `k` and `T̄` in the session
CSV stays open (section 6.3).

## 6. Open items

Items 6.2, 6.3 and 6.5 to 6.9 are open (6.2 in the simulator only); 6.1 is resolved, 6.10 done and 6.11 fixed. Item 6.4 is a
trade-off accepted on 2026-11-16, kept here because it qualifies `CAP_MS`.

### 6.1 Memory update for a passed review with mistakes

Both hidden memory models treat any blunder as a lapse
(synthetic-client record, section 7). Under this rule a review with
mistakes can be Hard or Good. Options: (a) treat it as a success with the
grade's update (FSRS memory already does this by grade; multiplicative
memory has no grade input); (b) a reduced success for multiplicative
memory. The `reps` rule (+1 clean, −2 blunder) needs the same decision.

Current behaviour since `52e9535`, not a decision: a non-Again review with
mistakes updates stability as a success (option a) in both memory models,
while `reps` still drops by 2 on any mistake (`clients.py` `_finish`,
`next_reps(..., blundered=blunders > 0)`).

Resolved on 2026-11-16 by the move-recall decisions
([move recall record, section 3.1](../move-recall/move-recall.md#31-fsrs-memory-is-the-only-hidden-memory-model)):
FSRS memory is the only hidden memory and updates by grade, so a passed
review with mistakes is a success with its grade's update (option a), and
`reps` drops only after Again (`next_reps(..., lapsed=grade == AGAIN)`).

### 6.2 Guided Learning sessions

**App: settled.** Study does not feed FSRS and a line's first Repeating
review sets its memory (R17, accepted by Priyaaaanshu on 2026-12-09;
[Studying, section 7](../learning-study/learning-study.md#7-saving-and-memory-state)).
R17 changes only if the team accepts a verdict of workstream W6, which asks
whether study results should set the starting memory instead.

**Simulator: open.** The data generator grades guided sessions by latency
with perfect accuracy; they update state but are excluded from the training
loss. Whether they use the section 3.4 bands, a fixed grade or no grade is
not decided. Since
`52e9535` they pass through `calculate_session_grade` with no mistakes, so
in effect they use the section 3.4 bands (Easy, Good or Hard). The app
grades no Learning session, and since 2026-11-17 a line's first review is due
on the player's next day ([first review timing](../../open/first-review-timing.md)).
The data generator does not match this yet; that change is deferred. The
review-load simulator (`ml/tempo_ml/simulator/app_load.py`) does make a
learned line first due on the next day.

### 6.3 Exported inputs

The seven-column session export has neither `M` nor `k` nor `T̄`, so a
dataset cannot be regraded from the CSV alone. Adding them is recommended,
not decided.

### 6.4 One pause on 3-move lines

A 3-move line has two timed moves, so one capped pause (20000 ms) plus one
quick move gives `T̄ = 10500`, Very slow, Hard (test vector 3). From 4 moves
up this cannot happen. Accepted on 2026-11-16 as real struggle on a short
line; lowering `CAP_MS` to 15000 would remove it at the cost of a weaker
time signal on every line. Test vector 3 of the 2026-11-16 rule (section
7.10) shows it. No learnable line of the rebuilt catalog has fewer than 5
player moves (section 3.2), so it does not arise in the app today.

### 6.5 Calibration of the time constants

The section 3.4 values await the checks of section 9.

### 6.6 Calibration of the retry chance

`r₂ = 0.5` (section 3.8) is a starting value chosen by the owner, not a
measurement. It sets how soon every line is due. Section 9 says how to
measure it once the app has real reviews.

### 6.7 Accuracy of a review that ended early

The simulator's `accuracy` column is the first-attempt accuracy of the
moves played (section 5.1); the accuracy arm (A1c-acc) still weights each
review by `M`. Its weight for reviews that ended early is not decided.

### 6.8 Known weaknesses of the revision

Recorded with the decision on 2026-12-09 and not resolved:

- An 8-move line, the longest with limit 1, has a lower pass chance than a
  9-move line at the same recall, but only below a per-move recall of about
  0.909, where both pass about 65% of reviews. The app makes an 8-move line
  due at `R*(8) = 0.9749`; there it passes more often than a 9-move line
  (0.900 against 0.892), so the dip matters only for lines long overdue.
  Corrected on 2026-12-23: this item stated the dip without that limit.
  Design arithmetic, part 1 of the
  [2026-12-23 script](evidence/2026-12-23-known-weaknesses/known_weaknesses.py).
- Leaving a review with mistakes but no pending miss discards it
  (section 4.2), so a player can avoid a Hard grade by leaving.
- The backend remembers only each player's last ended review in the app
  process, so a restart loses the practice replay
  ([App & Practice record](../app-practice/app-practice.md#review-replays-and-leaving)).
  A running review and the rest of an opening's review session are kept the
  same way (`PracticeController.sessions` and `queues`) and are lost too;
  read in the code on 2026-12-23.

### 6.9 Part-way lines

Section 4.3 is built in the app since 2026-12-15 (`9fae912`), with the review
sessions of the [redesign's](../../open/learning-repeating-redesign.md)
workstream W2. Open: the simulator has no part-way lines.

### 6.10 Retraining under the revision

Done on 2026-12-12 (`d64931c`). The work of the revision regenerated no synthetic data and refitted no
weights, by the owner's choice on 2026-12-09 (section 7.11). Until
2026-12-12 the app's per-move recall came from weights fitted on data graded
with the 2026-11-16 rule.
Later on 2026-12-09 the owner agreed in the team chat that the ML owner
refits them; the [refit experiment](../../../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md)
holds its plan and its results. Since 2026-12-12 the app loads that
experiment's refit of attempt 1 (seed 20261111), fitted on simulated players
graded by the revision
([move recall record, section 7.4](../move-recall/move-recall.md#74-which-weights-ship)).
No check against real players exists; step 1 of the validation
plan (section 9) is not run beyond what that experiment covers.

To settle before the next refit: the shipped `w17 = 0` makes up for the
simulator's lapse floor and does not describe the players' memory
([move recall record, section 7.5](../move-recall/move-recall.md#75-same-day-reviews-and-w17--0)).

### 6.11 A practice replay moves the next line's start

Fixed on 2026-12-23, at the request of a project member (Git author
andrei-foltis): "Fix the replay". In a review session the next line starts
after the shared moves that the line before played cleanly (section 4.3).
Until the fix, "Play it again as practice" replaced the ended review that
`next_in_opening` read, so a clean replay after an Again counted the failed
moves as recalled, and the next line skipped them. That conflicted with
section 4.2: a replay follows the corrections and is no evidence of memory.

`next_in_opening` now reads the last graded review
(`PracticeController.graded`), which a replay never changes. It works both
ways: a mistake in a replay no longer brings back shared moves that the
graded review played cleanly. Known weakness: after a failed line and a
clean replay, the player plays the shared moves once more in the next line.

Measured on temporary copies of the demo database, with two Ruy Lopez lines
(part 2 of the
[2026-12-23 script](evidence/2026-12-23-known-weaknesses/known_weaknesses.py)):

| Before the next line | Grade | Start before the fix, at `3f44a63` (half-move index) | Start after the fix |
|---|---|---|---|
| Clean review | Good | 24 | 24 |
| First move missed twice | Again | 0 | 0 |
| The same, then a clean practice replay | Again | 24 | 0 |

Two tests in `backend/tests/test_learning_batches.py` cover both ways.

## 7. Decisions and rationale

All decided 2026-11-16 unless marked. Sections 7.10 and 7.11 record the
rule of 2026-11-16 and the revision of 2026-12-09 that replaced its limits
and its review screen; decisions 7.2 and 7.4 to 7.8 still hold.

### 7.1 Earlier rule, superseded

Historical. Implemented in the simulator and the app until `52e9535`
(2026-11-16) replaced it: any mistake gave Again; otherwise
`total_time_ms / M − baseline_ms` gave Easy below 500 ms, Good from 500 to
1,800 ms, Hard above 1,800 ms. The app's baseline was 0 and its time was
server-measured. All synthetic datasets and trained weights recorded before
the move-recall experiment, including the app's `backend/fitted_global.csv`
before `fd3fe89`, were graded with this rule.

The earlier time was the whole session's time per move: `total_time_ms`
counts every attempt, retries included, and the line's first move
([review dataset record, section 3.1](../review-dataset/record.md#31-grading-inputs-in-the-export)).
The simulator subtracted each synthetic client's `baseline_ms`, its
physical move time (profile means 220 / 300 / 380 ms, allowed 150–500 ms;
[review dataset record, section 3.4](../review-dataset/record.md#34-trait-values-of-the-synthetic-clients));
the app subtracted nothing. The earlier boundaries were therefore set for
hesitation without the physical move. The rule is stated in the
[review dataset record, section 3.2](../review-dataset/record.md#32-the-earlier-rule-grades-of-datasets-generated-before-2026-11-16);
section 8.5 gives the synthetic evidence gathered with it before the
decided rule.

### 7.2 Grade from mistakes and time

The two signals are recall (mistakes) and fluency (time). No third signal
is added. Rejected additions: mistake severity (inaccuracy/blunder), because
the project relies on a move being simply right or wrong and the planner is
meant to stay general; position-weighted mistakes for shared opening
prefixes, deferred as a larger change.

### 7.3 Mistake limits by length, not one accuracy share

The reasoning below chose the 2026-11-16 table (section 7.10). Limits by
line length still hold; their values were revised on 2026-12-09 (section
7.11), and the numbers below are for the 2026-11-16 table.

Rationale: a fixed share is harsh on short lines (a 3-move line can only
reach 100%, 67%, 33% or 0%) and, on long lines, turns Again into a cliff at
the boundary; a fixed count is harsh on long lines (section 8.2). Within
the catalog's 3–14 moves an 80% share already reduces to whole-mistake
limits, so a table is simpler to explain. Compared candidates: any mistake;
0/1/2 by 3 | 4–9 | 10+; accuracy below 70%; and the decided 0/1/2/3 by
3 | 4–7 | 8–12 | 13+. The decided table is the most even across lengths
(Again 3–15% for 4–14 moves at 90% per-move recall), averages about the
10% failure rate a 0.9 desired retention expects, still separates
remembering from forgetting (9.5% → 29.4% Again as per-move recall falls
from 0.9 to 0.8), and never allows 4 mistakes. "Accuracy below 70%" was
rejected: it allows 4 mistakes on 14-move lines, clashing with the forced
relearn, and is too lenient on long lines.

### 7.4 Good allows mistakes below the limit

Rationale: Hard is a pass, but in FSRS each Hard raises the card's
difficulty and grows its interval less. If any mistake capped a review at
Hard, a player who knows a long line well would still get Hard most of the
time from chance slips (section 8.3), so long lines would accumulate
difficulty twice for their length. With Good allowed up to `L(M) − 1`, Hard
marks a review at the limit or a slow one. On 3–7 move lines (80% of the
catalog) this equals "any mistake gives at most Hard".

### 7.5 Easy requires no mistakes

Decided directly.

### 7.6 Slow without mistakes stays Good; Very slow gives Hard

A review without mistakes but Slow is Good: correct recall is not graded as
a struggle because of a slow device or slow hands. A separate, generous
Very slow boundary still gives Hard, as a safety net for clear struggle.
Reviews with mistakes below the limit keep the stricter Slow boundary.
Alternative considered: one shared slow boundary for both cases (fewer
constants); not taken, the decided rule keeps both.

### 7.7 Time only first-try correct moves, capped, browser-measured, first move excluded

- First-try correct only: keeps accuracy and time independent; retries
  (and, on the 2026-11-16 screen, copying a hint) would otherwise count a
  mistake twice.
- Cap: one interruption (notification, tab switch) must not decide the
  grade; capping observed times is standard in latency-based learning
  systems (section 8.4).
- Browser timing: server intervals add network round trips and rendering to
  every move, a device- and connection-dependent offset.
- First move excluded: its time includes taking in the board.

### 7.8 Fixed time constants, no baseline, no per-player pace

Decided: fixed values for every player. Rationale: there is a time in which
a known opening move should be playable on any device. Alternative not
taken: comparing with each player's own typical pace (as SlimStampen does,
section 8.4). Consequence accepted: slower hands or devices reach Easy
less often. The earlier baseline subtraction stays removed because the app
cannot know a player's baseline.

### 7.9 Relearn prompts unchanged

Superseded on 2026-12-09: Repeating has no hint and no relearn prompt
(sections 4.1 and 7.11).

Decided for the prompts at 2 and 4 wrong attempts. The Repeating screen
changed in `42a6810` (2026-11-17) to four hints and an end at the fifth
mistake; section 7.10 explains why the rule still fitted.

### 7.10 The 2026-11-16 rule and screen, superseded on 2026-12-09

Historical. Decided on 2026-11-16, implemented in `52e9535` and run by the
app and the simulator until 2026-12-09, when the revision of section 7.11
replaced its limits and its review screen. Its time measurement and bands
were those of sections 3.3 and 3.4, and its decision procedure was section
3.5 without the three ways to end a review early. The synthetic data and
weights of the [move-recall experiment](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md),
and with them the app's `backend/fitted_global.csv` since `fd3fe89`, were
graded with it. The counts below are of the catalog before the 2026-12-08
rebuild (section 8.1).

**Mistake limits.**

| Line length `M` | Mistake limit `L(M)` | Good limit `G(M)` | Catalog lines |
|---|---|---|---|
| 3 or fewer | 0 | 0 | 164 (6.0%) |
| 4–7 | 1 | 0 | 2,000 (73.6%) |
| 8–12 | 2 | 1 | 528 (19.4%) |
| 13 or more | 3 | 2 | 27 (1.0%) |

Catalog counts are measured (section 8.1). The largest limit is 3, so a
review with 4 mistakes is Again on every line. When the rule was decided,
the app forced a relearn after 4 wrong attempts; since `42a6810` it ends a
review at the fifth mistake (below).

**Decision procedure.**

```text
L = mistake_limit(M)            # table above
G = max(0, L - 1)
band = time_band(T̄)             # sections 3.3 and 3.4

if k > L:                        return AGAIN
if k == L and k > 0:             return HARD
if k == 0:
    if band == FAST:             return EASY
    if band in (NORMAL, SLOW):   return GOOD
    return HARD                  # VERY_SLOW
# here 0 < k <= G
if band in (FAST, NORMAL):       return GOOD
return HARD                      # SLOW or VERY_SLOW
```

Easy requires `k == 0`. A review with mistakes is never Easy.

**Full grade table.**

| Line length | Mistakes `k` | Accuracy | Fast | Normal | Slow | Very slow |
|---|---|---|---|---|---|---|
| 3 or fewer | 0 | 100% | Easy | Good | Good | Hard |
| | 1 or more | ≤ 67% | Again | Again | Again | Again |
| 4–7 | 0 | 100% | Easy | Good | Good | Hard |
| | 1 | 75–86% | Hard | Hard | Hard | Hard |
| | 2 or more | ≤ 71% | Again | Again | Again | Again |
| 8–12 | 0 | 100% | Easy | Good | Good | Hard |
| | 1 | 88–92% | Good | Good | Hard | Hard |
| | 2 | 75–83% | Hard | Hard | Hard | Hard |
| | 3 or more | ≤ 75% | Again | Again | Again | Again |
| 13 or more | 0 | 100% | Easy | Good | Good | Hard |
| | 1–2 | 85–93% | Good | Good | Hard | Hard |
| | 3 | 77–79% | Hard | Hard | Hard | Hard |
| | 4 or more | ≤ 71% | Again | Again | Again | Again |

The accuracy column is the range over the catalog lengths in each band
(13 or more: the 13- and 14-move lines). It is explanatory only.

**Test vectors.** Wrong attempts were retried until right, so `x` marks a
move with a mistake whatever its number of wrong attempts.

Times are listed per player move in order; `x` marks a move with a mistake
(its time is ignored). The first move is never timed.

| # | `M` | Move times (<span class="keep-case">ms</span>) | `k` | `T̄` (<span class="keep-case">ms</span>) | Band | Grade |
|---|---|---|---|---|---|---|
| 1 | 3 | 5000, 900, 1100 | 0 | 1000 | Fast | Easy |
| 2 | 3 | 900, 900, x | 1 | — | — | Again |
| 3 | 3 | 900, 20000, 1000 | 0 | 10500 | Very slow | Hard |
| 4 | 4 | 900, 20000, 1000, 1000 | 0 | 7333 | Slow | Good |
| 5 | 5 | 900, 2000, 2500, 3000, 2600 | 0 | 2525 | Normal | Good |
| 6 | 6 | 900, 1000, x, 1200, 1100, 1300 | 1 | 1150 | Fast | Hard |
| 7 | 6 | 900, x, x, 1000, 1000, 1000 | 2 | 1000 | Fast | Again |
| 8 | 10 | 900, x, 1000 ×8 | 1 | 1000 | Fast | Good |
| 9 | 10 | 900, x, 4000 ×8 | 1 | 4000 | Slow | Hard |
| 10 | 10 | 900, x, x, 1000 ×7 | 2 | 1000 | Fast | Hard |
| 11 | 13 | 900, x, x, 2000 ×10 | 2 | 2000 | Normal | Good |
| 12 | 13 | 900, x, x, x, 2000 ×9 | 3 | 2000 | Normal | Hard |
| 13 | 8 | 900, 9000 ×7 | 0 | 9000 | Very slow | Hard |
| 14 | 8 | 900, 30000, 1000 ×6 | 0 | 3714 | Slow | Good |

Vector 14 shows the cap: 30000 counts as 20000, giving
`(20000 + 6 × 1000) / 7 ≈ 3714`. Vector 4 shows that from 4 moves up a
single capped pause cannot make a review without mistakes Very slow;
vector 3 shows that on a 3-move line it can (section 6.4).

**The Repeating screen it graded.** Sections 7.10.1 to 7.10.3 below are
the former section 4 as it stood at `6dd53f8`, kept as the record of that
screen.

#### 7.10.1 Hints after mistakes

Since `42a6810` (2026-11-17) each of the first four mistakes in a
Repeating review shows the expected move as an arrow, and the board accepts
only that move until it is played; illegal moves are ignored
(`frontend/src/components/LessonPage.tsx`: `wrongMove`, `allowedMoves`,
`submit`; `REVIEW_HINT_LIMIT = 4`;
[App & Practice record, screens and practice](../app-practice/app-practice.md#screens-and-practice)).
Before `42a6810` the expected move was shown once, after the first mistake.
Because mistaken moves are not timed (section 3.3), copying a hint never
affects `T̄`. Whether hints stay is a separate product decision owned by the
[App & Practice record](../app-practice/app-practice.md); this rule does
not depend on it.

Consequence for grading, inferred from the code at `54c6d0c` and not
observed in a browser session. In the browser each move can have at most one
wrong attempt, so the browser's count of wrong attempts equals `k`:

- `LessonPage.tsx:118`: a wrong attempt (`wrongMove`, from line 110) sets
  `hintMove` to the expected move, for the first four mistakes
  (`count > REVIEW_HINT_LIMIT` at line 115 skips it from the fifth).
- `LessonPage.tsx:56`: while `hintMove` is set, `allowedMoves` holds only the
  hinted move; `LessonPage.tsx:76`: `submit` sends nothing to the server for
  any other move. Line 95 clears `hintMove` after a correct move.
- `LessonPage.tsx:35` and `:48`: from the fifth mistake
  (`mistakes > REVIEW_HINT_LIMIT`) `yourTurn` is false, so no further move is
  sent.
- `backend/ml_engine.py:121–125`: `grade_details` groups attempts by
  `move_index` and counts a mistake for each move whose first attempt is
  wrong.

The backend does not enforce one wrong attempt per move
(`practice_controller.py` `submit_move` records every attempt); the
equality holds for the browser client only.

#### 7.10.2 Relearning ends a review as Again

A fifth mistake ends the review with a prompt whose only action is Learn
this line again (`LessonPage.tsx`: `showRelearnChoice`, `relearn`).
Choosing it abandons the review and saves it as Again
(`practiceRequest("review/abandon")`) before Learning starts. This is the
player reporting that they do not remember the line, so Again is correct.
The backend accepts this early closure after any recorded mistake
([App & Practice record](../app-practice/app-practice.md#screens-and-practice)).

A review finished in the browser therefore has at most 4 mistakes
(inferred as in section 7.10.1). Four mistakes are over every mistake limit
(the largest is 3, table above), so such a review is Again by the rule as
well. The hint limit and the rule never
disagree: a finished review keeps its graded result, and an abandoned one
is Again.

Decided on 2026-11-16, for the screen as it was then: keep the relearn
prompts. After 2 wrong attempts the player could continue or relearn; after
4 the only option was relearning. That screen counted wrong **attempts**,
while the rule counts **moves** with a wrong first attempt, so several
wrong attempts on one move were one mistake for grading but several for the
prompt. `42a6810` replaced those prompts with the hint limit above; the
rule did not need to change.

#### 7.10.3 Scope

The rule grades unassisted Repeating reviews only. Grading guided Learning
sessions is not covered (section 6.2).

### 7.11 The 2026-12-09 revision: Repeating without hints

Bogdan (owner) agreed the proposal with an agent on 2026-12-07 and settled
its open points in a chat on 2026-12-09:

- Mistake limits: "Use proposed limits" (section 3.2), chosen over keeping
  the 2026-11-16 table (section 7.10).
- Retries in the pass chance: a fixed retry chance `r₂ = 0.5`, uncalibrated
  (section 3.8).
- An "I don't remember" button that ends the review as Again (section 4.1).
- A replay of the same line in the same session is practice only, never an
  FSRS review (section 4.2).
- After a review that ended early, the corrections show the missed moves
  and then the untested rest of the line (section 4.1).
- The scheduler's pass target (`TARGET_PASS`) under the retry model: first
  left open ("Record it, choose later"), then kept at 0.9 when the
  scheduler changed: "0.9 (unchanged)" (section 3.8).
- Build it now, ahead of the team's confirmation of the
  [Learning and Repeating redesign](../../open/learning-repeating-redesign.md),
  whose workstream W4 this is: "go ahead, start with step 1". The redesign
  as a whole still waited for that confirmation then; Learning was confirmed
  later on 2026-12-09 and Repeating on 2026-12-14.
- No retraining: "don't run training experiment". Regenerating synthetic
  data and refitting the weights is not part of this work (section 6.10).

The agent's defaults for leaving a review (section 4.2) and for part-way
lines (section 4.3) were put to the owner on 2026-12-09 and not objected
to. The owner chose the corrections contract, what a replay is and the
leaving endpoint the same day
([App & Practice record](../app-practice/app-practice.md#review-replays-and-leaving)).

Rationale recorded with the revision: no hints during the review, because
a review passed with revealed moves would tell the scheduler the memory is
stronger than it is
([redesign plan, R21 and R22](../../open/learning-repeating-redesign.md#23-repeating));
a replay right after the corrections is practice for the same reason. The
known weaknesses are in section 6.8. Decisions 7.2 and 7.4 to 7.8 carry
over unchanged.

## 8. Evidence

### 8.1 Catalog line lengths (measured)

The catalog before the 2026-12-08 rebuild, used by the 2026-11-16 rule.
Section 3.2 gives the learnable lines of the rebuilt catalog the app reads
today.

Player moves per line in `backend/tempo_demo.sqlite` at commit `d69e01d`,
measured 2026-11-16 with Python 3.13.5 by
[`evidence/2026-11-16-grading-arithmetic/grading_arithmetic.py`](evidence/2026-11-16-grading-arithmetic/grading_arithmetic.py)
(`python -I docs/topics/session-grading/evidence/2026-11-16-grading-arithmetic/grading_arithmetic.py`
from the repository root). White lines count odd plies, Black lines even
plies.

| Moves | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Lines | 164 | 601 | 574 | 481 | 344 | 218 | 146 | 98 | 45 | 21 | 19 | 7 | 1 |
| Cumulative | 6.0% | 28.1% | 49.2% | 66.9% | 79.6% | 87.6% | 93.0% | 96.6% | 98.2% | 99.0% | 99.7% | 100% | 100% |

Total 2,719 lines.

### 8.2 Again chance by rule (design arithmetic)

For the rules compared on 2026-11-16, with retries until right and the
catalog before the rebuild; section 8.6 gives the current rule.

Not a simulation or a measurement. Assumes each move is right
independently with probability `r` (binomial); real mistakes probably
cluster after a forgotten branch point. "Catalog avg" weights lengths 3–14
by section 8.1 (2,718 of 2,719 lines). Same script as section 8.1.

Mistake limits per length:

| Rule | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Any mistake | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 0/1/2 (3 \| 4–9 \| 10+) | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 |
| **Decided** 0/1/2/3 (3 \| 4–7 \| 8–12 \| 13+) | 0 | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 3 | 3 |
| Accuracy below 70% | 0 | 1 | 1 | 1 | 2 | 2 | 2 | 3 | 3 | 3 | 3 | 4 |

Again chance, `r = 0.9`:

| Rule | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Catalog avg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Any mistake | 27% | 34% | 41% | 47% | 52% | 57% | 61% | 65% | 69% | 72% | 75% | 77% | 45.4% |
| 0/1/2 | 27% | 5% | 8% | 11% | 15% | 19% | 23% | 7% | 9% | 11% | 13% | 16% | 11.8% |
| **Decided** | 27% | 5% | 8% | 11% | 15% | 4% | 5% | 7% | 9% | 11% | 3% | 4% | 9.5% |
| Accuracy < 70% | 27% | 5% | 8% | 11% | 3% | 4% | 5% | 1% | 2% | 3% | 3% | 1% | 7.6% |

Again chance, `r = 0.8`:

| Rule | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Catalog avg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Any mistake | 49% | 59% | 67% | 74% | 79% | 83% | 87% | 89% | 91% | 93% | 95% | 96% | 70.9% |
| 0/1/2 | 49% | 18% | 26% | 34% | 42% | 50% | 56% | 32% | 38% | 44% | 50% | 55% | 33.6% |
| **Decided** | 49% | 18% | 26% | 34% | 42% | 20% | 26% | 32% | 38% | 44% | 25% | 30% | 29.4% |
| Accuracy < 70% | 49% | 18% | 26% | 34% | 15% | 20% | 26% | 12% | 16% | 21% | 25% | 13% | 24.6% |

Catalog averages for the decided table at `r` = 0.95 / 0.9 / 0.8 / 0.7:
3.0% / 9.5% / 29.4% / 51.4%.

Known limits of any whole-mistake table: Again drops sharply where the
limit rises (decided table: 15% at 7 moves, 4% at 8, `r = 0.9`); 3-move
lines stay strict (27% at `r = 0.9`).

### 8.3 Hard share by Good rule (design arithmetic)

For the 2026-11-16 limits; section 8.6 gives the current rule.

Share of reviews that are Hard **because of mistakes** under the decided
mistake limits (slow reviews add more Hard, equally under both rules).
Same assumptions and script as section 8.2.

| Rule | `r` | 4 | 7 | 8 | 10 | 12 | 14 |
|---|---|---|---|---|---|---|---|
| Any mistake gives at most Hard | 0.95 | 17% | 26% | 33% | 39% | 44% | 51% |
| **Decided**: Good up to `L(M) − 1` | 0.95 | 17% | 26% | 5% | 7% | 10% | 3% |
| Any mistake gives at most Hard | 0.9 | 29% | 37% | 53% | 58% | 61% | 73% |
| **Decided**: Good up to `L(M) − 1` | 0.9 | 29% | 37% | 15% | 19% | 23% | 11% |

### 8.4 Published research behind the time constants

No source gives cut-offs for this task. The sources support the meaning of
each boundary and its order of magnitude:

| Finding | Source | Used for |
|---|---|---|
| Retrieval latency rises with longer lags and falls after retrieval practice; slow correct answers serve as a difficulty index | [PMC6289840](https://pmc.ncbi.nlm.nih.gov/articles/PMC6289840), [PMC4480221](https://pmc.ncbi.nlm.nih.gov/articles/PMC4480221) | Slow → Hard is grounded |
| SlimStampen raises an item's forgetting rate after slow correct answers, compares with the expected time per learner and item, and caps observed times because interruptions inflate them | [Mindwise Groningen](https://mindwise-groningen.nl/capturing-the-dynamics-of-learning-and-forgetting-through-adaptive-retrieval-practice/), [Sense et al. 2016](https://pubmed.ncbi.nlm.nih.gov/26748838/) | `CAP_MS`; the per-player alternative of 7.8 |
| ARTS spaces by accuracy and response time; one mastery criterion was 4 correct in a row, each under 7 s | [Mettler, Massey & Kellman 2011](https://kellmanlab.psych.ucla.edu/files/mettler_massey_kellman_2011.pdf), [CogSci 2020](https://cognitivesciencesociety.org/cogsci20/papers/0138/index.html) | `T_VERY_SLOW_MS` order of magnitude |
| FSRS uses no response time; an Anki add-on defaults to Easy under 1 s and Hard from 7 s, without justification | [Anki forum](https://forums.ankiweb.net/t/pass-fail-review-automatic-difficulty-rating-based-on-answer-time-beta-ver-official-thread/53872) | Comparable shape, not a source of values |
| Strong players encode chess relations automatically and in parallel | [Reingold et al. 2001](https://link.springer.com/article/10.3758/BF03196185) | Known moves are fast: `T_EASY_MS` |
| Online players think less in the opening than a value-of-computation model predicts, attributed to opening knowledge | [Russek et al. 2025](https://cocosci.princeton.edu/papers/RussekThinking2025.pdf) | Same |
| In 3-minute blitz, about 5 s (the slowest quarter of moves) marks real thinking | [Lichess blog](https://lichess.org/ublog/Kwxe88CS/redirect) | `T_SLOW_MS` below 5 s, since `T̄` is a mean over known moves |
| Pointing takes roughly 0.4–1.3 s per movement; dragging is slower; mouse and touch differ | [MacKenzie et al. 2009](https://yorku.ca/mack/hfes2009.html), [Microsoft Research](https://www.microsoft.com/en-us/research/?p=286148), [Wobbrock et al. 2013](https://faculty.washington.edu/wobbrock/pubs/chi-13.04.pdf) | `T_EASY_MS` leaves room for the physical move |

The constants are spaced by a factor of about 2.3–2.5
(1500 → 3500 → 8000 → 20000), matching the multiplicative spread of
response times.

### 8.5 Synthetic evidence under the earlier rule

Copied from the
[review dataset record, section 3.5](../review-dataset/record.md#35-evidence-for-choosing-the-boundaries),
which owns the measurement: measured on 2026-11-16 from the 2026-11-13
multiplicative-memory run (`ml/data/fsrs-synthetic-v2/train/`, all 300
synthetic clients, graded by the earlier rule). Synthetic only; human
accuracy and times are unmeasured.

Mistakes per review, over its 123,891 Repeating sessions: 0 in 61.6%, 1 in
24.3%, 2 in 9.3%, 3 in 3.3%, 4 or more in 1.5%. Under the earlier rule every
one of the 38.4% of reviews with a mistake was Again. Median accuracy after
one mistake by line length: 0.67 on 2–3 moves, 0.80 on 4–5, 0.83 on 6–7,
0.88 on 8–9 and 0.91 on 10 or more.

Grade shares of its 76,287 clean Repeating sessions, regraded from the
recorded times:

| Rule | Easy | Good | Hard |
|---|---|---|---|
| Earlier rule (baseline removed, 500 / 1,800 ms), as recorded | 31.5% | 65.1% | 3.4% |
| Mean time per move with the baseline kept, 500 / 1,800 ms | 5.8% | 85.5% | 8.7% |
| Mean time per move, candidate 800 / 2,100 ms (superseded) | 35.3% | 60.6% | 4.1% |

The candidate raised both boundaries by 300 ms, about the clients' median
baseline (302 ms), and changed 6.5% of clean grades. The decided bands of
section 3.4 replaced it; the shares relate the candidate to the earlier
rule only, not to where human recall changes.

### 8.6 The current rule in numbers (design arithmetic)

Computed on 2026-12-09 at `6dd53f8` with Python 3.13.5 by
[`evidence/2026-12-09-revised-arithmetic/revised_arithmetic.py`](evidence/2026-12-09-revised-arithmetic/revised_arithmetic.py)
(`python -I docs/topics/session-grading/evidence/2026-12-09-revised-arithmetic/revised_arithmetic.py`
from the repository root). Not a simulation or a measurement: every move
is right on its first attempt with chance `R` independently, and a missed
move's single retry is right with chance `r₂ = 0.5`. "Catalog avg" weights
each length by its learnable lines (section 3.2; all 1,243).

**The averages on the catalog of 2026-12-23.** The chance for one line length does
not depend on the catalog; only the "Catalog avg" columns below do, and they weight
by the 1,243 lines of 2026-12-08. The same script pointed at
`backend/tempo_demo.sqlite` on 2026-12-23, 1,466 lines, gives for the current rule
Again in 16.5%, 31.6%, 56.8% and 75.0% of reviews at `R` = 0.95, 0.9, 0.8 and 0.7.
At `R = 0.9` a second miss ends 29.0% and a mistake over the limit 2.5%; with a retry
that is always right Again is 10.8%; and 15.0% are Hard because of mistakes (18.8% if
any mistake gave at most Hard). The page shows these averages.

Again chance by line length (part 2):

| Rule | `R` | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 18 | Catalog avg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Current** (1 \| 2, `r₂` = 0.5) | 0.95 | 12% | 15% | 17% | 20% | 20% | 23% | 24% | 26% | 28% | 30% | 37% | 16.8% |
| **Current** | 0.9 | 25% | 29% | 34% | 38% | 38% | 41% | 44% | 47% | 50% | 53% | 63% | 32.1% |
| **Current** | 0.8 | 47% | 54% | 61% | 66% | 64% | 68% | 72% | 76% | 79% | 82% | 90% | 57.5% |
| Current limits, retry always right | 0.9 | 8% | 11% | 15% | 19% | 5% | 7% | 9% | 11% | 13% | 16% | 27% | 11.0% |
| 2026-11-16 (0/1/2/3, retries until right) | 0.9 | 8% | 11% | 15% | 4% | 5% | 7% | 9% | 11% | 3% | 4% | 10% | 9.2% |

Catalog averages for the current rule at `R` = 0.95 / 0.9 / 0.8 / 0.7:
16.8% / 32.1% / 57.5% / 75.7%. At `R` = 0.9 the 2026-11-16 rule averages
9.2% over the same learnable lines (55.4% at 0.7).

How an Again review ends at `R = 0.9` (part 3): a second miss on one move
causes most of it, 22.5% of reviews on 5-move lines up to 50.9% on 14-move
lines (29.5% over the catalog); a mistake over the limit adds 0.7% to 4.7%
(2.6% over the catalog). The scheduler does not let `R` fall to 0.9: it
makes a line due when its pass chance falls to 0.9, at `R*(M)` (part 5,
below), where Again is 10% on every length by construction.

Share of reviews that are Hard because of mistakes (part 4; slow reviews
add more Hard):

| Rule | `R` | 5 | 8 | 9 | 10 | 12 | 14 | Catalog avg |
|---|---|---|---|---|---|---|---|---|
| Any mistake gives at most Hard | 0.95 | 10% | 14% | 16% | 18% | 20% | 21% | 12.9% |
| **Current**: Good up to `L(M) − 1` | 0.95 | 10% | 14% | 2% | 2% | 2% | 3% | 9.6% |
| Any mistake gives at most Hard | 0.9 | 16% | 19% | 24% | 24% | 25% | 24% | 19.0% |
| **Current**: Good up to `L(M) − 1` | 0.9 | 16% | 19% | 4% | 5% | 6% | 6% | 14.9% |

Per-move target `R*(M)` for a 0.9 pass chance, the pass chance at `R =
0.9`, and the days until a line is due for stability `S = 10` days under
the example decay `C = 0.5` and the decay `w20 = 0.119761` of the weights
the app loaded until 2026-12-12 (part 5; section 3.8 gives the refit's days
for three lengths):

| `M` | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `L(M)` | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| `R*(M)` | 0.9599 | 0.9665 | 0.9713 | 0.9749 | 0.9768 | 0.9791 | 0.9810 | 0.9825 | 0.9839 | 0.9850 | 0.9883 |
| Pass chance at `R` = 0.9 | 0.755 | 0.709 | 0.664 | 0.622 | 0.624 | 0.591 | 0.559 | 0.528 | 0.499 | 0.471 | 0.371 |
| Days (C = 0.5, S = 10) | 3.6 | 3.0 | 2.6 | 2.2 | 2.1 | 1.8 | 1.7 | 1.5 | 1.4 | 1.3 | 1.0 |
| Days (`w20` = 0.119761, S = 10) | 2.89 | 2.33 | 1.95 | 1.68 | 1.54 | 1.37 | 1.23 | 1.12 | 1.03 | 0.95 | 0.73 |

The `w20` = 0.119761 days divided by 10 are the `r₂ = 0.5`, target 0.9 column of
section 3.8 (0.29 S, 0.17 S, 0.14 S and 0.10 S at 5, 8, 10 and 13 moves),
and `R*(18) = 0.9883` is the value of `backend/tests/test_line_scheduling.py`.
The script also prints `R*` for 1 to 4 moves (0.8000, 0.9000, 0.9332,
0.9499), lengths no learnable line has.

The 8-move dip of section 6.8 shows in the pass-chance row: 0.622 at 8
moves against 0.664 at 7 and 0.624 at 9. It is gone above a recall of about
0.909, so also at the recall where lines come due.

## 9. Validation plan

Steps 2 to 5 are not run; step 1 is run in part. In this order:

1. **Simulation.** Regenerate synthetic data under the current rule
   (section 6.10) and check that FSRS's predicted pass chance matches the observed
   pass rate for short (3–5), medium (6–9) and long (10+) lines, and that
   long lines do not accumulate higher difficulty than short ones.
   *Run in part:* the [2026-12-09 refit experiment](../../../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md#results)
   compared predicted and observed pass rates for 5 to 12 and 13 or more
   moves on simulated players. On its first test players the shipped refit
   predicts 0.779 where 0.772 passed at 5 moves, 0.560 against 0.554 at 8,
   and 0.352 against 0.388 at 13 or more. The difficulty check is not run,
   and lines of 3 and 4 moves are no longer in the learnable catalog.
2. **`T_EASY_MS` from the physical floor.** Once the app stores browser
   times, estimate the move floor from the fastest first-try correct moves
   (for example the 5th percentile) and check that `T_EASY_MS` leaves a
   recognition margin above it.
3. **`T_SLOW_MS` and `T_VERY_SLOW_MS` from the next review.** Check that
   reviews above each boundary are followed by more mistakes at the line's
   next review; move a boundary to where that failure rate clearly rises.
4. **Device check.** Compare mouse and touch players' band shares. If touch
   players rarely reach Fast, `T_EASY_MS` measures the device.

The simulator cannot set the time constants or `r₂`: its times and retries
come from modelled players.
5. **Retry chance.** Once the app stores real reviews, measure the share of
   missed moves whose retry is right, by line length and by pass chance
   before the review, and compare it with `r₂ = 0.5` (section 6.6).

## 10. Source coverage and verification limits

Inspected on 2026-11-16 at `d69e01d` by targeted reads and searches, not
full-file audits: `ml/tempo_ml/simulator/grading.py`
(`calculate_session_grade`), `simulator/clients.py` (grading calls, lapse
and `reps` handling), `simulator/memory/multiplicative.py`,
`simulator/generate.py` (`p_clean`), `fsrs/model.py` (`load_cards`, pass
label), `backend/ml_engine.py` (`grade_session`, `schedule_review`),
`backend/practice_controller.py` (`submit_move`, `elapsed_ms`) and
`frontend/src/components/LessonPage.tsx` (`wrongMove`, relearn prompts,
`gradeReason`). Nothing was changed or executed in them. The only run was
the section 8 script. No simulation, training, app session or human
measurement was performed for this record.

Implementation check on 2026-11-17 at `7ef4fe7` (`main`), Python 3.13 and
Node with `--experimental-strip-types`: targeted reads of
`backend/ml_engine.py`, `backend/practice_controller.py`,
`frontend/src/components/LessonPage.tsx`, `frontend/src/lib/grading.ts`,
`ml/tempo_ml/simulator/grading.py` and `simulator/clients.py`.
`python -m unittest backend.tests.test_session_grading` passed 8 of 8
tests, including the section 3.7 vectors;
`node --experimental-strip-types --test tests/grading.test.mjs` in
`frontend/` passed 3 of 3. The 14 section 3.7 vectors were also run
directly against the simulator's `calculate_session_grade` and all gave the
listed grades. The full ML test suite was not run, because pytest was not
installed in that environment.

Page sync check on 2026-11-25 at `54c6d0c`: targeted reads of
`LessonPage.tsx` (`wrongMove`, `allowedMoves`, `submit`, `relearn`,
`REVIEW_HINT_LIMIT`), `backend/ml_engine.py` (`grade_details`, constants),
`ml/tempo_ml/simulator/grading.py` and the history of
`backend/fitted_global.csv`. They updated sections 1, 4, 5.4 and 7. Section
4's statement that wrong attempts equal mistakes in the browser is read from
the code; no browser session was run.

Revision check on 2026-12-09 at `6dd53f8` (`main`), Python 3.13.5, for the
move of section 11 into sections 3 to 8: targeted reads of
`backend/ml_engine.py` (`mistake_limit`, `RETRY_CHANCE`, `p_pass`,
`grade_details`), `backend/tests/test_session_grading.py` and
`ml/tempo_ml/simulator/grading.py`. `python -m unittest
backend.tests.test_session_grading backend.tests.test_line_scheduling` ran
25 tests, all passing, including the section 3.7 vectors. Vectors 1 to 13
were also run against the simulator's `calculate_session_grade` (with
`double_miss=True` for vector 13) and gave the listed grades; vector 14
(giving up) and vector 15 (part-way) have no simulator path. The section
8.6 script ran. No browser session, simulation or training was run for
this check.

Open-items check on 2026-12-23 at `3f44a63` (`main`), Python 3.14 on
Windows: every item of section 6 compared with targeted reads of
`backend/practice_controller.py`, `backend/ml_engine.py`,
`backend/learning.py`, `ml/tempo_ml/simulator/`, `ml/tempo_ml/fsrs/` and the
two December experiments. It corrected sections 6.2, 6.8, 6.10 and 9 and
added 6.11. `backend.tests.test_review_flow` and
`backend.tests.test_learning_batches` passed 27 of 27 tests, and the
[2026-12-23 script](evidence/2026-12-23-known-weaknesses/known_weaknesses.py)
ran. No simulation, training or browser session was run, and the hosted
database was not looked at.

## 11. Accepted revision: Repeating without hints (2026-12-09, not implemented)

**Moved on 2026-12-09.** The heading keeps its original date and words so
that links to it hold; the revision is implemented, part-way lines in the
app only (section 1). Its content now lives in the body of this record:

| Former section | Now |
|---|---|
| 11.1 Status and decision | Sections 1 and 7.11 |
| 11.2 Review behaviour | Section 4.1 |
| 11.3 Mistake limits by line length | Section 3.2 |
| 11.4 Decision procedure | Section 3.5 |
| 11.5 Part-way lines in a review session | Section 4.3 |
| 11.6 Replays and leaving a review | Section 4.2 |
| 11.7 Pass chance and scheduling | Section 3.8 |
| 11.8 Test vectors | Section 3.7 |
| 11.9 Implementation targets and what is not done | Sections 5 and 6 |

Section 11.10, the finished handoff for the review flow and the Repeating
screen, was deleted on 2026-12-09 with the owner's approval; the three
choices it left open are recorded in the
[App & Practice record](../app-practice/app-practice.md#review-replays-and-leaving),
and Git history keeps its text (`6dd53f8`). Source comments that cite
sections 11.2 to 11.7 are mapped by the table above.

## Page presentation and numeric sources

The page `index.md` is generated: `page.tmpl` holds its text and the
hand-drawn grade map (Figure 5), and `page_figures.py` draws the other
figures and slide faces from the numbers of this record. Regenerate with
`python docs/topics/session-grading/page_figures.py` from the repository
root; `--check` fails when `index.md` differs. Edit `page.tmpl`, never
`index.md`. The label styles live in `session-grading.css`. Since
2026-12-09 the page has one tab and explains the current rule; the earlier
"What we propose to change" tab (a 20% allowance proposal) was removed with
the owner's approval. Since 2026-12-22 the page explains the rule on its own
terms and compares it with no earlier rule, because a new reader does not
know that one existed (a project member's request). This record keeps the
history: sections 7.1 and 7.10 the earlier rules, sections 8.2, 8.3, 8.5 and
8.6 their numbers. The page's former chapter anchor `earlier-rule` now marks
the paragraph that links section 7.

| Displayed numbers or construction | Source |
|---|---|
| Mistake limits 1 / 2, Good limits 0 / 1, length bands 8 or fewer \| 9 or more; learnable lines 1,176 (80.2%), 290 (19.8%), 1,466; lines by length | Section 3.2 |
| 1500 / 3500 / 8000 / 20000 ms; band conditions | Section 3.4 |
| Decision procedure and end reasons | Section 3.5 |
| Grade table, at most `L(M) + 1` mistakes | Section 3.6 |
| Grades for 0 to 3 mistakes on an 8- and a 10-move line in the Normal band (Figure 6) | Sections 3.2, 3.5 and 3.6 |
| Test vector values (Figures 1, 2 and 4, worked examples) | Section 3.7 |
| Pass-chance formula, `r₂ = 0.5`, target 0.9, 0.96 to 0.99, intervals in units of `S` for targets 0.9 and 0.8 and, at 5 and 10 moves, for a sure retry (column "Current limits, no retries"), `w20 = 0.119761`, the refit's `w20 = 0.117834` | Section 3.8 |
| Review behaviour, replays, leaving, part-way lines | Sections 4.1 to 4.3 |
| Commit `6dd53f8`; 3,600,000 ms | Sections 5.3 and 10 |
| Open items, weaknesses (8-move dip) | Sections 6.1 to 6.10 |
| Research figures (0.4–1.3 s, 5 s, 7 s, 1 s, factor 2.3–2.5) | Section 8.4 |
| Again chances by length, with the retry chance and with a sure retry (Figure 3), averages 16.8% / 32.1% / 57.5% / 75.7% and 11.0%; second-miss and over-limit shares; Hard shares by Good rule at 10 moves and recall 0.9 (24 and 5 of 100, chapter "Good with mistakes"); `R*(M)`, pass chance at 0.9 and days (table, Figure 7); 10% Again at `R*` | Section 8.6 |
| Validation checks (Figure 8) | Section 9 |
| Revision check of 2026-12-09 | Section 10 |
