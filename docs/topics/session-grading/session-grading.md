# Session Grading

## 1. Scope and status

This record is the canonical specification of the **session grading
function**: the rule that turns one finished Repeating Mode review of a line
into an FSRS grade (1 Again, 2 Hard, 3 Good, 4 Easy).

| Item | Owner |
|---|---|
| Grading specification, decisions, rationale, implementation targets | this record |
| Human explanation | [`index.md`](index.md) |
| Session export columns and the earlier synthetic evidence | [Review dataset record](../review-dataset/record.md), sections 2 and 3 |
| Runtime grading path in the app | [System architecture record](../system-architecture/system-architecture.md#initial-card-grading-and-update) |
| Browser timing and Repeating screens | [App & Practice record](../app-practice/app-practice.md) |
| Synthetic move times and hidden memory | [Synthetic-client record](../synthetic-clients/record.md) |
| Pass label and fitting | [FSRS training record](../fsrs-training/fsrs-training.md) |

**Status (2026-11-25): decided and implemented in the app, the simulator,
training and evaluation; synthetic data regenerated and weights retrained.**
The rule in section 3 was decided in the 2026-11-16 grading discussion and
implemented in commit `52e9535` (sections 5.1 and 5.3): the simulator
(`ml/tempo_ml/simulator/grading.py`) and the app (`backend/ml_engine.py`)
both apply it. The move-recall change completes section 5.2 and retrains on
regenerated data in the dated experiment
[`ml/experiments/2026-11-16-move-recall`](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md)
(section 5.4). Synthetic datasets and weights recorded before it were
graded with the earlier rule (section 7.1). Since `fd3fe89` (2026-11-17) the
app's `backend/fitted_global.csv` is that experiment's per-move A1c-pass fit
of seed 20261111, trained on data graded with this rule; the app's scheduler
still works at line level, and which weights ship with which scheduler is a
team decision
([move recall record, section 7.4](../move-recall/move-recall.md#74-which-weights-ship);
[worklog, 2026-11-17](../../worklog.md#2026-11-17-record-the-per-move-runtime-weights-in-the-project-context)).
Before `fd3fe89` the app's weights were graded with the earlier rule.
Section 5 tracks the implementation work; section 6 lists what is still
open. Section 11 holds new proposals under discussion, added on
2026-12-07; none of them is decided or built.

The time boundaries in section 3.4 are **starting values chosen from
published orders of magnitude, not calibrated against human data**
(section 8.4). Section 9 says how to check them once the app records
browser times.

## 2. Terms

| Term | Definition |
|---|---|
| Review | One Repeating Mode session on one line, played to the end. A wrong move is taken back and retried until it is right. |
| `M` | Number of moves the **player** plays in the line (the player's side only; every ply when the side is Both). |
| Mistake | A player move whose **first** attempt was wrong. Further wrong attempts on the same move do not add mistakes. |
| `k` | Number of mistakes in the review, `0 ≤ k ≤ M`. |
| Accuracy | `(M − k) / M`. Shown to people; the rule uses `k` and `M`, not this share. |
| Mistake limit `L(M)` | The most mistakes a review of a line of length `M` may have without being Again (section 3.2). |
| Good limit `G(M)` | `max(0, L(M) − 1)`: the most mistakes a review may have and still be Good. |
| Timed move | A player move that was right on its first attempt and is not the line's first player move. |
| Move time | Browser-measured time from the moment the position is ready for the player's move to the moment the player plays it (section 3.3). |
| `T̄` | Mean of the capped move times of the timed moves (section 3.3). |
| Time band | Fast, Normal, Slow or Very slow, from `T̄` (section 3.4). |

## 3. The decided rule

### 3.1 Inputs and output

The function receives, for one finished review:

- `M`, the line's player move count;
- for each player move: whether its first attempt was right, and its
  browser-measured time of the first attempt in milliseconds.

It returns one grade: 1 Again, 2 Hard, 3 Good or 4 Easy. It optimizes
nothing and has no per-player parameters. There is no physical baseline:
nothing is subtracted from any time.

### 3.2 Mistake limits by line length

| Line length `M` | Mistake limit `L(M)` | Good limit `G(M)` | Catalog lines |
|---|---|---|---|
| 3 or fewer | 0 | 0 | 164 (6.0%) |
| 4–7 | 1 | 0 | 2,000 (73.6%) |
| 8–12 | 2 | 1 | 528 (19.4%) |
| 13 or more | 3 | 2 | 27 (1.0%) |

Catalog counts are measured (section 8.1). The largest limit is 3, so a
review with 4 mistakes is Again on every line. When the rule was decided,
the app forced a relearn after 4 wrong attempts; since `42a6810` it ends a
review at the fifth mistake (section 4.2).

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

Retry attempts and hint-copying time never enter `T̄`; mistakes are counted
once, in `k`.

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
L = mistake_limit(M)            # section 3.2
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

### 3.6 Full grade table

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

### 3.7 Test vectors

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

## 4. Interaction with the app's Repeating screen

### 4.1 Hints after mistakes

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

### 4.2 Relearning ends a review as Again

A fifth mistake ends the review with a prompt whose only action is Learn
this line again (`LessonPage.tsx`: `showRelearnChoice`, `relearn`).
Choosing it abandons the review and saves it as Again
(`practiceRequest("review/abandon")`) before Learning starts. This is the
player reporting that they do not remember the line, so Again is correct.
The backend accepts this early closure after any recorded mistake
([App & Practice record](../app-practice/app-practice.md#screens-and-practice)).

A review finished in the browser therefore has at most 4 mistakes
(inferred as in section 4.1). Four mistakes are over every mistake limit
(the largest is 3, section 3.2), so such a review is Again by the rule as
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

### 4.3 Scope

The rule grades unassisted Repeating reviews only. Grading guided Learning
sessions is not covered (section 6.2).

## 5. Implementation targets

Sections 5.1 and 5.3 are done (commit `52e9535`, 2026-11-16). Section 5.2
is done (item 1 in `52e9535`, item 2 in the move-recall change); section 5.4
items 1 and 2 are done, item 3 is open. The items below keep their original
wording; each subsection states its status.

### 5.1 Simulator (`ml/tempo_ml/simulator/`)

**Done** in `52e9535`. `grading.py` exposes
`calculate_session_grade(first_correct, first_times_ms)`, `mistake_limit`
and `time_band` with the section 3.4 constants; `clients.py` grades from
each move's first attempt and treats a review as a lapse only when it is
Again. Item 3's `reps` rule and the memory update for a non-Again review
with mistakes were settled by the move-recall change (section 6.1).

1. `grading.py`: replace `calculate_session_grade(blunder_count,
   total_time_ms, num_moves, baseline_ms)` with a function implementing
   section 3. Inputs: `M`, per-move first-attempt correctness and per-move
   first-attempt time. Remove `EASY_MAX_DELAY_MS`, `GOOD_MAX_DELAY_MS` and
   the baseline argument; add the four constants of section 3.4 and the
   mistake-limit table of section 3.2.
2. `clients.py` (`_finish` and the Repeating path near the current
   `calculate_session_grade` calls): pass per-move data. Simulated move
   times include `baseline_ms` as part of the physical move; keep it in the
   time, do not subtract it.
3. Lapse handling: `clients.py` treats any blunder as a lapse
   (`blundered = any(...)`, `after_lapse`, `last_review_lapsed`,
   `next_reps(..., blundered=...)`). Switch the lapse condition to
   `grade == AGAIN`. The memory update for a non-Again review with
   mistakes is open (section 6.1).
4. Guided sessions currently go through the same grading call with no
   mistakes; keep that path working (section 6.2).
5. Tests in `ml/tests/test_simulator.py`: replace the old threshold tests
   with the vectors of section 3.7.

### 5.2 Training and evaluation (`ml/tempo_ml/fsrs/`, `ml/tempo_ml/evaluate/`)

**Done.** Item 1 in `52e9535`: the `fsrs/model.py` docstring says a pass
means the review was not Again. Item 2 in the move-recall change:
`generate.py` writes `p_pass` (the chance of at most `L(M)` mistakes,
`ml/tempo_ml/pass_chance.py`) instead of `p_clean`; `evaluate/metrics.py`
`Truth` reads it, and the simulator-only arm `--arm true-recall`, which
replaces `--target true`, reads the hidden per-move recall. The days metric
follows the 0.9 pass chance
([move recall record, section 3.5](../move-recall/move-recall.md#35-evaluation-follows-the-pass-meaning)).

1. The pass label stays `grade > 1` (`fsrs/model.py`, `load_cards`), but its
   meaning changes from "no mistakes" to "mistakes within `L(M)`". Update
   the module docstring that says the line was played without a blunder.
2. Hidden truth: `generate.py` writes `p_clean = R^M` for Repeating rows.
   The matching truth for the new pass label is the chance of at most
   `L(M)` mistakes:
   `p_pass = Σ_{k=0..L(M)} C(M,k) (1−R)^k R^(M−k)`.
   Decide whether to rename the column or add `p_pass` beside `p_clean`;
   the `--target true` diagnostic and `evaluate/metrics.py` `Truth` must
   read the chosen column.

### 5.3 App (`backend/`, `frontend/`)

**Done** in `52e9535`. `LessonPage.tsx` starts a clock when the player's
position is ready and sends each attempt's time as `response_time_ms` with
the move. `practice_controller.py` stores it; a missing time falls back to
the server's own interval, and a time outside 0 to 3,600,000 ms is
rejected (`checked_response_time`). `ml_engine.py` `grade_details` applies
section 3 to the stored attempts with no baseline parameter and returns the
grading breakdown, which `frontend/src/lib/grading.ts`
(`gradeExplanation`) explains on the result screen. Abandoning a review is
passed to the scheduler as a forced Again; the relearn prompts are
unchanged.

1. Browser timing: measure each attempt's time in `LessonPage.tsx` as in
   section 3.3 and send it with the move request; the backend stores it in
   `practice_events.response_time_ms` instead of the server interval from
   `practice_controller.py` (`elapsed_ms`). The API change belongs to the
   App & Practice record. Decide how the server treats a missing or
   implausible client time.
2. `backend/ml_engine.py` `grade_session(attempts, baseline_ms)`: implement
   section 3 from the stored attempts. `M` is the number of distinct
   `move_index` values; `k` is the number of those whose first attempt
   (lowest `event_id`) is wrong; the first player move is the smallest
   `move_index`. Remove the `baseline_ms` parameter and its constructor
   argument.
3. `LessonPage.tsx` grade explanations (`gradeReason` and the result text
   "Any mistake means Again") must describe the new rule.
4. Keep the relearn prompts and the abandon-as-Again path (section 4.2).

### 5.4 Data and documentation

**Items 1 and 2 done, item 3 open.** Item 1: the move-recall experiment
regenerated three populations under this rule and retrained the weights
([summary](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md)).
Since `fd3fe89` the app loads that experiment's per-move A1c-pass fit (seed
20261111) as `backend/fitted_global.csv`, while its scheduler stays line-level;
which weights ship is a team decision
([move recall record, section 7.4](../move-recall/move-recall.md#74-which-weights-ship)).
Item 2: the review dataset, synthetic-player and training records follow.

1. Regenerate synthetic datasets and retrain weights; record them as new
   dated experiments. Existing experiments stay as historical results of
   the earlier rule.
2. Update the review dataset record section 3, the system architecture
   record's grading paragraph and the pages that explain them, so that they
   describe the implemented rule.
3. Consider exporting `M`, `k` and `T̄` (or per-move times) in the session
   CSV so grades can be recomputed if boundaries change (section 6.3).

## 6. Open items

Items 6.2, 6.3 and 6.5 are open; 6.1 is resolved. Item 6.4 is a trade-off accepted on
2026-11-16, kept here because it qualifies `CAP_MS`.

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

The simulator grades guided sessions by latency with perfect accuracy; they
update state but are excluded from the training loss. Whether they use the
section 3.4 bands, a fixed grade or no grade is not decided. Since
`52e9535` they pass through `calculate_session_grade` with no mistakes, so
in effect they use the section 3.4 bands (Easy, Good or Hard). The app
grades no Learning session, and since 2026-11-17 a line's first review is due
on the player's next day ([first review timing](../../open/first-review-timing.md)).
The simulator does not match this yet; that change is deferred.

### 6.3 Exported inputs

The seven-column session export has neither `M` nor `k` nor `T̄`, so a
dataset cannot be regraded from the CSV alone. Adding them is recommended,
not decided.

### 6.4 One pause on 3-move lines

A 3-move line has two timed moves, so one capped pause (20000 ms) plus one
quick move gives `T̄ = 10500`, Very slow, Hard (test vector 3). From 4 moves
up this cannot happen. Accepted on 2026-11-16 as real struggle on a short
line; lowering `CAP_MS` to 15000 would remove it at the cost of a weaker
time signal on every line.

### 6.5 Calibration of the time constants

The section 3.4 values await the checks of section 9.

## 7. Decisions and rationale

All decided 2026-11-16 unless marked.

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

- First-try correct only: keeps accuracy and time independent; retries and
  hint copying would otherwise count a mistake twice.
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

Decided for the prompts at 2 and 4 wrong attempts. The Repeating screen
changed in `42a6810` (2026-11-17) to four hints and an end at the fifth
mistake; section 4.2 explains why the rule still fits.

## 8. Evidence

### 8.1 Catalog line lengths (measured)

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

## 9. Validation plan

Not run. In this order:

1. **Simulation.** After section 5.1–5.2, regrade or regenerate synthetic
   data and check that FSRS's predicted pass chance matches the observed
   pass rate for short (3–5), medium (6–9) and long (10+) lines, and that
   long lines do not accumulate higher difficulty than short ones.
2. **`T_EASY_MS` from the physical floor.** Once the app stores browser
   times, estimate the move floor from the fastest first-try correct moves
   (for example the 5th percentile) and check that `T_EASY_MS` leaves a
   recognition margin above it.
3. **`T_SLOW_MS` and `T_VERY_SLOW_MS` from the next review.** Check that
   reviews above each boundary are followed by more mistakes at the line's
   next review; move a boundary to where that failure rate clearly rises.
4. **Device check.** Compare mouse and touch players' band shares. If touch
   players rarely reach Fast, `T_EASY_MS` measures the device.

The simulator cannot set the time constants: its times come from modelled
players.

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

## 11. New grading proposals (2026-12-07, under discussion, not decided)

**Status (2026-12-07): proposals only. Nothing in this section is decided,
implemented or measured.** Sections 3 to 10 describe the rule the app and
the simulator run today; they stay in force until the team accepts a
change in words. The existing proposals are in "Proposal examples" below
and on the page's tab "What we propose to change"; this section does not
change them. It adds five new ideas, N1 to N5, each with what happens today,
what is proposed, its whole flow and what is still open. The page shows them
as new chapters after the existing proposal chapters.

### 11.1 What the new ideas build on

The new ideas assume the existing proposals: a line after the first in a
session starts where it leaves the line before, and the unbroken run of
shared moves right on the first try is credited (R20); a wrong move is
retried without hints (R21); corrections come after the review (R22); the
review stops when the allowance is exceeded, and the player may end it with
Again; the allowance is taken from the full line length. They work with
either allowance the team chooses, written `A(M)` below: today's limit
`L(M)` (section 3.2), which "Proposal examples" uses, or the 20% allowance
capped at 3 shown in the tab's allowance chapter.

| Term | Definition |
|---|---|
| Credited move | A shared player move right on its first attempt in the line before, in the same session. It counts as right and is not played again. |
| Fresh move | A player move played in this review. `F` is their number. |
| Branch point | The last position a line shares with the line played before it in the session. |

### 11.2 Worked lines

Two Black lines of the catalog's Alekhine Defense family
(`backend/tempo_demo.sqlite`) share their first six Black moves and branch
at White's seventh move:

| Line | `line_id` | Player moves `M` | `L(M)` | `G(M)` | Black moves |
|---|---|---|---|---|---|
| Four Pawns Attack, Tartakower Variation | 993 | 11 | 2 | 1 | 1…Nf6 2…Nd5 3…d6 4…Nb6 5…dxe5 6…Nc6 7…Bf5 8…e6 9…Qd7 10…O-O-O 11…Be7 |
| Four Pawns Attack, Ilyin-Zhenevsky Variation | 990 | 8 | 2 | 1 | 1…Nf6 2…Nd5 3…d6 4…Nb6 5…dxe5 6…Nc6 7…Bg4 8…fxe6 |

After 6…Nc6 White plays 7.Be3 in the Tartakower line and 7.Nf3 in the
Ilyin-Zhenevsky line. Played after a Tartakower review whose six shared
moves were all right on the first try, the Ilyin-Zhenevsky line has 2 fresh
player moves, 7…Bg4 and 8…fxe6. It ends on White's 9.c5, which the player
does not answer. The worked examples use `A(M) = L(M)`; under the 20%
allowance `A(8) = 1`.

### 11.3 The five new ideas

- **N1. A minimum timing sample.**
  *Today:* the time band comes from the mean of all timed moves, however
  few; with none it is Normal (section 3.3, step 5).
  *Proposed:* time may change the grade only when at least
  `MIN_TIMED = 3` moves are timed; with fewer the band is Normal.
  *Flow:* count the timed moves (first-try right, not the first fresh move,
  not credited); below 3, use Normal; otherwise compute `T̄` and its band as
  today; look up the grade as today.
  *Why:* after credit the Ilyin-Zhenevsky line has one timed move (7…Bg4 is
  the first fresh move and untimed; 8…fxe6 is timed), so one move would
  decide Easy against Good.
  *Side effect on today's rule:* a 3-move line has at most 2 timed moves, so
  its reviews without mistakes are always Good: 164 lines (6.0%,
  section 8.1) lose Easy and lose the single-pause Hard of section 6.4.
  *Open:* the number 3; the alternative of also counting the credited
  moves' times measured in the line before in the same session.
- **N2. A missed shared move counts in the next line too.**
  *Today:* each review starts at move 1, so a shared move is tested again
  in every line.
  *Under the existing proposal:* credit stops at the first missed shared
  move `j`, and the next line restarts at move `j` and tests it again,
  moments after its retry in the line before, so that attempt is not a
  recall test.
  *Proposed:* the missed shared move counts as one mistake in the next line
  as well, and it is replayed without being judged or timed; later shared
  moves are tested as fresh moves.
  *Flow:* line 1 records the miss at `j` and its retry; line 2 restarts at
  `j`, the board plays the right move at `j` for the player (no hint
  needed, the retry already showed it), `k` starts at 1, and the rest is
  graded as usual.
  *Why:* under per-move recall a line passes only if every move is
  recalled ([move recall record](../move-recall/move-recall.md)), and the
  shared move belongs to both lines.
  *Open:* whether the board plays the move or the player must play it
  without it counting; whether the carried mistake also counts towards the
  stop rule.
- **N3. A stuck-move exit.**
  *Today:* an arrow shows the move after each of the first four mistakes
  (section 4.1), so a player is never stuck on one position.
  *Under the existing proposal:* no hints, so a player who does not know a
  move can only guess until a guess is right.
  *Proposed:* after `STUCK_ATTEMPTS = 3` wrong attempts on the same
  position the review ends as Again, as the player's own Again would, and
  the corrections follow.
  *Flow:* first wrong attempt, one mistake, retry; second and third wrong
  attempts on that position add no mistakes; the third ends the review;
  grade Again saved; corrections shown.
  *Why:* guessing gives no recall evidence and turns the review into trial
  and error; mistakes still count once per move, so the grade rule is
  unchanged.
  *Open:* the number 3; whether the screen shows the attempts left.
- **N4. Replay the corrections once.**
  *Today:* after a review with mistakes the screen shows the grade and, after
  Again, offers Learn this line again (section 4.2).
  *Under the existing proposal:* the missed moves are shown with the right
  move after the review.
  *Proposed:* after the corrections the player plays each missed position
  once more without hints. The replay is saved as practice and does not
  feed FSRS, like study moves in the Learning proposal.
  *Flow:* review ends; grade saved and FSRS updated; corrections shown;
  the board sets up each missed position in line order and the player plays
  it; a wrong replay shows the right move again and moves on; the next
  review date is the one FSRS already set.
  *Why:* seeing a correction is passive; playing it once is active recall
  of exactly the moves that failed, without touching the grade.
  *Open:* whether the replay is offered or required; whether replay moves
  are kept for later analysis of first-review memory.
- **N5. Never pass with every fresh move missed.**
  *Today:* every review plays the whole line, so `F = M`.
  *Under the existing proposal:* the allowance `A(M)` of the full line
  applies to `F` fresh moves; when `F ≤ A(M)`, a review with every fresh
  move wrong still passes.
  *Proposed:* a review is Again when `k > min(A(M), max(0, F − 1))`;
  otherwise it is graded as today with the full line's limits.
  *Flow:* count the fresh moves; take the smaller of the full-line
  allowance and `F − 1`; Again above it; otherwise the grade of
  section 3.5 with `M`.
  *Why:* a pass should mean at least one fresh move was recalled.
  *Effect:* nothing changes when `F > A(M)`. For the Ilyin-Zhenevsky line
  after credit (`F = 2`, `A = L(8) = 2`), the N5 limit is 1: one miss is
  graded as today (`k = 1 ≤ G(8) = 1`, Good when Fast or Normal), two are
  Again. Under the 20% allowance `A(8) = 1` and N5 changes
  nothing for this line.
  *Open:* whether a review at the N5 limit is Hard, as a review at `L(M)`
  is today (here one miss would then be Hard).

### 11.4 Worked scenarios

Times are example inputs. `A(M) = L(M)`.

| # | Review | Today | Existing proposals | With the new idea |
|---|---|---|---|---|
| S1 | Ilyin-Zhenevsky alone, 7…Bg4 missed, every other move 1000 ms | `M = 8`, `k = 1 ≤ G = 1`; 6 timed moves, `T̄ = 1000`, Fast: **Good** | Same, from move 1: **Good** | N1: 6 timed moves, unchanged: **Good** |
| S2 | Tartakower clean, then Ilyin-Zhenevsky with 7…Bg4 missed, 8…fxe6 at 1000 ms | Two reviews from move 1 | 6 credited, `F = 2`, `k = 1`; 1 timed move, Fast: **Good** | N1: Normal band; `k = 1 ≤ G`: **Good** |
| S3 | Tartakower clean, then Ilyin-Zhenevsky with both fresh moves missed | Two reviews from move 1 | `k = 2 = L(8)`: **Hard** | N5: limit 1, `k = 2 > 1`: **Again** |
| S4 | Tartakower with 4…Nb6 missed, then Ilyin-Zhenevsky with its other moves right at 1000 ms | Two reviews from move 1 | Credit 1…Nf6 to 3…d6; 4…Nb6 tested again, right: `k = 0`, `F = 5`; 4 timed moves, Fast: **Easy** | N2: `k = 1` carried, 4 judged moves; 3 timed, Fast: **Good** |
| S5 | Ilyin-Zhenevsky alone, 7…Bg4 wrong three times | Arrow after the first wrong attempt; played on; `k = 1`: **Good** or **Hard** by time | Retries without an arrow until right | N3: third wrong attempt ends the review: **Again**, corrections, then N4 replay of 7…Bg4 |

### 11.5 Checks before any adoption

Not run. Add test vectors S1 to S5 to section 3.7's set and run them in the
app and the simulator; add zero, one, two and three timed moves (N1), a
shared miss at the first and at the last shared move (N2), two and three
wrong attempts on one position (N3), a replay with a wrong move (N4) and
`F` equal to 1, `A(M)` and `A(M) + 1` (N5). The simulator must produce the
stuck exit and store replay moves apart from reviews. Section 9's checks
then compare predicted pass chance with later outcomes by line length. A
person plays S1 to S5 in the browser before the change is reported as
working, and the record and the page change in the same deliverable as the
code.

| Setting | Starting value | Idea |
|---|---|---|
| `MIN_TIMED` | 3 timed moves | N1 |
| `STUCK_ATTEMPTS` | 3 wrong attempts on one position | N3 |

Both are starting values, not measured choices.

## Page presentation and numeric sources

The page `index.md` is generated: `page.tmpl` holds its text and the
hand-drawn Figures 2, 4 and 5, and `page_figures.py` draws the other figures
and slide faces from the numbers of this record. Regenerate with
`python docs/topics/session-grading/page_figures.py` from the repository
root; `--check` fails when `index.md` differs. Edit `page.tmpl`, never
`index.md`. The label styles live in `session-grading.css`.

| Displayed numbers or construction | Source |
|---|---|
| Mistake limits 0/1/2/3, Good limits 0/0/1/2, length bands 3 \| 4–7 \| 8–12 \| 13+ | Section 3.2 |
| 1500 / 3500 / 8000 / 20000 ms; band conditions | Section 3.4 |
| Grade table and accuracy ranges | Section 3.6 |
| Test vector values, 10500 and 7333 ms pause examples | Section 3.7 |
| Catalog counts and shares (164, 2,000, 528, 27; 6.0%, 73.6%, 19.4%, 1.0%; 2,719; 79.6% of lines at 7 moves or fewer) | Sections 3.2 and 8.1 |
| 15000 ms alternative cap | Section 6.4 |
| Again chances, catalog averages 9.5% / 29.4% and 3.0% / 51.4% | Section 8.2 |
| Hard shares by Good rule | Section 8.3 |
| 2 and 4 wrong attempts for the earlier relearn prompts; four hints, end at the fifth mistake | Section 4 |
| Research figures (0.4–1.3 s, 5 s, 7 s, 1 s, factor 2.3–2.5) | Section 8.4 |
| Earlier rule 500 / 1,800 ms; baseline 220 / 300 / 380 ms, 150–500 ms | Section 7.1 |
| Earlier-rule synthetic evidence (123,891; 76,287; 61.6%, 24.3%, 9.3%, 3.3%, 1.5%, 38.4%; 0.67–0.91; grade shares; 800 / 2,100 ms; 302 ms; 6.5%) | Section 8.5 |
| New-proposal chapters: worked lines 993 and 990 (11 and 8 moves, 6 shared, 2 fresh), scenarios S1–S5, `MIN_TIMED` 3, `STUCK_ATTEMPTS` 3, 164 lines (6.0%) of 3 moves | Section 11 |

## Proposal examples

The source-authored figures in `page.tmpl` are worked design examples. P1 uses section 3.2's four line-length bands and the first distinct miss above each limit. P2 traces retries on move seven and distinct first-try misses on moves seven through nine. For nine player moves the limit is two. P3 applies section 3.5 across all four time bands: zero misses allows Easy, Good or Hard; one miss gives Good or Hard; two gives Hard; three gives Again. One and four seconds are example inputs from the existing grade vectors.

P4 uses the catalog's Alekhine Defense Four Pawns Attack, Tartakower and Ilyin-Zhenevsky variations. They share six White moves through 6...Nc6. The second line's three remaining White moves are 7.Nf3, 8.e6 and 9.c5. Its full length is nine.

R20–R23 in the [Repeating plan](https://github.com/davszi/Tempo/blob/0292752942136b511f5cd4f361c902983dade409/docs/open/learning-repeating-redesign.md) cover shared credit, unhinted retries, corrections and returning to study. W4 leaves the exact partial-line grading and stopping rules to the team. The full-line allowance, timing after a restart, early stop and voluntary Again are proposals.
