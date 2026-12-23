# Your repertoire

This record holds the Repertoire screen, the opening card, the Show lines
view with each line's pass chance, how a new batch is started, and relearning.
The page [Your repertoire](index.md) explains it for people. Terms are those
of the [Learning overview, section 2](../learning-why/learning-why.md#2-terms).

## 1. Status

**Accepted (2026-12-09), implemented since 2026-12-15** (`9fae912`), except
that the opening card still draws the batch bar removed from section 3 on
2026-12-22, and narrow screens show a compact tree graph instead of the list
of section 4; acceptance, scope
and the list of differences are in the
[Learning overview, section 1](../learning-why/learning-why.md#1-status).

Implemented before that: the app computes each learned line's pass
chance and shows it against 0.9 (`pass_chance` in `/api/repertoire`, worklog
2026-12-07; [Session Grading, section 3.8](../session-grading/session-grading.md#38-pass-chance-and-scheduling)).

## 2. The Repertoire screen

R26.

- Shows, per opening, what the player has learned, what needs reviewing and
  what needs relearning; a top row says what today asks (study sessions due,
  openings with due reviews, lines to relearn).
- One card per opening, the most urgent first, and a "Start an opening"
  entry ([Studying, section 2](../learning-study/learning-study.md#2-starting-an-opening)).
  Among cards that need the player the same day, those with lines to
  relearn come first, then those with reviews due, then those with a study
  session due (2026-12-10, "Relearn, reviews, study").
- Suggests nothing new: no new batch and no new opening (Bogdan,
  2026-12-07).
- Reviews start per opening: "Review opening" reviews every due line of that
  opening. Due lines are ordered as R19 of the
  [plan](../../open/learning-repeating-redesign.md#23-repeating) says.

## 3. Opening card

Each card shows one opening from its family side: its start-board thumbnail,
its name and side, its state chip, a short status line (lines learned, due
reviews, lines to relearn or current study session), "Review opening" (or
"Start session") and "Show lines". No batch progress bar is shown on the card:
for large openings (such as the Sicilian, with 234 lines then and 262 since 2026-12-23) a "learned out of
total opening" bar is impractical and clutters the small card (Bogdan,
2026-12-22).

- **State chips:** "In study" while a batch of the opening is in study, "In
  Repeating" for learned lines in Repeating.
- **Start-board thumbnail:** the board after the moves that every learnable
  line of the family shares. Verified on 2026-12-10 by a read-only query of
  `backend/tempo_demo.sqlite`: 13 of the 72 families have no shared first
  move among their learnable lines (for example the English Opening, the
  Queen's Gambit and the Réti Opening), so the thumbnail would be the
  starting position. Since 2026-12-23 it is 16 of the 101 families. What the card shows for them is open (section 9).

## 4. Show lines

R26. "Show lines" opens the opening's view:

- the opening as a tree (a list on narrow screens), the learned lines
  coloured, the rest grey;
- every learned line with its predicted pass chance today (section 6); lines
  in study or not started show none;
- tapping a line opens a small menu: **Relearn** (section 7) and **Review**,
  a normal review of that line alone, graded and recorded like any review.
  A line listed under "To relearn" offers only **Relearn**: its reviews pause
  until it is relearned (section 7, "Pause reviews");
- the view never shows a line's moves, so it cannot give the answers away;
- "Learn a new batch" (section 5).

## 5. Learn a new batch

R9. Only when the player taps "Learn a new batch" does the app prepare the
opening's next batch and show it on the tree, where the player can change it
before starting
([Batching, section 8](../learning-redesign/learning-redesign.md#8-adjusting-a-batch-on-the-tree)).
If a recommendation applies (a batch of the opening still in study, too many
openings in study, overdue reviews), the warning comes at this tap
([Starting more](../learning-more/learning-more.md)).

## 6. Pass chance

The probability, from the per-move recall model
([move recall record](../move-recall/move-recall.md)), that the player passes
a review of the whole line now: at most `L(M)` mistakes, 1 for lines of up to
8 own moves and 2 from 9, each corrected on the one unaided retry
([Session Grading, sections 3.2 and 3.8](../session-grading/session-grading.md#32-mistake-limits-by-line-length)).
It falls between reviews and rises after each passed review.

## 7. Relearn and To relearn

- **Player-started relearn** (R27). Every learned line has "Relearn" in its
  menu: one short session like study session 1 (show, fading help, recall
  without help; [Studying, section 4](../learning-study/learning-study.md#4-study-session-1)).
  It is not recorded: not a review, does not feed FSRS and does not change the
  line's due date (Bogdan, 2026-12-07: "telemetry won't be used").
- **Forced relearn** (R23). After `FAILS_TO_RESTUDY` failed reviews (Again) in
  a row, starting value 2, the line is listed under **To relearn** on the
  Repertoire screen and gets the same session.
  - **Reviews pause** while the line is listed under "To relearn": it is not
    due and is not offered for review (2026-12-09, "Pause reviews"). The
    Repertoire screen keeps the line visible under "To relearn" as the
    reminder, since a line never relearned is never reviewed again.
  - The relearn **is recorded** (2026-12-09, "Recorded, count reset"):
    finishing it takes the line off "To relearn" and resets the line's count
    of failed reviews in a row to 0.
  - Finishing it plans the line's next review, and Repeating resumes from
    there (2026-12-09, "Pause reviews"). That review follows the same
    first-review rule as a line whose batch has just finished studying
    ([Studying, section 7](../learning-study/learning-study.md#7-saving-and-memory-state), R17;
    2026-12-09, "Like a newly studied line"). That rule is still open
    ([first-review timing](../../open/first-review-timing.md)): one rule for
    both cases.
  - The session itself is not graded.

## 8. Decisions

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-12-07 | Bogdan (owner) | (agreed in chat) | Screen suggests nothing new; reviews per opening; pass chance per line; moves never shown | — |
| 2026-12-07 | Bogdan (owner) | "telemetry won't be used" | A relearn the player starts is not recorded | Nothing is learned about how often players relearn |
| 2026-12-09 | the project member (Git author Priyaaaanshu) | "Recorded, count reset" | A forced relearn is recorded, resets the fail count, and takes the line off "To relearn" | Not graded, so FSRS gets no grade from it |
| 2026-12-09 | the project member (Git author Priyaaaanshu) | "Pause reviews" | While a line is under "To relearn" its reviews pause; the recorded relearn plans its next review and reviews resume from there | A line never relearned stops being reviewed, so the app must keep it visible as a reminder |
| 2026-12-10 | the project member (Git author Priyaaaanshu) | "Relearn, reviews, study" | Cards needing the player the same day: lines to relearn first, then reviews due, then a study session due | Relearning first can bury reviews about to become overdue |
| 2026-12-09 | the project member (Git author Priyaaaanshu) | "Like a newly studied line" | After a forced relearn the next review follows the first-review rule of a newly studied line (R17): one rule instead of two | It inherits the open first-review timing |
| 2026-12-22 | Bogdan (owner) | "i think for 1 we just remove the bar completely , its too much info for that small card" | Remove the batch progress bar from opening cards on the Repertoire screen | Cards no longer show a visual batch ratio; status stays in the text line and Show lines tree |

## 9. Open items

Kept in the [plan, section 5](../../open/learning-repeating-redesign.md#5-not-agreed-yet):
what the card's thumbnail shows for a family with no shared start
(section 3); reviewing one line chosen by the player ("Review" in the menu) against the
settled rule that the app chooses the line, which the
[App & Practice record](../app-practice/app-practice.md#unresolved-repeating-behavior)
holds for the owner's decision.

## 10. Worked example

The numbers the page's mockups show. Script and output:
[`evidence/repertoire_example.py`](evidence/repertoire_example.py) and
[`evidence/repertoire_example.json`](evidence/repertoire_example.json): the
app's `MLEngine` with the per-move weights shipped on 2026-12-12 (`d64931c`,
`backend/fitted_global.csv`), interval fuzz off, run with the system Python
and `-I`. A model run on a stated example, not a measurement on players. On
2026-12-14 the example was rerun with those weights, and the figure script
re-derives every pass chance from the JSON's stabilities (to 1e-9). The
weights were refitted on simulated players in [the refit experiment of 2026-12-09](../../../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md);
they are still to be checked against real reviews, so the numbers here are
the app's predictions.

- **Today is day 19.** Every review is graded Good and done on the day the
  scheduler sets, except as stated.
- **Alekhine Defense, batch 1** in Repeating
  ([Batching, section 12](../learning-redesign/learning-redesign.md#12-worked-examples)), first reviewed on day 0.
- **Ruy Lopez, batch 1** in Repeating, first reviewed on day -6.
- **Caro-Kann Defense, batch 1** in study: study session 1 on day 18,
  session 2 due today; no reviews and no pass chance.

| Opening | Line | Own moves | Review days | Next review set for | Pass chance today | State today |
|---|---|---|---|---|---|---|
| Alekhine | 1005 Modern, Flohr | 5 | 0, 1, 3, 8 | day 19 | 90.2% (shown 90%) | due |
| Alekhine | 1008 Modern, Vitolins Attack | 5 | 0, 1, 3, 8 | day 19 | 90.2% (90%) | due |
| Alekhine | 986 Exchange, Voronezh | 8 | 0, 1, 2, 4, 8, 15 | day 27 | 96.3% (96%) | not due |
| Alekhine | 985 Exchange, Karpov | 10 | 0, 1, 2, 4, 7, then 12 and 13 graded Again | paused | 20.3% (20%) | to relearn |
| Ruy Lopez | 2854 Closed, Chigorin, Panov System | 13 | -6, -5, -4, -3, -1, 2, 6, 12 | day 21 | 91.8% (92%) | not due |
| Ruy Lopez | 2851 Closed, Chigorin, Yugoslav System | 14 | -6, -5, -4, -3, -1, 2, 6, 12 | day 20 | 91.2% (91%) | not due |

- **Alekhine card:** 4 lines learned, 2 due today, 1 to relearn. Line 985
  failed two reviews in a row (`FAILS_TO_RESTUDY` 2), so it is under "To
  relearn" and its reviews pause (section 7). The scheduler had set day 14
  after the second Again; the pause overrides it.
- **Ruy Lopez card:** 2 lines, none due today.
