# Repeating: a line you keep forgetting

This record specifies what happens to a line the player keeps failing: the
list "To relearn", the relearn session it gets, and the relearn the player
can start on any line. R23 and R27 of the
[redesign plan](../../open/learning-repeating-redesign.md#23-repeating). The
page [What happens to a line you keep forgetting?](index.md) explains it for
people. The rules are decided in
[Repertoire, section 7](../learning-repertoire/learning-repertoire.md#7-relearn-and-to-relearn);
this record gathers them for Repeating and does not replace them. Terms,
status and the shared worked example are in the
[Repeating overview](../repeating-redesign/repeating-redesign.md).

## 1. Status

**Accepted, implemented since 2026-12-15** (`9fae912`): "To relearn", the
pause of its reviews, the forced relearn and the relearn a player chooses
(`complete_review` in `backend/ml_controller.py`; `relearn_attempt` and
`complete_relearn` in `backend/learning.py`). For the open point on memory
state (section 6) the app keeps the line's FSRS state after a forced relearn;
that is what the code does, not a decision.

## 2. One failed review

One failed review (Again) is normal. FSRS lowers the line's stability and
the scheduler brings it back soon; nothing else changes. In section 7 the
Exchange, Karpov fails on day 12 and is due again on day 13.

## 3. Two failed reviews in a row: To relearn

R23.

- After `FAILS_TO_RESTUDY` failed reviews in a row, starting value 2, the
  line is listed under **To relearn** on the Repertoire screen.
- **Reviews pause** while it is listed: it is not due and is not offered for
  review (2026-12-09, "Pause reviews"). The Repertoire screen keeps it
  visible under "To relearn" as the reminder, since a line never relearned is
  never reviewed again.
- An opening with a line to relearn has its card first on the Repertoire
  screen (2026-12-10, "Relearn, reviews, study";
  [Reviewing an opening, section 2](../repeating-session/repeating-session.md#2-which-opening-comes-first)).
- A pass between two failed reviews resets the count: only failures in a row
  count.

## 4. The relearn session

- One short session like study session 1 of Learning
  ([Studying, section 4](../learning-study/learning-study.md#4-study-session-1)):
  1. **Show**: arrows show the moves; the player may step back and forward
     to look again.
  2. **Fading help**: no arrow; it appears after a wrong move or on request.
  3. **Recall without help**: the player plays the line alone; after a wrong
     move the right move is shown and the line goes on, and the line comes
     back until it is played right once.
- The session itself is not graded.
- **After a forced relearn** (2026-12-09, "Recorded, count reset"; "Pause
  reviews"; "Like a newly studied line"): the relearn is recorded; it takes
  the line off "To relearn" and resets its count of failed reviews in a row
  to 0. It plans the line's next review like that of a line whose batch has
  just finished studying, and Repeating resumes from there. When that first
  review comes is open
  ([first-review timing](../../open/first-review-timing.md)): one rule for
  both cases.
- The teammate's description lists the forced relearn's effect as still to
  decide; it was decided on 2026-12-09 as above.

## 5. Relearning a line yourself

R27. Every learned line has "Relearn" in its menu. It runs the same short
session. Nothing is recorded: it is not a review, does not feed FSRS and
does not change the line's due date or memory (Bogdan, 2026-12-07:
"telemetry won't be used").

| | Forced relearn | Relearn you choose |
|---|---|---|
| When | after 2 failed reviews in a row | any time, any learned line |
| Reviews before it | paused | go on as before |
| Session | study session 1 | study session 1 |
| Recorded | yes; count of failed reviews back to 0 | no |
| Next review | planned like a newly studied line | unchanged |

## 6. Decisions and open items

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-12-07 | Bogdan (owner) | "telemetry won't be used" | A relearn the player starts is not recorded | Nothing is learned about how often players relearn |
| 2026-12-09 | the project member (Git author Priyaaaanshu) | "Pause reviews" | While a line is under "To relearn" its reviews pause; the recorded relearn plans its next review and reviews resume from there | A line never relearned stops being reviewed, so the app must keep it visible as a reminder |
| 2026-12-09 | the project member (Git author Priyaaaanshu) | "Recorded, count reset" | A forced relearn is recorded, resets the fail count, and takes the line off "To relearn" | Not graded, so FSRS gets no grade from it |
| 2026-12-09 | the project member (Git author Priyaaaanshu) | "Like a newly studied line" | After a forced relearn the next review follows the first-review rule of a newly studied line (R17): one rule instead of two | It inherits the open first-review timing |

Open:

- **Memory state after a forced relearn**: whether the line keeps its
  stability and difficulty or starts fresh, as a newly studied line does, is
  not decided. The worked example leaves the relearn out.
- **"Learn this line again" after a failed review**: whether the button
  stays is still to decide with Bogdan (teammate's description, section 5).
- **`FAILS_TO_RESTUDY`** 2 is a starting value
  ([Starting more, section 7](../learning-more/learning-more.md#7-starting-values)).
- **A line under "To relearn" on the calendar**: what the calendar shows for
  it is not decided
  ([The calendar, section 6](../repeating-calendar/repeating-calendar.md#6-open-items)).

## 7. Worked example

The Exchange, Karpov (985) of the Alekhine Defense, 10 own moves, from the
[Repertoire record's example](../learning-repertoire/learning-repertoire.md#10-worked-example);
grades and stabilities come from the Repertoire script's run of the app's
scheduler with the shipped weights.

| Day | Grade | Stability after | Next due |
|---|---|---|---|
| 0 | Good | 2.2 days | day 1 |
| 1 | Good | 7.2 days | day 2 |
| 2 | Good | 12.4 days | day 4 |
| 4 | Good | 22.1 days | day 7 |
| 7 | Good | 36.2 days | day 12 |
| 12 | Again | 2.2 days | day 13 |
| 13 | Again | 0.7 days | day 14, paused: to relearn |

- Five passes raise the stability to 36.2 days. The failed review on day 12
  drops it to 2.2 days and brings the line back the next day; the second
  failure, on day 13, drops it to 0.7 days and makes two in a row.
- From day 13 the line is under "To relearn" and is not reviewed. On day 19
  its pass chance is 20.3%; it stays off the day-19 and day-21 reviews
  ([Reviewing an opening, section 8](../repeating-session/repeating-session.md#8-worked-example)).
- In this example the player does not relearn it. If they did, the relearn
  would be recorded, the count would go back to 0 and the next review would be
  planned like a newly studied line's; that first-review rule is open, so the
  example stops here.
