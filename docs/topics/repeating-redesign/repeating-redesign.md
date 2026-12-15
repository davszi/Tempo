# Repeating mode: overview

This record holds the status, the terms, the loop and the scheduling rule of
TEMPO's Repeating design, and routes to the four records that specify its
parts. The page [How does Repeating mode work?](index.md) explains it for
people. Requirement numbers R18 to R23 are those of the
[redesign plan](../../open/learning-repeating-redesign.md); R28 and R29 were
added on 2026-12-14. Learning's terms (opening, line, batch, walk order) are
in the [Learning overview, section 2](../learning-why/learning-why.md#2-terms).

| Record | Holds |
|---|---|
| this record | status, terms, the loop, when a line is due (R18), what is built, starting values, the shared worked example |
| [One review](../repeating-review/repeating-review.md) | how one line is reviewed and graded (R21, R22, R28) |
| [Reviewing an opening](../repeating-session/repeating-session.md) | which opening and line come next, where the next line starts, early and same-day reviews (R19, R20) |
| [A line you keep forgetting](../repeating-relearn/repeating-relearn.md) | "To relearn" and both relearns (R23, R27) |
| [The calendar](../repeating-calendar/repeating-calendar.md) | review dates and forgetting dates (R29) |
| [Session Grading](../session-grading/session-grading.md) | the grading rule and review behaviour, decided and implemented |

## 1. Status

**Accepted future specification, partly implemented (2026-12-14).**

- Accepted on 2026-12-14 by the project member (Git author Priyaaaanshu),
  asked whether the team had accepted Repeating or whether it was still a
  proposal: "Accepted, like Learning". It follows the documentation kit's
  rule: an accepted future specification, labelled separately from
  implemented behaviour
  ([From open work to subject knowledge](../../../.docs-kit/rules/documentation.md#from-open-work-to-subject-knowledge)).
- Source: a teammate's plain-language description of 2026-12-10,
  [`evidence/repeating-mode-explained.txt`](evidence/repeating-mode-explained.txt)
  (copied unchanged). It names a `repeating-mode-spec.md` as the exact
  requirements; that file was not available, so the project member chose
  ("Use the .txt and the repo") this description, the plan's R18 to R23, the
  [Session Grading record](../session-grading/session-grading.md) and the
  decisions already recorded. Where they disagreed, the part's record gives
  the choice made.
- What runs in the app today and what does not: section 5. Until the rest
  lands, the review flow in the
  [App & Practice record](../app-practice/app-practice.md#current-learning-and-review-flow)
  describes the app. The plan's workstreams W2 and W3 own the work
  ([plan, section 3](../../open/learning-repeating-redesign.md#3-workstreams)).
- On 2026-12-14 the project member chose ("5 topics") to specify Repeating in
  five records, each with its own page.

## 2. Terms

- **Review**: one test of one learned line, played from memory without help.
  It ends with a grade: Again, Hard, Good or Easy.
- **Passed, failed**: a review is failed when its grade is Again, passed
  otherwise.
- **Pass chance**: the app's predicted chance that the player passes a review
  of the line now
  ([Session Grading, section 3.8](../session-grading/session-grading.md#38-pass-chance-and-scheduling)).
- **Stability**: FSRS's measure of how firmly a line is held, in days: the
  time until the per-move recall falls to 0.9.
- **Due**: a line is due when its pass chance has fallen to `TARGET_PASS`
  (0.9), on the day the scheduler sets. **Review date**: that day.
- **Forgetting date**: the first day on which the line's pass chance, if it
  is never reviewed again, is below `FORGET_PASS` (0.6)
  ([The calendar, section 2](../repeating-calendar/repeating-calendar.md#2-two-dates)).
- **Review session**: the due lines of one opening reviewed one after another
  after "Review opening".
- **Early review**: a review of a line that is not due yet.
- **To relearn**: the list, on the Repertoire screen, of lines that failed
  `FAILS_TO_RESTUDY` reviews in a row.

## 3. The loop

1. A line arrives in Repeating when its batch has finished its study sessions
   in Learning; when its first review comes is open
   ([first-review timing](../../open/first-review-timing.md)).
2. It is due when its pass chance falls to 90% (section 4).
3. It is reviewed without help
   ([One review](../repeating-review/repeating-review.md)), usually with the
   other due lines of its opening
   ([Reviewing an opening](../repeating-session/repeating-session.md)).
4. Passed (Hard, Good or Easy), it comes back later. Failed once (Again), it
   comes back soon, as the scheduler sets after Again.
5. Failed twice in a row, it goes on "To relearn", its reviews pause, it gets
   one study session and then returns to step 2
   ([A line you keep forgetting](../repeating-relearn/repeating-relearn.md)).

Repeating never teaches: help belongs to Learning's study sessions.

## 4. When a line is due

R18.

- Each learned line has its own memory state (FSRS stability and difficulty)
  and its own due date, also when lines were learned together. A learned
  joining branch is reviewed as its own short line, the moves up to the join
  (2026-12-10, "Own line";
  [Batching, section 3](../learning-redesign/learning-redesign.md#3-rules-every-batch-follows)).
- The memory model is the decided
  [per-move recall model](../move-recall/move-recall.md) with the weights the
  app ships (`backend/fitted_global.csv`, the refit of 2026-12-12, `d64931c`).
  The pass chance of a line of `M` player moves is `p_pass(R, M)`
  (`backend/ml_engine.py`): the chance that at most `L(M)` moves are missed,
  each followed by a right retry, from the per-move recall `R` and the retry
  chance `RETRY_CHANCE` (0.5, a starting value, not a measurement).
- The line is due when `p_pass` falls to `TARGET_PASS` = 0.9. The scheduler
  counts whole days, at least one, so the pass chance on the review date is
  close to 0.9, not exactly 0.9 (section 10). The app also shifts each interval
  of 3 days or more a little at random (fuzz).
- After a passed review done on its due day, the next one comes later than
  the one before. A review done early or on the same day behaves differently
  ([Reviewing an opening, section 5](../repeating-session/repeating-session.md#5-stopping-switching-early-and-same-day-reviews)).
- **Longer lines come back sooner.** A line of more moves needs a higher
  per-move recall for the same pass chance (`R*(M)` from 0.8 for 1 move to
  0.9883 for 18 moves; Session Grading, section 3.8), so its interval is a
  smaller share of its stability. In section 10, after a review graded Good,
  a 5-move line with stability 85.7 days comes back after 25 days, a 14-move
  line with stability 123.9 days after 12.
- A line under "To relearn" is never due.

## 5. What is built

In the app (Session Grading record, sections 1 and 4): the pass chance of each
line and its due date at 90%; the review without hints; the grade and the
corrections after the review; "Play it again as practice".

Accepted, not built: the suggested opening and the review session
([Reviewing an opening](../repeating-session/repeating-session.md)); the
hidden line name (R28, [One review](../repeating-review/repeating-review.md));
the next line starting from shared moves (R20); "To relearn" and both
relearns ([A line you keep forgetting](../repeating-relearn/repeating-relearn.md));
the calendar ([The calendar](../repeating-calendar/repeating-calendar.md)).
Today the review screen shows the line's name
(`frontend/src/components/LessonPage.tsx`, the review title).

## 6. Starting values

Tunable values; each is a starting value until it is measured or changed.

| Name | Value | Meaning | Where |
|---|---|---|---|
| `TARGET_PASS` | 0.9 | Pass chance at which a line is due | `backend/ml_engine.py`; owner, 2026-12-09 |
| `FORGET_PASS` | 0.6 | Pass chance below which a line counts as likely forgotten | [The calendar](../repeating-calendar/repeating-calendar.md), 2026-12-14; not in the app |
| `RETRY_CHANCE` | 0.5 | Chance that a retry after a wrong move is right, used in the pass chance | `backend/ml_engine.py`; assumed, not measured |
| `L(M)` | 1 up to 8 moves, 2 from 9 | Mistake limit of a review | Session Grading, section 3.2 |
| `FAILS_TO_RESTUDY` | 2 in a row | Failed reviews that put a line on "To relearn" | [Starting more, section 7](../learning-more/learning-more.md#7-starting-values) |

## 7. Decisions

Decisions about one part are in that part's record.

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-12-09 | Bogdan (owner) | "0.9 (unchanged)" | `TARGET_PASS` stays 0.9 | Reviews of long lines become frequent (Session Grading, section 3.8) |
| 2026-12-10 | the project member (Git author Priyaaaanshu) | "Own line" | A joining branch is reviewed as its own short line | How it is stored and shown is open |
| 2026-12-14 | the project member (Git author Priyaaaanshu) | "Accepted, like Learning" | Repeating is an accepted future specification | — |
| 2026-12-14 | the project member (Git author Priyaaaanshu) | "Use the .txt and the repo" | Without `repeating-mode-spec.md`, the teammate's description and the repository are the sources | Requirements only in the missing file are not covered |
| 2026-12-14 | the project member (Git author Priyaaaanshu) | "5 topics" | Repeating is specified in five records, each with its own page | — |

## 8. Open items

Each part's open items are in its record. Across Repeating:

- **First review after study or a relearn**: when it comes is open
  ([first-review timing](../../open/first-review-timing.md)).
- **Measured values**: `RETRY_CHANCE` 0.5 and `FORGET_PASS` 0.6 are assumed;
  the shipped weights were fitted on simulated players and are still to be
  checked against real reviews, so every pass chance and date in these
  records is the app's prediction.

## 9. The four other records

- [One review](../repeating-review/repeating-review.md): no hints, no line
  name, one more try per move, three ways to fail, the grade, the
  corrections and the practice replay.
- [Reviewing an opening](../repeating-session/repeating-session.md): the
  suggested opening, the order of lines and its tie-breaks, where the next
  line starts, stopping, switching, early and same-day reviews.
- [A line you keep forgetting](../repeating-relearn/repeating-relearn.md):
  two failed reviews in a row, "To relearn", the relearn session, and
  relearning a line yourself.
- [The calendar](../repeating-calendar/repeating-calendar.md): review dates,
  forgetting dates and an opening's dates.

## 10. Worked example

One example runs through all five records. Script and output:
[`evidence/repeating_example.py`](evidence/repeating_example.py) and
[`evidence/repeating_example.json`](evidence/repeating_example.json), run on
2026-12-14 with the backend requirements. The app's grading function
`MLEngine.grade_details` grades each review from the attempts and move times
the script gives (the example's own inputs, not recorded play), and the app's
scheduler `MLEngine.schedule_review` with the shipped weights (`d64931c`) sets
the next due day; interval fuzz off. The figure script
[`learning_figures.py`](../learning-redesign/learning_figures.py) re-derives
the pass chances and dates from the JSON's stabilities and asserts every
number the records and pages state. A model run on a stated example, not a
measurement on players.

It continues the
[Repertoire record's example](../learning-repertoire/learning-repertoire.md#10-worked-example):
the same player, who has batch 1 of the Alekhine Defense (lines 1005, 1008,
986, 985; played as Black) and of the Ruy Lopez (2854, 2851; played as
White) in Repeating. Reviews up to day 18 are those the Repertoire script
sets. The Exchange, Karpov (985) failed its reviews on days 12 and 13 and is
under "To relearn"; in this example the player does not relearn it.

- **Day 19**: the Alekhine Defense is reviewed (1005, then 1008).
- **Day 20**: the player does not open the app.
- **Day 21**: the Ruy Lopez is reviewed (2851, then 2854).

Every review is graded Good. The two days are in
[Reviewing an opening, section 8](../repeating-session/repeating-session.md#8-worked-example),
the grades in
[One review, section 8](../repeating-review/repeating-review.md#8-worked-example),
the Karpov in
[A line you keep forgetting, section 7](../repeating-relearn/repeating-relearn.md#7-worked-example)
and the dates after day 21 in
[The calendar, section 7](../repeating-calendar/repeating-calendar.md#7-worked-example).

**Short and long lines.** After their reviews graded Good:

| Line | Own moves | Reviewed | Stability | Next review | Days later | Pass chance then |
|---|---|---|---|---|---|---|
| 1005 Modern, Flohr | 5 | day 19 | 85.7 days | day 44 | 25 | 89.9% |
| 2851 Closed, Chigorin, Yugoslav System | 14 | day 21 | 123.9 days | day 33 | 12 | 89.8% |

The 14-move line holds the higher stability yet comes back after less than
half the time. 2851's pass chance is 90.5% on day 32 and 89.8% on day 33, the
first whole day at or below 90%.
