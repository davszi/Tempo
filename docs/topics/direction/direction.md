# Direction

## 1. Scope and ownership

This record holds the facts behind the [direction page](index.md): where the
project stands and which directions are open. It states each direction once,
in one place, with a link to the record that owns it. It owns no status,
choice, acceptance or decision. The owning record keeps those; when the two
disagree, the owner is right and this record is stale.

| Item | Owner |
|---|---|
| Routes to all open work | [`docs/open/OPEN.md`](../../open/OPEN.md) |
| Status, choices and evidence of each direction | The record linked in its row of section 3 |
| Implementation facts of the app | [Project context, implementation snapshot](../../PROJECT_CONTEXT.md#implementation-snapshot-and-unresolved-differences) |
| Which facts the direction page shows, their grouping and the arithmetic of section 5 | this record |

Written on 2026-11-25 from the records at `54c6d0c`. No experiment, simulator
run, app test or training was run for it. One source check was run: the
shipped weights file was compared with the experiment output (section 2).

The records give **no order of priority and no dates** for any direction.
This record and the page add none.

## 2. Where the project stands

| Part | State | Source |
|---|---|---|
| App | React app over a Python API: catalog, Learning, Repeating, repertoire, a 30-day review schedule, accounts. Hosting image not yet built on Render | [Project context, snapshot](../../PROJECT_CONTEXT.md#implementation-snapshot-and-unresolved-differences) |
| Catalog | 2,262 lines in 101 families since 2026-12-23; 1,466 are learnable lines, the rest headings (from the rebuild of 2026-12-08 until then: 1,962 lines in 72 families, 1,243 learnable; before the rebuild: 2,719 lines in 82 families, 1,889 learnable) | [Opening catalog record](../catalog-data/catalog-data.md) |
| Grading rule | Decided 2026-11-16; implemented in the app and the simulator in `52e9535`; revised on 2026-12-09 to Repeating without hints (one unaided retry per move, mistake limits 1 and 2), implemented in the app, backend and simulator the same day | [Session grading record, section 1](../session-grading/session-grading.md#1-scope-and-status) |
| Per-move recall | Decided 2026-11-16; implemented in simulator, training and evaluation, and in the app's scheduler and display since 2026-12-07 | [Move recall record, section 1](../move-recall/move-recall.md#1-scope-and-status) |
| First review on the next day | Implemented in the app on 2026-11-17 (due at 04:00 on the player's next local day); simulator and training deferred by the owner | [First review timing](../../open/first-review-timing.md) |
| Shipped weights | Since 2026-12-12 `backend/fitted_global.csv` holds the per-move refit of the 2026-12-09 experiment, attempt 1 (seed 20261111), by team agreement ([move recall record, 7.4](../move-recall/move-recall.md#74-which-weights-ship)); from `fd3fe89` to 2026-12-12 it held the per-move A1c-pass fit of seed 20261111. Since 2026-12-07 the scheduler makes each line due at a pass chance of 0.9 | [Project context, snapshot](../../PROJECT_CONTEXT.md#implementation-snapshot-and-unresolved-differences) |
| Evidence | Every fitted result is on simulated players; nothing is measured on people | [Move-recall experiment](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md), [synthetic players record, section 1](../synthetic-clients/record.md#1-scope--ownership) |

Source check, 2026-11-25: the 21 values in `backend/fitted_global.csv` equal
`parameters` in
[`results/seed-20261111/A1c-pass/fsrs6_general_parameters.json`](../../../ml/experiments/2026-11-16-move-recall/results/seed-20261111/A1c-pass/fsrs6_general_parameters.json),
whose `recall_means` is `one move` (read with the app Python; exact list
equality). The CSV itself does not record which recall it means. Source
check, 2026-12-12: the file's 21 values equal `parameters` in
[`results/refit/fsrs6_general_parameters.json`](../../../ml/experiments/2026-12-09-retrain-revised-rule/results/refit/fsrs6_general_parameters.json)
of the 2026-12-09 experiment, whose `recall_means` is also `one move`
(largest difference 0).

Where each decided item has landed (the page's first figure):

| Decided item | Simulator and training | App | Checked on people |
|---|---|---|---|
| Grading rule | Yes | Yes | No |
| Per-move recall and pass chance | Yes | Weights, scheduler and display | No |
| First review on the next day | No (deferred) | Yes | No |
| Grading time constants | Used as starting values | Used as starting values | No; not calibrated |

## 3. Directions

The page groups the directions by what blocks them. Each row links its owner.

### 3.1 Make the app match the decided model

**Per-move scheduler with the shipped weights.** The decided scheduler makes a
line due when its pass chance `p_pass(R, M)` falls to 0.9, that is at a fixed
per-move target `R*(M)` per line length; the app's displayed recall becomes
the pass chance. Invariant: per-move weights and the `R*(M)` scheduler ship
together. Since 2026-12-07 the app schedules each line at `R*(M)` with the
per-move weights it loads and shows the pass chance.
Which weights ship is a team decision; the experiment's input is "either per-move arm, not a line-level arm".
On 2026-12-11 and 12 the team agreed to load the refit of the 2026-12-09
experiment, attempt 1, loaded since 2026-12-12
([move recall record, 7.4](../move-recall/move-recall.md#74-which-weights-ship)).
Known: on simulated players per-move recall predicted the pass outcome better
than line-level recall (per-move arms closed 80–81% of the gap from the FSRS-6
defaults to a perfect predictor, line-level arms 33–34%). Not known: how the
pairing behaves on people. Settles it: the team's weights decision, taken
on 2026-12-11 and 12 for simulated evidence only; data from people would
reopen it. Owner:
[move recall record, sections 6 and 7.4](../move-recall/move-recall.md#6-implementation-targets);
[experiment Next](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md#next).
Section 5 gives the arithmetic of the current pairing.

**First-review timing in the simulator and training.** The app's first
Repeating review is due at 04:00 on the next local day and Learning sets no
memory. The simulator still grades the guided Learning session, updates
hidden memory and tests the line after the guided duration plus three
minutes. Until the simulator matches and the weights are retrained, the
trained weights assume a different first-review pattern from the app. With
the shipped weights a first review graded Again or Hard is next due after
1 day, Good after 2 days and Easy after 15 days (design arithmetic at desired
retention 0.9, weights loaded since 2026-12-12; 10 days for Easy with the
weights loaded until then). The owner deferred this work. Open questions 2 to 4 of the
owner record: whether a failed same-day practice does anything, whether
same-day practice is logged as its own event, and when the simulator and
training follow. Owner: [first review timing](../../open/first-review-timing.md#open-questions);
[synthetic players record, section 8](../synthetic-clients/record.md#8-simulator-app-and-accepted-specification);
[session grading 6.2](../session-grading/session-grading.md#62-guided-learning-sessions).

### 3.2 Decisions the owner or team has to take

**Selected-line review in Repeating.** Settled behaviour: in
Repeating the app chooses the line, with no hints and no arrows
([project context, sections 4 and 9](../../PROJECT_CONTEXT.md#9-the-earlier-prototype)).
The app lets a player start a review of a chosen line. From `42a6810` until
2026-12-09 it also showed the expected move as an arrow after each Repeating
mistake, up to four hints, and a fifth mistake ended the review as Again
(`REVIEW_HINT_LIMIT = 4`, since removed). On 2026-12-09 the owner answered
the hints: none, one unaided retry per move, and the app follows it
([session grading 4.1](../session-grading/session-grading.md#41-review-behaviour)).
Line selection stays open. The
owner record lists three options: restore the settled contract; revise the
contract to permit chosen-line reviews (its first version also allowed a hint), documenting the effect on
graded review telemetry; or keep strict planner-selected Repeating and design
a separate optional guided practice flow, deciding whether its telemetry
updates the schedule. Its recommendation: restore the settled contract unless
the owner chooses otherwise. From 2026-11-17 to 2026-11-27 a chosen-line review
of a line that had not had its first review was refused and sent to practice
without hints; since `e457481` it is allowed and graded. A chosen-line review opens an ordinary `repeating` session, so its
completion is graded and updates the schedule like a planner-chosen review
(`start_review_line` and `submit_move` in `backend/practice_controller.py`,
read on 2026-11-25). The backlog's request for direct review access is in the
same conflict. Owner: [App & Practice, unresolved Repeating behavior](../app-practice/app-practice.md#unresolved-repeating-behavior);
[product backlog 5](../../open/product-backlog.md#5-repertoire-access).

**Side labels of opening families.** A catalog design review on 2026-11-13
answered the side questions for the backend catalog, pending team
confirmation: Queen's Gambit white, Benko Gambit black, Four Knights Game
white, Accepted and Declined merged into their gambit, and `family_side`
alone. Most worth a second look: the 9 hand-labelled families, Queen's Gambit
Declined and Accepted (labelled white by the base-gambit rule although opening
books call them Black's defences) and Benko Gambit Declined. Owner:
[opening catalog questions](../catalog-data/catalog-data.md#open-questions);
[provenance open questions](../catalog-data/provenance.md#open-questions).

**Smaller choices recorded as open by their owners.**

- Grading of guided Learning sessions in the simulator: bands, a fixed grade
  or no grade ([session grading 6.2](../session-grading/session-grading.md#62-guided-learning-sessions)).
- Adding `M`, `k` and `T̄` to the session export: recommended, not decided
  ([session grading 6.3](../session-grading/session-grading.md#63-exported-inputs)).
- How human training rows keep catalog identity: a versioned schema with
  `line_id` or a separate identity map
  ([review dataset record](../review-dataset/record.md#2-review-session-dataset-schema)).
- "Days until forgetting" wording: time until scheduled review, or a
  curve-derived threshold ([product backlog 1](../../open/product-backlog.md#1-days-until-forgetting)).
- No longer open: the kit's step-back review across the three finished
  experiments ran on 2026-11-26
  ([capability map](../../CAPABILITY_MAP.md#seen-but-not-built);
  [move-recall experiment, Next](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md#next)).

### 3.3 Evidence still missing

**Calibration of the grading time constants.** The time bands are starting
values from published orders of magnitude, not calibrated on people. The
validation plan, of which only part of (1) has run, on simulated players:
(1) in simulation, check predicted against observed
pass rate for short, medium and long lines; (2) set `T_EASY_MS` above the move
floor from the fastest first-try correct moves; (3) move `T_SLOW_MS` and
`T_VERY_SLOW_MS` to where the next review's failure rate rises; (4) compare
mouse and touch players; (5) measure how often a retry is right, against the
assumed `r₂` = 0.5. The simulator cannot set the constants. Owner:
[session grading, sections 6.5 and 9](../session-grading/session-grading.md#9-validation-plan).

**Realism of the synthetic players.** The synthetic model's realism for human
players has not been validated; Stage 2 human calibration is future work.
The simulator differs from the app in first review and line sampling;
the effect on transfer has not been measured. Owner:
[synthetic players record](../synthetic-clients/record.md#8-simulator-app-and-accepted-specification);
[review dataset, Stage 2](../review-dataset/record.md#4-stage-2-human-calibration-pipeline).

**The binomial assumption on real reviews.** Once the app records `M` and `k`,
compare the observed pass rate at the due date with 0.9 by line length, and
the distribution of `k` with the binomial at the fitted `R`. If mistakes
cluster, `R*(M)` is corrected from data. Owner:
[move recall 7.3](../move-recall/move-recall.md#73-checking-the-binomial-assumption-on-real-reviews).

**Move recall against whole-line recall.** Opened on 2026-11-15 as a suspected
model and target mismatch: the simulator draws each move with one recall, so
whole-line success is a different quantity from per-move recall. The move
recall record answers the record's unresolved choice: the observation model
includes line length and per-move behaviour explicitly. The suspected-bug
record is still routed as open in `OPEN.md`; its own closure step names an
exact line-level FSRS control that has not been run. Owner:
[recall-target mismatch](../../open/recall-target-mismatch.md#investigation-and-closure);
[move recall, section 1](../move-recall/move-recall.md#1-scope-and-status).

**Practical scheduling benefit.** A better predicted probability is not a
schedule benefit. Reviews saved, Again rate and too-early or too-late reviews
per persona on matched workloads are not compared; protocol and acceptance
are to be agreed before a run. Owner:
[product backlog 3](../../open/product-backlog.md#3-practical-scheduling-benefit).

### 3.4 Proposals

**A neural network that estimates personal FSRS weights.** Proposed, not
accepted. A small network (initially one hidden layer of 32 units) reads a
player's history before a cutoff and outputs one 21-parameter FSRS-6 vector
as corrections around the global fit; FSRS still updates memory and computes
intervals. Comparison arms: current global fit, current regularized personal
fits, neural estimator; primary endpoint paired held-out log-loss; initial
cap 100 epochs; proposed expansion to five initialization seeds. No run has
started and no compute budget is agreed. Prerequisites named by the owner: an
exact line-level FSRS control; a finished optimization baseline (historical
A2 reports convergence at fit loss 0.560232 while the retained v1 weights
score 0.5532 on the same objective); and handling of sparse histories, where
`personalise` returns an empty result and the trainer then fails. Decisions
still needed: personal or global vectors, the outcome model, and the budget
and success bars. Owner:
[neural FSRS weights proposal](../../open/neural-fsrs-weights.md#decisions-still-needed).

**Weight-space programming** is a separate concept: directly reading and
writing a network's weights. It is not the learned estimation above. Owner:
[weight-space programming](../weight-space-programming/weight-space-programming.md).

### 3.5 Open routes the page does not treat

Routed in `OPEN.md` but documentation or operations housekeeping rather than
product or model direction: the formula-check policy, interrupted lesson
acceptance and the architecture drawing source. The
page links `OPEN.md` for them. The kit 5.5.1 choices are no longer routed
there: they were adopted on 2026-11-26, and the
[project context](../../PROJECT_CONTEXT.md#kit-551-optional-choices) owns them.

## 4. What blocks each direction

| Direction | Waits on |
|---|---|
| Per-move scheduler with the shipped weights | Evidence from people (the scheduler and the displayed pass chance landed on 2026-12-07; the team chose the weights on 2026-12-11 and 12) |
| First-review timing in the simulator | The owner's go-ahead (deferred), then regeneration and retraining |
| Selected-line review | The owner's decision between three options (hints answered on 2026-12-09) |
| Side labels | Team confirmation |
| Time constants, binomial check, synthetic realism | Review data from people, with `M`, `k` and times exported |
| Move against whole-line recall | A control experiment and a recorded closure |
| Scheduling benefit | An agreed protocol, then a run |
| Neural personal weights | Acceptance of the direction, its prerequisites and a budget |

## 5. Pass chance when today's scheduler makes a line due

Historical: this section describes the scheduler before 2026-12-07, with the
mistake limits of 2026-11-16 and the catalog before its rebuild on
2026-12-08. It is not recomputed; under the rule of 2026-12-09 every length
would be due at a pass chance below 0.9
([move recall record, section 3.3](../move-recall/move-recall.md#33-the-scheduler-targets-a-09-pass-chance)).
The page reads the table below; `build_page.py` no longer reruns the script.

Design arithmetic, not a measurement. Until 2026-12-07 the scheduler made a
line due when FSRS recall fell to 0.9 (it now uses `R*(M)`,
[move recall record, section 6.1](../move-recall/move-recall.md#61-per-line-scheduling-in-the-app-2026-12-07)). With per-move weights that recall means one move,
so under the decided model the pass chance at that moment is `p_pass(0.9, M)`.
The decided scheduler makes every length due at a pass chance of 0.9. The
arithmetic assumes independent moves (the decided binomial model) and ignores
the scheduler's rounding to whole days.

Line counts come from a read-only query of `backend/tempo_demo.sqlite`
(SHA-256 `5eb848f110d5f3634344b854038a4482a16c7d2ecc7da782b01c2b326188eaa0`,
the catalog seed of the [opening catalog record](../catalog-data/catalog-data.md)).
Player moves count White's odd plies or Black's even plies; the count of all
lines equals the table of
[session grading 8.1](../session-grading/session-grading.md#81-catalog-line-lengths-measured),
which the script asserts. Only learnable leaves, the lines no other catalog
line extends, can be learned and scheduled, so the claim counts them; all
lines, headings included, stand beside them.

Produced by
[`evidence/pass_chance_at_due.py`](evidence/pass_chance_at_due.py) with
`ml/tempo_ml/pass_chance.py` at `54c6d0c`, Python 3.12.3, run on 2026-11-26 as
`python -I docs/topics/direction/evidence/pass_chance_at_due.py` from the
repository root. It asserts the two values of the
[move recall invariant](../move-recall/move-recall.md#33-the-scheduler-targets-a-09-pass-chance)
(0.729 at 3 moves, 0.956 at 14 moves) and the totals 2,719 and 1,889.

| Moves M | Mistake limit L(M) | Pass chance when due before 2026-12-07 | Learnable leaves | All lines |
|---|---|---|---|---|
| 3 | 0 | 0.729 | 110 | 164 |
| 4 | 1 | 0.948 | 368 | 601 |
| 5 | 1 | 0.919 | 380 | 574 |
| 6 | 1 | 0.886 | 337 | 481 |
| 7 | 1 | 0.850 | 257 | 344 |
| 8 | 2 | 0.962 | 154 | 218 |
| 9 | 2 | 0.947 | 120 | 146 |
| 10 | 2 | 0.930 | 81 | 98 |
| 11 | 2 | 0.910 | 39 | 45 |
| 12 | 2 | 0.889 | 18 | 21 |
| 13 | 3 | 0.966 | 18 | 19 |
| 14 | 3 | 0.956 | 6 | 7 |
| 18 | 3 | 0.902 | 1 | 1 |

Lengths due below 0.9: 3, 6, 7 and 12. They hold 722 of the 1,889 learnable
lines (38.2%); counting the 830 headings too, 1,010 of the 2,719 lines
(37.1%). Lowest 0.729 at 3 moves, highest 0.966 at 13 moves.
Lines are reviewed later than the decided target at those lengths and earlier
at the others.

## 6. Conflicts between records found while writing

Found on 2026-11-25 at `54c6d0c` and rechecked on 2026-11-26 after the
site refactor merged every page (`8000715`):

- Fixed in their owning records: the FSRS training record and session
  grading section 1 now say that `backend/fitted_global.csv` holds the
  per-move A1c-pass fit since `fd3fe89`; App & Practice and
  [session grading 4.1](../session-grading/session-grading.md#7101-hints-after-mistakes)
  now describe up to four hints and an end at the fifth mistake.
- Still open: [recall-target mismatch](../../open/recall-target-mismatch.md)
  is routed as open while the move recall record says the per-move decision
  answers its unresolved choice. Closing it is the owner's decision.

## 7. Page presentation and numeric sources

| Number on the page | Source |
|---|---|
| 0.9 target; `R*(M)`; 0.729 and 0.956 | [Move recall 3.3](../move-recall/move-recall.md#33-the-scheduler-targets-a-09-pass-chance) |
| Pass chance by length, 0.966; learnable lines by length; 722 of 1,889 (38.2%); 1,010 of 2,719 (37.1%) | Section 5 of this record |
| 2,719 lines, 82 families, 1,889 learnable leaves (before 2026-12-08) | Section 5 of this record |
| 80–81% and 33–34% of the gap | [Move recall 8](../move-recall/move-recall.md#8-results-2026-11-16) |
| 04:00; 1, 2 and 15 days; three minutes | [First review timing](../../open/first-review-timing.md); [synthetic players 8](../synthetic-clients/record.md#8-simulator-app-and-accepted-specification) |
| Four hints, fifth mistake (until 2026-12-09); one retry | [App & Practice](../app-practice/app-practice.md#unresolved-repeating-behavior); [session grading 4.1](../session-grading/session-grading.md#41-review-behaviour) |
| 1,962 lines, 72 families, 1,243 learnable lines (until 2026-12-23) | [Opening catalog record](../catalog-data/catalog-data.md) |
| 9 hand-labelled families | [Provenance open questions](../catalog-data/provenance.md#open-questions) |
| 21 parameters, 32 units, 100 epochs, five seeds, 0.560232, 0.5532 | [Neural FSRS weights](../../open/neural-fsrs-weights.md) |
| Three options for Repeating | [App & Practice](../app-practice/app-practice.md#unresolved-repeating-behavior) |
| Four validation steps | [Session grading 9](../session-grading/session-grading.md#9-validation-plan) |

### Regenerating the page

The page `index.md` is generated; edit its template and generator, not the
page. [`index.md.tmpl`](index.md.tmpl) holds the text and HTML figures, with
`{{name}}` placeholders. [`build_page.py`](build_page.py) fills them with the
inline SVG drawings and the links to the open-work records, and writes
`index.md`. The pass-chance plot takes its numbers from
[`evidence/pass_chance_at_due.py`](evidence/pass_chance_at_due.py) (section 5)
and asserts the lowest (0.729 at 3 moves) and highest (0.966 at 13 moves)
values; the other drawings hold text from the records in the table above.
Page styles are in [`direction.css`](direction.css). From the repository root,
with the app Python (it needs numpy):

```text
python -I docs/topics/direction/build_page.py          # write index.md
python -I docs/topics/direction/build_page.py --check  # fail if index.md differs
```

The HTML figures (the status matrix, the map of blockers, the options grid and
the first-review timeline) are written in the template, which is their source.
The history strip, network and forgetting curve in the proposal drawing are
schematic, not data.
