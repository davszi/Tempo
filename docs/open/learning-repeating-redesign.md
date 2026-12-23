# Plan: Learning in batches and Repeating by line

**Implementation (source read at `7808557` on 2026-12-22):** most of W2 and W3
landed on 2026-12-15 in `9fae912` and `77bf766`, before steps 2 to 4 of
section 1 were done. What the app still does differently is listed in the
[Learning overview, section 1](../topics/learning-why/learning-why.md#1-status)
and the [Repeating overview, section 5](../topics/repeating-redesign/repeating-redesign.md#5-what-is-built);
the calendar (R29) is not built. No landing of W1, W5 or W6 is recorded in this plan.

**Status: Learning confirmed on 2026-12-09 by Priyaaaanshu** (team member):
"now we have to make it official", as an accepted future specification. R1 to R17 and R24 to R27 now live in seven topic records, starting
at the [Learning overview](../topics/learning-why/learning-why.md); section 2
keeps each R-number as a pointer. **Repeating confirmed on 2026-12-14 by
Priyaaaanshu** (team member): "Accepted, like Learning", as an accepted future
specification. R18 to R23 and the new R28 and R29 now live
in five Repeating records, starting at the
[Repeating overview](../topics/repeating-redesign/repeating-redesign.md),
built from a teammate's description of 2026-12-10 (the
`repeating-mode-spec.md` it names was not available).
Do not start a workstream below until the remaining steps of section 1 are
done and a person assigns it.

Exception: on 2026-12-09 the owner started W4, the grading work, ahead of
the confirmation (see its row in section 3).

This plan holds the implementation work for a redesign of Learning and
Repeating. The design was agreed in a chat discussion on 2026-11-30 between
Bogdan and an agent. Bogdan chose its status in his words: "Proposal pending
team confirmation". The Learning part was confirmed on 2026-12-09 (status
above) and the Repeating part on 2026-12-14. Until the work
lands, the settled rules in
[project context, sections 4 and 9](../PROJECT_CONTEXT.md#4-the-two-modes)
and the current behaviour in the
[App & Practice record](../topics/app-practice/app-practice.md) stay in force.

The design is explained for people on pages: the Learning group,
which starts at [How does Learning mode work?](../topics/learning-why/index.md)
(`learning-why.html`) and includes [Batching](../topics/learning-redesign/index.md)
(`learning-redesign.html`), and the Repeating group of five pages, which
starts at [How does Repeating mode work?](../topics/repeating-redesign/index.md)
(`repeating-redesign.html`). The Learning and Repeating requirements live in
the topic records; this plan keeps the open choices and the workstreams.

## 1. When the team confirms

Do these in order, before any workstream starts:

Progress on 2026-12-09, for Learning: step 1 is done; step 5 is done for the
records (the seven Learning topic records, not the App & Practice record) and
the pages are being rewritten from them; steps 2, 3, 4 and 6 are not done.

Progress on 2026-12-14, for Repeating: steps 1, 5 and 6 are done (the five
Repeating records, starting at the
[Repeating overview](../topics/repeating-redesign/repeating-redesign.md), their
pages and the worklog); steps 2, 3 and 4 are not done.

1. Change the status line above to `Confirmed on YYYY-MM-DD by NAME`, with the
   confirming words.
2. Revise [project context, section 4](../PROJECT_CONTEXT.md#4-the-two-modes)
   and [section 9](../PROJECT_CONTEXT.md#9-the-earlier-prototype): Learning
   teaches batches studied over several days; the player may choose what to
   review; no hints during a review stays.
3. Write the design into the
   [App & Practice record](../topics/app-practice/app-practice.md) as an
   accepted future specification, separate from implemented behaviour, and
   close its unresolved Repeating behaviour section.
4. Note in [first-review timing](first-review-timing.md) that, for batches,
   study sessions 2 and 3 take over the role of the next-day first review.
5. Move the design content of the two proposal pages into those records, so
   that the pages explain records instead of declaring
   `page_only = "proposal under discussion"`.
6. Record the confirmation in the [worklog](../worklog.md).

If the team rejects the proposal, the person decides whether this plan and the
two proposal pages are deleted; the hidden page
`learning-and-repeating.html` goes back into navigation in
`docs/site/site.toml`.

## 2. The design, as requirements

Terms follow [project context, section 3](../PROJECT_CONTEXT.md#3-core-vocabulary).
"Own move" is a move of the player's side; "opponent move" is a move of the
other side.

### 2.1 Batches (Learning)

Accepted on 2026-12-09; each item now lives in its record.

- R1. Batch: [Batching, section 2](../topics/learning-redesign/learning-redesign.md#2-batch).
- R2. Rule 1, one own move per position (a position is the board): [Opening tree, section 3](../topics/learning-opening-tree/learning-opening-tree.md#3-rule-1-one-own-move-per-position).
- R3. Rule 2, any number of opponent moves: [Opening tree, section 4](../topics/learning-opening-tree/learning-opening-tree.md#4-rule-2-any-number-of-opponent-moves).
- R4. Rule 3, no gaps: [Batching, section 3](../topics/learning-redesign/learning-redesign.md#3-rules-every-batch-follows).
- R5. Recommended size: [Batching, section 4](../topics/learning-redesign/learning-redesign.md#4-recommended-size).
- R6. Reach: [Popularity, section 3](../topics/learning-popularity/learning-popularity.md#3-reach).
- R7. Candidate: [Batching, section 6](../topics/learning-redesign/learning-redesign.md#6-batch-order-default-depth-first).
- R8. Batch order: default in [Batching, section 6](../topics/learning-redesign/learning-redesign.md#6-batch-order-default-depth-first), main line in [section 5](../topics/learning-redesign/learning-redesign.md#5-main-line), option in [Popularity, section 4](../topics/learning-popularity/learning-popularity.md#4-the-popularity-option).
- R9. Adjusting; next batch prepared only on "Learn a new batch": [Batching, section 8](../topics/learning-redesign/learning-redesign.md#8-adjusting-a-batch-on-the-tree).
- R10. Tree view: [Batching, section 8](../topics/learning-redesign/learning-redesign.md#8-adjusting-a-batch-on-the-tree).
- R11. Suggestions, not gates: [Starting more](../topics/learning-more/learning-more.md#2-suggestions-not-gates).

### 2.2 Study sessions (Learning)

Accepted on 2026-12-09; each item now lives in its record.

- R12. Study session 1: [Studying, section 4](../topics/learning-study/learning-study.md#4-study-session-1).
- R13. Study sessions 2 and 3: [Studying, section 5](../topics/learning-study/learning-study.md#5-study-sessions-2-and-3).
- R14. Schedule: [Studying, section 3](../topics/learning-study/learning-study.md#3-schedule).
- R15. Line order in a session: [Studying, section 6](../topics/learning-study/learning-study.md#6-line-order-in-a-session).
- R16. Saving: [Studying, section 7](../topics/learning-study/learning-study.md#7-saving-and-memory-state).
- R17. Memory state (option 1): [Studying, section 7](../topics/learning-study/learning-study.md#7-saving-and-memory-state).

### 2.3 Repeating

Accepted on 2026-12-14; each item now lives in a Repeating record
(R18: [overview, section 4](../topics/repeating-redesign/repeating-redesign.md#4-when-a-line-is-due);
R19 and R20: [Reviewing an opening](../topics/repeating-session/repeating-session.md);
R21, R22 and R28: [One review](../topics/repeating-review/repeating-review.md);
R23 and R27: [A line you keep forgetting](../topics/repeating-relearn/repeating-relearn.md);
R29: [The calendar](../topics/repeating-calendar/repeating-calendar.md)). The text below is kept as it was accepted,
with the 2026-12-14 changes marked.

- R18. Each learned line (per side) is reviewed individually, with its own
  FSRS state and due date, using the decided
  [per-move recall model](../topics/move-recall/move-recall.md).
  A learned joining branch is reviewed as its own short line, the moves up
  to the join (2026-12-10, Priyaaaanshu, "Own line";
  [Batching, section 3](../topics/learning-redesign/learning-redesign.md#3-rules-every-batch-follows)).
- R19. **Order.** The planner picks the due lines, as it does today; the app
  shows them by opening (on the Repertoire screen, cards needing the player
  the same day put lines to relearn first, then reviews due, then a study
  session due: 2026-12-10, Priyaaaanshu, "Relearn, reviews, study",
  [Repertoire, section 2](../topics/learning-repertoire/learning-repertoire.md#2-the-repertoire-screen)),
  the opening with the most due lines first, and inside
  it the most urgent lines first (lowest pass chance). Ties (2026-12-14):
  openings with as many due lines by the lowest pass chance among them
  ("Lowest pass chance among its due lines"); lines with the same pass
  chance in the batch's walk order ("Batch's walk order"). The player
  may review any opening at any time, stop or switch. Reviews of lines not yet
  due follow the usual FSRS rules.
- R20. **Line order in a review session.** Lowest pass chance first, as R19
  (2026-12-14, "Lowest pass chance first"; this replaces "As R15", walk
  order). Each next line starts as R15 says, from the last position it
  shares with the line before; shared moves played
  correctly in the line before count as recalled for the next line. Grading
  of such part-way lines (limit from the whole line, clean prefix only, time
  from the new moves) was accepted by the owner on 2026-12-09:
  [Session Grading record, section 11.5](../topics/session-grading/session-grading.md#43-part-way-lines-in-a-review-session).
- R21. **No hints.** A wrong move is taken back and the player tries again; no
  arrow and no revealed move during the review. This replaces the app's
  current four review hints. Accepted by the owner on 2026-12-09 with one
  unaided retry per move, Again on a second miss or on an "I don't remember"
  button, and an immediate end over the mistake limit
  ([Session Grading record, section 11.2](../topics/session-grading/session-grading.md#41-review-behaviour)).
- R22. **Corrections after the review.** After a review ends, the moves the
  player missed are shown with the right move; after a review that ended
  early, the untested rest of the line follows (owner, 2026-12-09).
- R23. **Forgotten line.** A failed review (Again) brings the line back as
  FSRS schedules. `FAILS_TO_RESTUDY` failed reviews in a row (starting value 2)
  send the line to one study session like session 1 of a batch (show, fading
  help, then recall without help, as R12), after which it returns to
  Repeating. Decided on 2026-12-09 by Priyaaaanshu ("Recorded, count
  reset" and "Pause reviews"): while the line is under "To relearn" its
  reviews pause; the relearn is recorded, resets the fail count to 0, is not
  graded, and plans the line's next review, from which reviews resume (a
  line under "To relearn" offers no "Review"); that
  review follows the first-review rule of a newly studied line (R17,
  "Like a newly studied line"), itself still open in
  [first-review timing](first-review-timing.md)
  ([Repertoire, section 7](../topics/learning-repertoire/learning-repertoire.md#7-relearn-and-to-relearn)).
- R28. **Hidden line name.** During a review only the opening's name shows;
  the line's name appears on the result card (asked by Bogdan on
  2026-12-10; accepted 2026-12-14, "Yes, accepted").
- R29. **Calendar.** Each opening's review date and forgetting date, the first
  day its pass chance would be below `FORGET_PASS` (0.6, starting value) if
  never reviewed (asked by Bogdan on 2026-12-10; accepted 2026-12-14,
  "Accept, 60% as a starting value"). An opening's dates being the earliest
  of its lines is still to confirm.

### 2.4 Side

- R24. Dropped on 2026-12-07 (owner: "option B use family side only"): an
  opening is always learned from its family's side; no side choice and no
  second repertoire for the other side. The rule and its consequence are in
  [Opening tree, section 5](../topics/learning-opening-tree/learning-opening-tree.md#5-family-side-only).
- R25. Family side as input, one schedule per (player, line), no side stored:
  [Opening tree, section 5](../topics/learning-opening-tree/learning-opening-tree.md#5-family-side-only).

### 2.5 Repertoire

Accepted on 2026-12-09; each item now lives in its record.

- R26. Lines and pass chance: [Repertoire, sections 2 to 6](../topics/learning-repertoire/learning-repertoire.md#2-the-repertoire-screen).
- R27. Relearn: [Repertoire, section 7](../topics/learning-repertoire/learning-repertoire.md#7-relearn-and-to-relearn).

## 3. Workstreams

Each workstream names its owner team, deliverable, scope, inputs, files it owns
and its completion condition. Report completion and blockers under the
[handoff rules](../../.docs-kit/rules/engineering/handoffs.md). A change to the
agreed design goes back to the person; it is not built on the way.

| ID | Owner | Deliverable | Owns | Needs | Done when |
|---|---|---|---|---|---|
| W1 | Data team | For the popularity option of R8 only: a table of game counts for every position of the catalog tree, matched by move sequence over all ratings, and the share of each move at its position | The new count table and its build script; the catalog record's section on it | Catalog in `backend/tempo_demo.sqlite`; a Lichess game source, with its identity recorded | Counts exist for every catalog position; source, date range, speeds counted and minimum-count rule are recorded in the [Catalog & Data record](../topics/catalog-data/catalog-data.md) |
| W2 | Backend | Batch builder (R2–R9), study-session state and suggestion warnings (R11–R17), pass chance per line (R26), Repeating changes (R18–R23), the family side as input (R25), HTTP endpoints | `backend/practice_controller.py`, `backend/store.py`, `backend/web.py`, `backend/ml_controller.py`, scheduling parts of `backend/ml_engine.py`; `backend/tests/` | W1 (shares); W4 (grading of part-way lines) | Unit tests cover R2–R5, R8 in both orders (the option on a fixed share table), R11 warnings, R14 with pauses, R20–R23; `player_lines` keeps its key (R25); the HTTP contract is recorded in the App & Practice record |
| W3 | Frontend | Graph view and batch adjustment (R10), study-session screens with stepping back in the show step (R12–R15), pass chance per line in the repertoire (R26), Repeating without hints and with corrections (R21–R22), opening suggestion (R19) | `frontend/src/components/` pages for Learning, lessons, review and repertoire; `frontend/src/lib/` | W2 endpoints | Browser checks at wide and phone widths of the graph, a full study cycle and a review with corrections; `npm test` and `npm run build` pass |
| W4 | Grading | Grading for lines that start part-way (R20) and the mistake limit that ends a review | Grading functions in `backend/ml_engine.py` and `ml/tempo_ml/simulator/grading.py`; the [Session Grading record](../topics/session-grading/session-grading.md) | R20 | The rule is decided by the team, written in the Session Grading record, and implemented in the app and the simulator with test vectors. **Started ahead of the team's confirmation** by the owner on 2026-12-09 ("go ahead, start with step 1"): the rule is accepted in [section 11](../topics/session-grading/session-grading.md#11-accepted-revision-repeating-without-hints-2026-12-09-not-implemented), not implemented when started; the backend's grading and pass chance and the simulator's landed on 2026-12-09 with `TARGET_PASS` kept at 0.9, and the review flow and the Repeating screen (R21, R22) the same day; part-way lines are built in the app since 2026-12-15 (`9fae912`), not in the simulator, and retraining is excluded |
| W5 | Simulator | Daily review load for different caps (R5) and the study schedule (R14), on synthetic players | An experiment under `ml/experiments/` | R5, R12–R14, R17 | An experiment record states the review load per cap with its scope; the team chooses `BATCH_CAP` |
| W6 | ML | Whether study results should set a line's starting stability and difficulty instead of its first review (option 3, against R17) | An investigation under `ml/experiments/` | R16 data, from simulated players first | A verdict recorded with its scope; R17 changes only if the team accepts it |
| W7 | Documentation | Records and pages in step with what lands | Records named in section 1 and the seven Learning topic records (`docs/topics/learning-*/learning-*.md`); the Learning pages; the Repeating proposal page, until it becomes a topic page | Each landing | Every landing updates its record, the page that explains it and the worklog, as the kit's [record-first rule](../../.docs-kit/rules/documentation.md#record-first-page-on-request) requires |

`backend/ml_engine.py` is shared: W4 owns its grading functions
(`mistake_limit`, `time_band`, `grade_details`, `grade_session`), W2 owns the
rest. Coordinate edits to it under the
[parallel work rules](../../.docs-kit/rules/engineering/delivery.md#parallel-work).

## 4. Settings

The settings and their starting values (`BATCH_CAP`,
`MAIN_BRANCH_THRESHOLD`, `MAX_OPENINGS_IN_STUDY`, `STUDY_SESSIONS`,
`STUDY_WINDOW_DAYS`, `FAILS_TO_RESTUDY`) live in
[Starting more, section 7](../topics/learning-more/learning-more.md#7-starting-values).

## 5. Not agreed yet

- `MAIN_LINE`: decided on 2026-12-09 ("Book, then masters"); the rule is in
  [Batching, section 5](../topics/learning-redesign/learning-redesign.md#5-main-line)
  and the per-opening list in its evidence folder. The rebuilt catalog names
  a "Main Line" in 18 of its 72 families (the 29 of 82 written here before
  was the catalog before the 2026-12-08 rebuild); since 2026-12-23 it is 19 of 101.
- Filling a batch: when the next candidate would take the batch over
  `BATCH_CAP`, the suggestion stops (suggested) or skips to a smaller
  candidate further down.
- R10 for openings with hundreds of lines: how the tree stays readable (for
  example by collapsing branches and zooming into one); not designed yet.
- W1: whether bullet games are left out of the counts (suggested, not decided).
- Sibling order in the default walk (R8): settled. The owner reversed the
  2026-12-09 choice "Most-played first" on 2026-12-16; siblings now follow
  catalog order, the lowest `line_id` first
  ([Batching, section 6](../topics/learning-redesign/learning-redesign.md#6-batch-order-default-depth-first)).
- Boards (R2, decided 2026-12-09 as "the board"; joining branches decided
  the same day, "Teach the joining branch",
  [Batching, section 3](../topics/learning-redesign/learning-redesign.md#3-rules-every-batch-follows)):
  boards shared between two openings are not covered; W1 counts by move
  order, so how reach treats a board reached by two move orders is open; how
  a joining branch, which is not a catalog line, is stored, shown on the tree
  and reviewed is open (W2, W3).
- R7: when several catalog lines pass through a candidate, which one's own
  move the walk keeps; the worked examples take the first in walk order
  ([Batching, section 6](../topics/learning-redesign/learning-redesign.md#6-batch-order-default-depth-first)).
- First Repeating review after a batch has finished studying: when it is
  due (see step 4 of section 1).
- Repeating (2026-12-14): an opening's calendar dates as the earliest of its
  lines (R29); whether "Learn this line again" stays after a failed review;
  whether a forced relearn keeps the line's memory state; what the calendar
  shows for a line under "To relearn"
  ([A line you keep forgetting, section 6](../topics/repeating-relearn/repeating-relearn.md#6-decisions-and-open-items);
  [The calendar, section 6](../topics/repeating-calendar/repeating-calendar.md#6-open-items)).
- Repertoire card thumbnail (R26): 13 of 72 families (16 of 101 since 2026-12-23) share no first move
  among their learnable lines, for example the English Opening; what the
  start-board thumbnail shows for them is open.
- R26: the "Review" action on one line chosen by the player meets the
  settled rule that the app chooses the line, held for the owner in the
  [App & Practice record](../topics/app-practice/app-practice.md#unresolved-repeating-behavior).
- Side in storage (R24, R25, W2): answered on 2026-12-07. The owner chose
  "option B use family side only", so R24 and R25 step 2 are dropped (see
  [2.4](#24-side)) and decision 4 of the Catalog & Data record stays.
- The research the design leans on (retrieval practice, fading guidance,
  successive relearning) is cited in the
  [Learning overview, section 4](../topics/learning-why/learning-why.md#4-research-basis);
  nothing in this plan has been measured on players.

## 6. Completion

The redesign is complete when W1–W5 and W7 have landed, the app runs the full
cycle (batch, three study sessions, Repeating with corrections and restudy)
from the family side, and the records describe the
implemented behaviour. W6 may finish later. Then this plan is deleted, with
approval, and its lasting content stays in the records.
