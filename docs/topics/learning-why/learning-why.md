# Learning mode: overview

This record holds the terms, the loop and the research basis of TEMPO's
Learning design, and routes to the six records that specify its parts. The
page [How does Learning mode work?](index.md) explains it for people.
Requirement numbers R1 to R27 are those of the
[redesign plan](../../open/learning-repeating-redesign.md); they are kept for
traceability.

## 1. Status

**Accepted on 2026-12-09 and mostly implemented since 2026-12-15**
(`9fae912`). Batches, the three study sessions, the warnings, the opening
tree, the Repertoire screen and relearning run in the app
(`backend/batches.py`, `backend/learning.py`,
`frontend/src/components/FamilyPage.tsx`, `StudyPage.tsx` and
`RepertoirePage.tsx`). The settled modes stay in
[project context, section 4](../../PROJECT_CONTEXT.md#4-the-two-modes).

Where the app differs from these records, found by reading the source at
`7808557` on 2026-12-22 (not a full audit; the app was not run):

| Specified | In the app |
|---|---|
| A second own move at one position brings a warning, not a block ([Opening tree, section 3](../learning-opening-tree/learning-opening-tree.md#3-rule-1-one-own-move-per-position), changed 2026-12-16) | Blocked: `start_batch` refuses such a batch, and the tree offers a swap or nothing |
| A learned joining branch gets its own review schedule ([Batching, section 3](../learning-redesign/learning-redesign.md#3-rules-every-batch-follows)) | It is studied, but only catalog lines enter Repeating (`complete_session`) |
| Study sessions play every line from move 1 by default; rewinding to the branch point is a setting ([Studying, section 6](../learning-study/learning-study.md#6-line-order-in-a-session), decided 2026-12-23) | Always rewinds, no setting (`sessionStarts` in `frontend/src/lib/studyOrder.ts`, read at `f353d09`) |
| Popularity batch order as a player setting ([Popularity, section 4](../learning-popularity/learning-popularity.md#4-the-popularity-option)) | Not built; it waits for the game counts of W1 |
| No batch progress bar on an opening card ([Repertoire, section 3](../learning-repertoire/learning-repertoire.md#3-opening-card), changed 2026-12-22) | The card still draws the bar |
| On narrow screens the tree gives way to a list ([Repertoire, section 4](../learning-repertoire/learning-repertoire.md#4-show-lines)) | A compact tree graph since `7b271df` (2026-12-17) |

- Accepted on 2026-12-09 by Priyaaaanshu (team member), in his words: "now
  we have to make it official". Asked what official means, he chose to follow
  the documentation kit's rule: an accepted future specification, labelled
  separately from implemented behaviour
  ([From open work to subject knowledge](../../../.docs-kit/rules/documentation.md#from-open-work-to-subject-knowledge)).
- The design was worked out between Bogdan (owner) and an agent from
  2026-11-30 to 2026-12-07; each item's agreement is dated in the record that
  holds it.
- The acceptance covers Learning: R1 to R17 and R24 to R27, and the
  decisions of 2026-12-09 in these records. Repeating (R18 to R23, R28, R29) was
  accepted on 2026-12-14 and is specified in the
  five Repeating records starting at the [Repeating overview](../repeating-redesign/repeating-redesign.md); its grading rule is decided and implemented under the
  [Session Grading record](../session-grading/session-grading.md#1-scope-and-status).
- Implementation is owned by the plan's workstreams
  ([section 3](../../open/learning-repeating-redesign.md#3-workstreams)).

Related behaviour that was implemented before, not part of this acceptance:
each learned line's predicted pass chance is computed and shown
(`pass_chance` in `/api/repertoire`, worklog 2026-12-07), and Repeating runs
without hints (Session Grading record, section 4.1).

## 2. Terms

One term per object; the pages use the same words.

| Term | Meaning |
|---|---|
| Opening | One opening family of the catalog (a row of `opening_families`), for example the Caro-Kann Defense. The catalog has 101 families since 2026-12-23; the one of 2026-12-08, which the pages show, had 72. The pages say "opening"; the catalog record says "family". |
| Family side | The side, White or Black, that chooses the opening (`opening_families.family_side`). An opening is learned from its family side only ([Opening tree, section 5](../learning-opening-tree/learning-opening-tree.md#5-family-side-only)). |
| Own move | A move of the family side, the player's move. |
| Opponent move | A move of the other side. |
| Line | One learnable catalog line of an opening (`opening_lines` with `learnable = 1`): one exact sequence of moves from the start. The catalog has 2,262 lines since 2026-12-23, of which 1,466 are learnable (1,962 and 1,243 before); only learnable lines are learned ([catalog decision 8](../catalog-data/catalog-data.md#8-only-subvariations-can-be-learned)). |
| Tree | The lines of one opening drawn together: they share a start and split where they differ. |
| Main line | The one line of an opening that Learning suggests first, chosen by the rule in [Batching, section 5](../learning-redesign/learning-redesign.md#5-main-line). |
| Variation | Any other line of the opening; it leaves the main line, or another variation, at some move. |
| Batch | A set of lines of one opening, studied together ([Batching, section 2](../learning-redesign/learning-redesign.md#2-batch)). |
| Study session | One of the `STUDY_SESSIONS` sessions, on different days, in which every line of a batch is played ([Studying, section 3](../learning-study/learning-study.md#3-schedule)). |
| Finished studying | A batch whose last study session is done; its lines enter Repeating. |
| Repeating | The mode that keeps learned lines: each line comes back on its own, as FSRS schedules it. |
| Review | One Repeating test of one line, without hints, graded by the [Session Grading record](../session-grading/session-grading.md#3-the-rule). |
| Pass chance | The predicted chance that the player passes a review of the line now: at most `L(M)` mistakes (1 for lines of up to 8 own moves, 2 from 9), each corrected on the one unaided retry; formula in [Session Grading, section 3.8](../session-grading/session-grading.md#38-pass-chance-and-scheduling). |
| Relearn | One short session for one learned line, like study session 1 ([Repertoire, section 7](../learning-repertoire/learning-repertoire.md#7-relearn-and-to-relearn)). |
| Repertoire | The openings a player has started and what they learned of each ([Repertoire record](../learning-repertoire/learning-repertoire.md)). |

[Project context, section 3](../../PROJECT_CONTEXT.md#3-core-vocabulary)
defines "session" as one run through a line; in this design that is a review
in Repeating, while a study session covers every line of a batch.

## 3. The loop

Every batch of an opening goes through the same four steps:

1. **Prepare a batch.** On the player's request ("Learn a new batch"), the app
   suggests the next batch, the main line first; the player may change it
   ([Batching, section 8](../learning-redesign/learning-redesign.md#8-adjusting-a-batch-on-the-tree)).
2. **Study it.** `STUDY_SESSIONS` (3) study sessions on different days,
   strongly recommended within `STUDY_WINDOW_DAYS` (4) days (not a hard
   constraint): session 1 shows the moves with help that
   fades, sessions 2 and 3 are recall only
   ([Studying](../learning-study/learning-study.md)).
3. **Repeating keeps it.** Each line of the finished batch is reviewed on its
   own, as FSRS schedules it.
4. **The next batch.** The player asks for it when they want; the app never
   prompts. Limits on how much to study at once are recommendations with a
   warning ([Starting more](../learning-more/learning-more.md)).

Learning and Repeating run side by side: while one batch is studied, the
lines of earlier batches keep coming back for reviews.

## 4. Research basis

The design leans on three published findings, as the page cites them.
Nothing in this design has been measured on players.

| Finding | Source | Where the design uses it |
|---|---|---|
| Retrieving an answer builds more memory than restudying it | [Karpicke and Roediger, 2008](https://doi.org/10.1126/science.1152408) | Recall without help in study sessions; reviews without hints |
| Guidance that is always present is learned instead of the task (guidance hypothesis) | [doi:10.1080/02701367.1994.10607635](https://doi.org/10.1080/02701367.1994.10607635) | Help that fades inside study session 1 |
| Relearning on several days keeps more than one long session (successive relearning) | [doi:10.1177/09637214221100484](https://doi.org/10.1177/09637214221100484) | Three study sessions on different days |

The page's memory curve is not an illustration: it is one line's pass chance computed by the app's own scheduler ([section 7](#7-memory-example)). It shows how Repeating keeps a line, not a measurement on players.

## 5. Where each part is specified

| Record | Holds | Requirements |
|---|---|---|
| [An opening is a tree](../learning-opening-tree/learning-opening-tree.md) | The tree, rules 1 and 2, positions as boards, family side, the catalog facts a learner meets, extended lines and their tag | R2, R3, R24, R25 |
| [Batching](../learning-redesign/learning-redesign.md) | Batches, rule 3, size, main line, order, adjusting | R1, R4, R5, R7, R8, R9, R10 |
| [How popularity is measured](../learning-popularity/learning-popularity.md) | Share, reach, the popularity option, game counts | R6, R8 option, W1 |
| [Studying a batch](../learning-study/learning-study.md) | Starting an opening, study sessions, saving | R12 to R17 |
| [Your repertoire](../learning-repertoire/learning-repertoire.md) | Repertoire screen, Show lines, pass chance, relearn | R9, R23, R26, R27 |
| [When to start more](../learning-more/learning-more.md) | Recommendations and warnings, starting values | R5, R11 |

Open choices stay in the
[plan, section 5](../../open/learning-repeating-redesign.md#5-not-agreed-yet).

## 6. Decisions

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-11-30 | Bogdan (owner), with an agent | "Proposal pending team confirmation" | Learning in batches over several days, Repeating by line | Built from research on other domains; not measured on chess players |
| 2026-12-09 | Priyaaaanshu (team member) | "now we have to make it official" | The Learning design is an accepted future specification, recorded in these seven records | Steps 2 to 4 and 6 of the [plan's confirmation list](../../open/learning-repeating-redesign.md#1-when-the-team-confirms) are not done by this change; all starting values are untested ([Starting more, section 7](../learning-more/learning-more.md#7-starting-values)) |

## 7. Memory example

One line's predicted pass chance in Repeating, computed by the app's
scheduler. Script and output:
[`evidence/memory_example.py`](evidence/memory_example.py) and
[`evidence/memory_example.json`](evidence/memory_example.json). The script runs
the app's `MLEngine` (`backend/ml_engine.py`) with the shipped FSRS-6 weights
(`backend/fitted_global.csv`) under the system Python with `-I`, because the
docs venv lacks `fsrs`. This is a model run on a stated example, not a
measurement on players.

- **Example:** a line of 12 own moves, the length of the Caro-Kann main line
  ([Batching, section 5](../learning-redesign/learning-redesign.md#5-main-line));
  every review graded Good, on the day the scheduler sets, for 60 days.
  Interval fuzz is off so that the days are reproducible; the app keeps it
  on, which moves each interval of 3 days or more by a few days at random.
- **Start:** study sets no memory
  ([Studying, section 7](../learning-study/learning-study.md#7-saving-and-memory-state), R17),
  so the first Repeating review, day 0, is the curve's start.
- **Review days** (from the JSON): 0, 1, 2, 3, 5, 8, 13, 20, 30, 45; the
  next would be day 67.
- **Pass chance just before each review**, computed from the JSON's
  stabilities with the FSRS-6 forgetting curve (decay `w20` = 0.117834) and
  `p_pass(R, 12)` with mistake limit 2 and retry chance 0.5
  ([Session Grading, section 3.8](../session-grading/session-grading.md#38-pass-chance-and-scheduling)):

  | Review on day | 1 | 2 | 3 | 5 | 8 | 13 | 20 | 30 | 45 |
  |---|---|---|---|---|---|---|---|---|---|
  | Pass chance | 70.3% | 88.0% | 92.5% | 89.7% | 90.1% | 89.2% | 90.1% | 90.4% | 90.1% |

  From day 5 on, each review falls at the scheduler's 0.9 pass target
  (`TARGET_PASS`; per-move target 0.9825 for 12 moves), within whole-day
  rounding: 89.2% to 90.4%. Before reviews 2 to 4 it is 70%, 88% and 93%,
  because the scheduler sets intervals in whole days of at least 1
  (reading of the numbers, not checked in the scheduler's code).
- **Weights:** the run uses the per-move weights shipped on 2026-12-12
  (`d64931c`), refitted in [the refit experiment of 2026-12-09](../../../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md).
  On simulated players they predict the pass chance far better than the
  weights before them, which predicted too low; but all those players were
  simulated, and some parameters are not pinned down by that data. The
  numbers here are the app's predictions, to be checked against real reviews.
- **Reviewed once and never again:** from the day-0 review (stability 2.23
  days), the pass chance falls to 46.0% at day 3 and 9.2% at day 30.
