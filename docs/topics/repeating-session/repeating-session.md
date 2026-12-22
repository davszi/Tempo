# Repeating: reviewing an opening

This record specifies how the due lines of one opening are reviewed in a row:
which opening the app suggests, in which order its lines come, where each
next line starts, and what stopping, switching and reviewing early or on the
same day do. R19 and R20 of the
[redesign plan](../../open/learning-repeating-redesign.md#23-repeating). The
page [How is an opening reviewed?](index.md) explains it for people. Terms,
status and the shared worked example are in the
[Repeating overview](../repeating-redesign/repeating-redesign.md); one review
and its grade are in [One review](../repeating-review/repeating-review.md).

## 1. Status

**Accepted, implemented since 2026-12-15** (`9fae912`, `77bf766`): the
suggested opening, the review session and part-way lines
(`_suggested_opening`, `start_review_opening` and `next_in_opening` in
`backend/practice_controller.py`). Early and same-day reviews (section 5)
follow the app's scheduler.

One difference, read in the source at `7808557` on 2026-12-22: the Repertoire
screen orders cards with as many due lines by their next review date, not by
the lowest pass chance of section 2 (`RepertoirePage.tsx`).

## 2. Which opening comes first

R19.

- The app groups the due lines by opening and suggests the opening with the
  most due lines.
- When two openings have as many due lines, the one whose lowest pass chance
  among its due lines is lower comes first (2026-12-14, "Lowest pass chance
  among its due lines").
- **On the Repertoire screen**, among cards that need the player on the same
  day, those with lines to relearn come first, then those with reviews due,
  then those with a study session due (2026-12-10, "Relearn, reviews, study";
  [Repertoire, section 2](../learning-repertoire/learning-repertoire.md#2-the-repertoire-screen)).
  The rule above orders the cards with reviews due among themselves. An
  opening that has a line to relearn but no line due therefore keeps its card
  first while another opening is the one suggested for review (section 8,
  day 21).
- **"Review opening"** plays the opening's due lines one after another, a
  review session.

## 3. The order of lines

R20, as changed on 2026-12-14.

- Inside the opening, the due line with the lowest pass chance comes first
  (2026-12-14, "Lowest pass chance first"). It is the line most at risk, so it
  is reviewed while the player is fresh and before they might stop.
- When two due lines have the same pass chance, the one first in the batch's
  walk order
  ([Batching, section 6](../learning-redesign/learning-redesign.md#6-batch-order-default-depth-first))
  comes first (2026-12-14, "Batch's walk order").
- This replaces the plan's earlier R20 wording "As R15", which ordered a
  review session by walk order. Its known cost: neighbouring lines in the
  session may share fewer moves, so a session replays a few more moves.

## 4. Where the next line starts

R20 and R28; graded as accepted on 2026-12-09
([Session Grading, section 4.3](../session-grading/session-grading.md#43-part-way-lines-in-a-review-session)).

- The first line of a session starts from move 1.
- Each next line starts from the last position it shares with the line just
  played. The shared moves the player played cleanly there are not replayed
  and count as recalled.
- If the line before had a mistake on a shared move, the next line starts at
  that move, so it is tested again. In general it starts at the first shared
  move that the line before did not play cleanly or did not reach.
- **No name** at the start of the next line: the board goes on from the
  shared position (R28).
- **Grading a part-way line**: the mistake limit from the whole line's
  length; a fresh mistake count on the newly played moves; the time from the
  newly played moves, the first of them not timed.

## 5. Stopping, switching, early and same-day reviews

- **Stop or switch.** The player may stop after any line, or switch to
  another opening, at any time. Lines not reviewed stay due.
- **Early review.** The player may review an opening with nothing due; its
  lines are then reviewed early, under the usual FSRS rules: the grade and
  the time since the last review set the next due date. An early pass raises
  the stability less than a pass on the due day, so the next due date comes
  sooner (section 8, the three alternatives).
- **Same-day review.** A review on the same day as the line's last review is
  the exception: with the shipped weights (`w17` = 0) a pass leaves the
  line's stability, and so its due date, as they were, give or take fuzz,
  and an Again lowers its stability
  ([Move recall, section 7.5](../move-recall/move-recall.md#75-same-day-reviews-and-w17--0)).
  Reviewing any opening at any time makes such reviews possible.

## 6. Decisions

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-12-09 | Bogdan (owner) | (Session Grading, section 4.3) | Part-way lines: limit from the whole line, fresh count, time from new moves | — |
| 2026-12-10 | the project member (Git author Priyaaaanshu) | "Relearn, reviews, study" | Order of Repertoire cards that need the player the same day | — |
| 2026-12-14 | the project member (Git author Priyaaaanshu) | "Lowest pass chance first" | Inside an opening the lowest pass chance comes first; replaces R20's "As R15" (walk order) | Neighbouring lines may share fewer moves, so a session replays a few more |
| 2026-12-14 | the project member (Git author Priyaaaanshu) | "Batch's walk order" | Due lines with the same pass chance go in the batch's walk order | A second ordering rule to explain |
| 2026-12-14 | the project member (Git author Priyaaaanshu) | "Lowest pass chance among its due lines" | Openings with as many due lines: the one with the lowest pass chance among them first | Can put a long, slightly weaker line ahead of an opening played more |

## 7. Open items

- **Same-day reviews**: with the shipped weights they move no due date
  forward (section 5). Whether the next refit changes this is open
  ([Move recall, section 7.5](../move-recall/move-recall.md#75-same-day-reviews-and-w17--0)).
- **Reviewing one line chosen by the player** ("Review" in a line's menu,
  [Repertoire, section 9](../learning-repertoire/learning-repertoire.md#9-open-items)):
  this design lets the player choose any opening at any time; whether a
  single line may be chosen stays with the owner in the
  [App & Practice record](../app-practice/app-practice.md#unresolved-repeating-behavior).

## 8. Worked example

From the shared example
([overview, section 10](../repeating-redesign/repeating-redesign.md#10-worked-example));
the grades of these reviews are explained in
[One review, section 8](../repeating-review/repeating-review.md#8-worked-example).

**Day 19.** Due: Alekhine 1005 and 1008. Not due: 986 (96.3%, due day 27),
Ruy Lopez 2851 (91.2%) and 2854 (91.8%). 985 is under "To relearn" (20.3%).
The Alekhine Defense is the only opening with due lines, so it is suggested.

| Order | Line | Own moves | Pass chance | Starts at | Grade | Next due |
|---|---|---|---|---|---|---|
| 1 | 1005 Modern, Flohr | 5 | 90.2% | move 1 | Good | day 44 |
| 2 | 1008 Modern, Vitolins Attack | 5 | 90.2% | move 5 | Good | day 44 |

- Both lines are at 90.2%, a tie, so the walk order (1005, 1008, 986, 985)
  puts 1005 first.
- 1008 shares its first 4 own moves (to `4...Bg4`) with 1005, played cleanly
  there, so it starts at its own move 5 (`5...Nb6` after `5.c4`): one newly
  played move.

**Day 20.** The player does not open the app; 2851 became due.

**Day 21.** Due: Ruy Lopez 2851 (89.0%) and 2854 (89.8%). Not due: Alekhine
1005 and 1008 (99.0%, reviewed two days before) and 986 (94.6%). The Alekhine
Defense has no due line; its card still comes first on the Repertoire screen
because of the line to relearn, and the Ruy Lopez is the opening suggested
for review.

| Order | Line | Own moves | Pass chance | Starts at | Grade | Next due |
|---|---|---|---|---|---|---|
| 1 | 2851 Closed, Chigorin, Yugoslav System | 14 | 89.0% | move 1 | Good, 1 mistake | day 33 |
| 2 | 2854 Closed, Chigorin Defense, Panov System | 13 | 89.8% | move 9 | Good | day 34 |

- The lowest pass chance goes first: 2851 before 2854, the reverse of the
  walk order (2854, 2851).
- The two lines share their first 12 own moves (to `12.Nbd2`). 2851 had its
  mistake at move 9, a shared move, so 2854 starts at move 9 and plays moves
  9 to 13 instead of only move 13.

**Three alternatives for 2851.** Not part of the example's path: the script
copies 2851's state after day 21 and plays one more review graded Good at
three times, with `MLEngine.schedule_review`.

| Next review of 2851 | Pass chance then | Stability before | Stability after | Next due |
|---|---|---|---|---|
| Same day, 8 hours later | 99.7% | 123.9 days | 123.9 days | day 33 |
| Early, on day 27 | 94.6% | 123.9 days | 149.4 days | day 41 |
| On its due day, 33 | 89.8% | 123.9 days | 173.7 days | day 49 |

The same-day pass changes nothing; the early pass moves the next due day
from 33 to 41; waiting until the due day moves it to 49.
