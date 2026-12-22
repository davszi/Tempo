# Repeating: the calendar

This record specifies the calendar of Repeating: each opening's review date
and forgetting date, how both are computed and how they move. R29 (asked by
Bogdan on 2026-12-10; accepted 2026-12-14, "Accept, 60% as a starting
value"). The page [What does the calendar show?](index.md) explains it for
people. Terms, status and the shared worked example are in the
[Repeating overview](../repeating-redesign/repeating-redesign.md).

## 1. Status

**Accepted; the calendar is not built, both dates are** (`9fae912`,
2026-12-15). The app computes each line's review date and forgetting date
(`forget_at` in `/api/repertoire`) and shows them in the line's menu on the
Repertoire screen, not on a calendar and not per opening
([plan, section 3](../../open/learning-repeating-redesign.md#3-workstreams)).
Section 5 says the calendar is the only place for the forgetting date; the
app differs there.

## 2. Two dates

For each line, after its last review:

- **Review date**: the day the line is due, when its pass chance has fallen
  to `TARGET_PASS` = 0.9
  ([overview, section 4](../repeating-redesign/repeating-redesign.md#4-when-a-line-is-due)).
- **Forgetting date**: the first day on which the line's pass chance, if the
  line is never reviewed again, is below `FORGET_PASS` = 0.6: the point where
  the player has most likely forgotten it. The teammate's description says
  "about 60%"; 0.6 is a starting value, not a measurement.

Both use the same formulas: `p_pass(recall_after(stability, days since the
last review), M)` (`backend/ml_engine.py`), with the shipped weights.

## 3. How the dates move

- Both dates are computed again after every review of the line: a pass
  moves them later, an Again brings them closer. A pass on the same day as
  the line's last review leaves its stability, and so its review date, as
  they were
  ([Reviewing an opening, section 5](../repeating-session/repeating-session.md#5-stopping-switching-early-and-same-day-reviews)).
- The forgetting date comes well after the review date. In section 7 it comes
  61 to 199 days later. Skipping a review by a few days does not make a line
  forgotten; the calendar shows how much slack there is.
- A line of more moves loses pass chance faster at the same stability
  ([overview, section 4](../repeating-redesign/repeating-redesign.md#4-when-a-line-is-due)),
  so both its dates come sooner.

## 4. An opening's dates

- The calendar shows, for each opening, its review date and its forgetting
  date.
- An opening's dates are the earliest among its lines: the review date of its
  next due line and the earliest forgetting date of its lines. This is still
  to confirm with Bogdan (teammate's description, section 7); the worked
  example uses it.
- The two dates of an opening may come from different lines.

## 5. Where the dates appear

- The calendar is the only place the forgetting date appears for now
  (teammate's description, section 7).
- What the calendar shows for a line under "To relearn", whose reviews are
  paused, is not decided (section 6).

## 6. Open items

- **An opening's dates** are the earliest among its lines: still to confirm
  with Bogdan.
- **A line under "To relearn"**: what the calendar shows for it is not
  decided; the worked example leaves it off the calendar
  ([A line you keep forgetting](../repeating-relearn/repeating-relearn.md)).
- **`FORGET_PASS`** 0.6 is assumed; it would need measured reviews of lines
  left long unreviewed to check.
- The layout of the calendar (a list of dates, as in the teammate's
  description, or a month view) is not decided.

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-12-14 | the project member (Git author Priyaaaanshu) | "Accept, 60% as a starting value" | Calendar with review and forgetting dates, `FORGET_PASS` 0.6 (R29) | 0.6 is not measured; the teammate wrote "about 60%" |

## 7. Worked example

From the shared example
([overview, section 10](../repeating-redesign/repeating-redesign.md#10-worked-example)),
the dates after day 21, with no review after it.

| Line | Own moves | Last review | Stability | Review date | Forgetting date | Days between |
|---|---|---|---|---|---|---|
| 986 Exchange, Voronezh | 8 | day 15 | 71.3 days | day 27 | day 94 | 67 |
| 2851 Closed, Chigorin, Yugoslav System | 14 | day 21 | 123.9 days | day 33 | day 94 | 61 |
| 2854 Closed, Chigorin Defense, Panov System | 13 | day 21 | 123.9 days | day 34 | day 102 | 68 |
| 1005 Modern, Flohr | 5 | day 19 | 85.7 days | day 44 | day 243 | 199 |
| 1008 Modern, Vitolins Attack | 5 | day 19 | 85.7 days | day 44 | day 243 | 199 |
| 985 Exchange, Karpov | 10 | day 13 | — | paused | — (to relearn) | — |

- Every review date falls where the pass chance has dropped to between 89%
  and 91% (whole days), and every forgetting date is the first day below 60%.
  2851's pass chance is 60.3% on day 93 and 59.95% on day 94.
- 2851 and 2854 hold the same stability, 123.9 days; the 14-move line's
  dates come sooner: review day 33 against 34, forgetting day 94 against
  102.

**The calendar**, taking each opening's earliest dates (section 4):

| Opening | Review date | From | Forgetting date | From |
|---|---|---|---|---|
| Alekhine Defense | day 27 | 986 Exchange, Voronezh | day 94 | 986 Exchange, Voronezh |
| Ruy Lopez | day 33 | 2851 Yugoslav System | day 94 | 2851 Yugoslav System |

The two openings share forgetting day 94 although their review dates are six
days apart.
