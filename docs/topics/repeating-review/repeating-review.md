# Repeating: one review

This record specifies how one learned line is reviewed in Repeating: what
the screen shows, what happens at a wrong move, how a review fails, how it is
graded, and what the player sees after it. R21, R22 and R28 of the
[redesign plan](../../open/learning-repeating-redesign.md#23-repeating). The
page [What happens in one review?](index.md) explains it for people. Terms,
status and the shared worked example are in the
[Repeating overview](../repeating-redesign/repeating-redesign.md). The review
behaviour and the grade are decided and specified in
[Session Grading, sections 3 and 4](../session-grading/session-grading.md#41-review-behaviour);
this record follows them and does not replace them.

## 1. Status

- **Built** (`6dd53f8`; Session Grading, section 4.1): no hints, one more
  try per move, the three ways to fail, the grade, the corrections after the
  review, "Play it again as practice".
- **Built since 2026-12-15** (`9fae912`): the hidden line name (section 2,
  R28). The backend sends the name only when the review has ended (`_view` in
  `backend/practice_controller.py`).

## 2. During the review

- The player plays their own moves; the app plays the opponent's. No arrow,
  no hint and no expected move (R21; Session Grading, section 4.1, item 1).
- **The line's name is hidden** (R28; asked by Bogdan, owner, on 2026-12-10;
  accepted 2026-12-14, "Yes, accepted"). The screen shows the opening's name
  only, for example "Ruy Lopez", never the line's name, such as "Closed,
  Chigorin, Yugoslav System": the name would tell the player which branch
  comes next. The line's name appears on the result card after the review.
  When the next line of a review session starts, no name says which line it
  is ([Reviewing an opening, section 4](../repeating-session/repeating-session.md#4-where-the-next-line-starts)).
- Each move is timed in the browser, from when the position is shown with
  the player to move until the move is made (Session Grading, section 3.3).

## 3. A wrong move

- A wrong move is taken back and the player tries the same move again,
  unaided. The screen says only that the move was wrong ("Not this move. One
  more try."). Illegal moves are ignored and are not attempts (Session
  Grading, section 4.1, item 2).
- A wrong move followed by a right retry is one **mistake**. The number of
  mistakes in a review is `k`.

## 4. How a review fails

A review ends at once as Again in three ways (Session Grading, section 4.1,
items 3 to 5):

- **A second wrong try** at the same move.
- **"I don't remember"**, offered at each of the player's moves.
- **More mistakes than the limit** `L(M)`: 1 for lines of 8 player moves or
  fewer, 2 for lines of 9 or more (Session Grading, section 3.2). Of the
  1,243 learnable lines of the catalog of 2026-12-08, 980 (78.8%) have limit 1 and 263
  (21.2%) limit 2; the figure script counts them again from
  `backend/catalog_data/catalog_2026-12-08.sqlite` and asserts these numbers. In the
  catalog the app reads since 2026-12-23 it is 1,176 (80.2%) and 290 (19.8%) of 1,466.

A review the player leaves while a wrong move waits for its retry is Again; a
review left with no such pending miss is discarded and not graded (Session
Grading, section 4.2). The backend decides all of this and tells the browser
why the review ended: `double_miss`, `over_limit`, `gave_up` or `finished`.

## 5. The grade

From the mistakes `k` and the speed (Session Grading, sections 3.3 to 3.6):

- **Speed** is the mean time `T̄` of the timed moves: every move without a
  mistake except the line's first, each capped at 20 seconds. If no move is
  timed, the speed is Normal. Times are taken in the browser, so network
  time does not count; the first move is left out because it includes
  orienting to the board; the cap stops one interruption from deciding the
  band (Session Grading, sections 3.3 and 3.4).

| Band | Mean time a move |
|---|---|
| Fast | under 1.5 s |
| Normal | 1.5 to 3.5 s |
| Slow | over 3.5 s, up to 8 s |
| Very slow | over 8 s |

- **Grade**, for a review that was not ended early:

| Mistakes | Fast | Normal | Slow | Very slow |
|---|---|---|---|---|
| None | Easy | Good | Good | Hard |
| 1, on a line of 9 moves or more | Good | Good | Hard | Hard |
| At the line's limit (1 on a line of 8 or fewer; 2 on 9 or more) | Hard | Hard | Hard | Hard |
| Over the limit, a second wrong try, "I don't remember" | Again | Again | Again | Again |

The figure script checks every cell of the first three rows against the app's
grading function `MLEngine.grade_details`. Very slow play is the only speed
that lowers a review without mistakes: above 8 s a move the player worked the
line out rather than remembered it (Session Grading, section 3.4).

- Easy, Good and Hard are passes and Again is a fail; the grade sets the
  line's next due date through FSRS
  ([overview, section 4](../repeating-redesign/repeating-redesign.md#4-when-a-line-is-due)).

## 6. After the review

- **Corrections** (R22; Session Grading, section 4.1, item 6): only after the
  review does the player see each mistake with the right move. After a review
  that ended early, they also see the untested rest of the line.
- The result card names the line (R28) and gives the grade with the number
  of mistakes, the limit and the speed. In a review session the player goes on
  from it to the next due line of the opening.
- **"Play it again as practice"** replays the line at once. It is saved as
  practice and never graded, because the player has just seen the answer
  (Session Grading, section 4.2).

## 7. Decisions and open items

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-12-09 | Bogdan (owner) | (Session Grading, section 7.11) | Reviews without hints: one retry, Again on a second miss, on "I don't remember" or over the limit; corrections after the review | `RETRY_CHANCE` (0.5) in the pass chance is assumed |
| 2026-12-14 | the project member (Git author Priyaaaanshu) | "Yes, accepted" | The line's name is hidden during a review (R28) | Only Bogdan's request; not tried with players |

Open: whether a hidden name makes reviews of lines with similar names harder
than intended is not measured.

## 8. Worked example

From the shared example
([overview, section 10](../repeating-redesign/repeating-redesign.md#10-worked-example));
times are the example's own inputs, grades come from `MLEngine.grade_details`.

| Day | Line | Own moves | Limit | Moves played | Mistakes | Timed moves | Mean time | Band | Grade |
|---|---|---|---|---|---|---|---|---|---|
| 19 | 1005 Modern, Flohr | 5 | 1 | 1 to 5 | 0 | 4 | 2,300 ms | Normal | Good |
| 19 | 1008 Modern, Vitolins Attack | 5 | 1 | 5 | 0 | 0 | none | Normal | Good |
| 21 | 2851 Closed, Chigorin, Yugoslav System | 14 | 2 | 1 to 14 | 1 | 12 | 2,417 ms | Normal | Good |
| 21 | 2854 Closed, Chigorin Defense, Panov System | 13 | 2 | 9 to 13 | 0 | 4 | 2,050 ms | Normal | Good |

- **1005**: move times 4,000, 2,200, 2,600, 2,400 and 2,000 ms; the first is
  not timed, the mean of the other four is 2,300 ms.
- **1008** starts part-way, at its move 5, and plays one move, which as the
  first newly played move is not timed; with no timed move the band is Normal
  ([Reviewing an opening, section 4](../repeating-session/repeating-session.md#4-where-the-next-line-starts)).
- **2851**: at move 9 the player plays `9.d4`, a legal but wrong move; it is
  taken back and the retry `9.h3` is right. One mistake on a 14-move line,
  under its limit of 2, at normal pace: Good. Move 1 took 5,000 ms and is
  not timed, nor is move 9; the other 12 moves took 2,100 to 2,700 ms, a mean
  of 2,417 ms.
- **2854** plays moves 9 to 13; times 3,000, 2,000, 2,200, 1,900 and 2,100 ms;
  the first newly played move is not timed, the mean of the other four is
  2,050 ms.

The result card of 2851 (page, Figure 1) names the line, gives "Good", "1
mistake (limit 2) · normal speed" and the correction `9.d4` → `9.h3`.
