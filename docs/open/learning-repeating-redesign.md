# Plan: Learning in batches and Repeating by line

**Status: waiting for team confirmation. Do not start any workstream below.**

Exception: on 2026-12-09 the owner started W4, the grading work, ahead of
the confirmation (see its row in section 3).

This plan holds the implementation work for a redesign of Learning and
Repeating. The design was agreed in a chat discussion on 2026-11-30 between
Bogdan and an agent. Bogdan chose its status in his words: "Proposal pending
team confirmation". It is not an accepted requirement. Until the team confirms
it in words, the settled rules in
[project context, sections 4 and 9](../PROJECT_CONTEXT.md#4-the-two-modes)
and the current behaviour in the
[App & Practice record](../topics/app-practice/app-practice.md) stay in force.

The design is explained for people on proposal pages: the Learning group,
which starts at [How does Learning mode work?](../topics/learning-why/index.md)
(`learning-why.html`) and includes [Batching](../topics/learning-redesign/index.md)
(`learning-redesign.html`), and
[Repeating: proposed redesign](../topics/repeating-redesign/index.md)
(`repeating-redesign.html`). This plan restates the design as requirements so
that an agent can build from it without the chat.

## 1. When the team confirms

Do these in order, before any workstream starts:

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

- R1. Learning teaches a **batch**: a set of catalog lines of one opening
  family, studied together. Batches exist only in Learning.
- R2. **Rule 1, one own move per position.** In a batch, and in everything the
  player has learned from that opening and side, every position where it is
  the player's turn has exactly one own move. Choosing one greys out its
  sibling own moves and every line below them.
- R3. **Rule 2, any number of opponent moves.** At a position where it is the
  opponent's turn, a batch may cover any number of opponent moves.
- R4. **Rule 3, no gaps.** A line can be added only when all moves before its
  new part are learned or in the same batch.
- R5. **Recommended size.** A suggested batch adds about `BATCH_CAP` new own
  moves. Opponent moves and own moves already learned do not count. Starting
  value 15 (tunable; agreed with Bogdan on 2026-12-01 as one value instead of
  the range 12–15). The player may go over it: the counter turns to a warning
  colour and the app warns once that a bigger batch brings more reviews, but
  never blocks (agreed with Bogdan on 2026-12-07: "keep it a warning").
- R6. **Reach.** reach(p) is the product of share(m) over the opponent moves m
  on the way from the opening's start to position p. share(m) is the fraction
  of games at m's position in which m is played (data from W1).
- R7. **Candidate.** An opponent move not yet covered, at a position the player
  has learned or has in the batch. Its cost is the number of new own moves
  needed to the end of its catalog line, following the player's chosen own
  moves and, where none is chosen, the own move of the catalog line the
  candidate belongs to (the most popular own move under the R8 option).
- R8. **Batch order.** Agreed with Bogdan on 2026-12-07: "start with the main
  line and basic depth first search, to keep it simple for now, leave the
  popularity version as an option for the user".
  - **Default, depth first.** The suggested batch 1 is the opening's main line
    (`MAIN_LINE`, open in section 5), to the end of its catalog line; a main
    line longer than `BATCH_CAP` is split over batches. Then candidates are
    taken in the order of a pre-order depth-first walk of the opening's tree
    from the main line: after a branch is finished, the walk goes back to the
    nearest opponent turn with an uncovered move. Children of one position are
    walked with the main line's move first, then in catalog order. Needs no
    game counts.
  - **Option, by popularity.** A player setting, off by default. Stage 1 as
    above. Stage 2: candidates inside the main branch (the subtree of the main
    line's first opponent move), highest reach (R6) first, until every
    remaining candidate there has reach below `MAIN_BRANCH_THRESHOLD`
    (starting value 5%, tunable). Stage 3: all candidates by reach. Needs W1.
  - In both orders every batch, batch 1 included, is filled in order up to
    about `BATCH_CAP` new own moves; when the next candidate would go over, the
    suggestion stops there (section 5).
- R9. **Adjusting.** The app prepares the next batch of an opening and side
  only when the player asks for it ("Learn a new batch" on the opening's
  page); only then is it shown on the opening's graph. The Repertoire screen
  suggests no new batch (agreed with Bogdan on 2026-12-07).
  The player may swap an own move, add or drop opponent moves and stop, always
  within R2–R4; going over the size of R5 brings a warning only. This holds for every batch, batch 1 included: starting with
  the main line is the app's suggestion, not a requirement (agreed with
  Bogdan on 2026-12-01: "starting with the main line should be a
  suggestion"). The app never prompts the player to learn.
- R10. **Graph view.** Inside an opening, Learning and the repertoire show
  the opening from the player's side as a tree in the style of the Your
  repertoire mockup (Figure 3 of `learning-repertoire.html`): the shared start
  on the left, branches to the right, learned lines coloured with their pass
  chance and the rest grey. The prepared batch appears on it only after
  "Learn a new batch", and the player adjusts the batch there. The fuller
  drawing on `learning-opening-tree.html`, with who chooses at each split, is
  an explanation, not the screen (agreed with Bogdan on 2026-12-07; a
  block-shaped branch map proposed the same day was not taken).
- R11. **Suggestions, not gates.** Agreed with Bogdan on 2026-12-07: these
  "should be all suggestions to the user, we shouldn't prohibit anything like
  that in the app". Each one shows a warning with the cost and two choices
  (follow the suggestion, or go ahead anyway); none blocks.
  - Per opening and side, start the next batch after the current batch has
    finished studying (R14).
  - Keep at most `MAX_OPENINGS_IN_STUDY` openings (starting value 3, tunable)
    with a batch in study; openings whose learned lines are all in Repeating
    do not count.
  - While an opening and side has an overdue line, do those reviews before
    its next batch; other openings are not affected.

### 2.2 Study sessions (Learning)

- R12. **Session 1:** show (arrows on each new move, starting where the line
  leaves what is known, with the branch point named; in this step the player
  can step back and forward through the moves already shown, to look at them
  again, and return to where they stopped without replaying anything; looking
  back is not graded; agreed with Bogdan on 2026-12-07), then fading help (no
  arrow; it appears after a wrong move or on request), then recall without
  help (the app plays the opponent and brings up every line; a missed line
  returns later in the session). Done when every line of the batch has been
  played correctly once without help.
- R13. **Sessions 2 and 3:** recall without help only; after a mistake the
  right move is shown and the line returns later. Done as in R12.
- R14. **Schedule.** `STUDY_SESSIONS` sessions (starting value 3) on different
  days within `STUDY_WINDOW_DAYS` (starting value 4, session 1 is day 0).
  Extra practice is allowed and saved, but at most one session per day counts.
  After a pause, completed sessions still count and the remaining ones get a
  new window from the day the player returns. When the last session is done,
  the batch has finished studying and its lines enter Repeating.
- R15. **Line order in a session.** The first line starts from move 1; each
  next line starts from the last position it shares with a line already
  played in that session. In the show step a line starts where it leaves what
  is known.
- R16. **Saving.** Every study attempt is saved to the practice record, with
  its batch, session number and phase.
- R17. **Memory state (option 1).** Study does not feed FSRS. A line's first
  Repeating review sets its starting stability and difficulty.

### 2.3 Repeating

- R18. Each learned line (per side) is reviewed individually, with its own
  FSRS state and due date, using the decided
  [per-move recall model](../topics/move-recall/move-recall.md).
- R19. **Order.** The planner picks the due lines, as it does today; the app
  shows them by opening, the opening with the most due lines first, and inside
  it the most urgent lines first (lowest pass chance). The player
  may review any opening at any time, stop or switch. Reviews of lines not yet
  due follow the usual FSRS rules.
- R20. **Line order in a review session.** As R15. Shared moves played
  correctly in the line before count as recalled for the next line. Grading
  of such part-way lines (limit from the whole line, clean prefix only, time
  from the new moves) was accepted by the owner on 2026-12-09:
  [Session Grading record, section 11.5](../topics/session-grading/session-grading.md#115-part-way-lines-in-a-review-session).
- R21. **No hints.** A wrong move is taken back and the player tries again; no
  arrow and no revealed move during the review. This replaces the app's
  current four review hints. Accepted by the owner on 2026-12-09 with one
  unaided retry per move, Again on a second miss or on an "I don't remember"
  button, and an immediate end over the mistake limit
  ([Session Grading record, section 11.2](../topics/session-grading/session-grading.md#112-review-behaviour)).
- R22. **Corrections after the review.** After a review ends, the moves the
  player missed are shown with the right move; after a review that ended
  early, the untested rest of the line follows (owner, 2026-12-09).
- R23. **Forgotten line.** A failed review (Again) brings the line back as
  FSRS schedules. `FAILS_TO_RESTUDY` failed reviews in a row (starting value 2)
  send the line to one study session like session 1 of a batch (show, fading
  help, then recall without help, as R12), after which it returns to
  Repeating.

### 2.4 Side

- R24. Dropped on 2026-12-07 (owner: "option B use family side only"). An
  opening is always learned from its family's side; there is no side choice
  and no second repertoire for the other side. The proposal was: the player
  chooses a side when starting an opening, the family side preselected, and
  the other side is a separate repertoire with separate learned lines and
  schedules.
- R25. The batch builder and the graph ("your move", "opponent's move") take
  the family side. `player_lines` keeps one schedule per (player, line), as
  decision 4 of the [Catalog & Data record](../topics/catalog-data/catalog-data.md#4-progress-stays-per-line)
  says, and does not store a side. Step 2 of the earlier proposal (the side
  choice and separate repertoires in the interface) is dropped with R24.

### 2.5 Repertoire

- R26. **Lines and pass chance.** The Repertoire screen shows, per opening
  and side, what the player has learned, what needs reviewing and what needs
  relearning; it suggests nothing new. Inside an opening every learned line is
  listed with its predicted pass chance today: the probability, from the
  per-move recall model of R18, that the player plays the whole line
  correctly now. Lines in study or not started show none. Each opening card
  on the Repertoire screen has a "Show lines" button that opens this view. The lines are shown
  on the opening's tree (a list on narrow screens), each with its pass
  chance; tapping a line opens a small menu with two actions, "Relearn" (R27)
  and "Review" (a normal review of that line). The repertoire never shows a
  line's moves, so it cannot give the answers away. The Repertoire
  screen offers reviews per opening ("Review opening"), which reviews every
  due line of it (agreed with Bogdan on 2026-12-07).
- R27. **Relearn.** Every learned line has a "Relearn" action in its menu: one short
  session like session 1 of a batch (show, fading help, recall without help,
  R12). A relearn the player starts is not recorded: it is not a review, does
  not feed FSRS and does not change the line's due date (agreed with Bogdan
  on 2026-12-07: "telemetry won't be used"). A line failed twice in a row
  (R23) is listed under "To relearn" and gets the same session.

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
| W4 | Grading | Grading for lines that start part-way (R20) and the mistake limit that ends a review | Grading functions in `backend/ml_engine.py` and `ml/tempo_ml/simulator/grading.py`; the [Session Grading record](../topics/session-grading/session-grading.md) | R20 | The rule is decided by the team, written in the Session Grading record, and implemented in the app and the simulator with test vectors. **Started ahead of the team's confirmation** by the owner on 2026-12-09 ("go ahead, start with step 1"): the rule is accepted in [section 11](../topics/session-grading/session-grading.md#11-accepted-revision-repeating-without-hints-2026-12-09-not-implemented), not implemented when started; the backend's grading and pass chance and the simulator's landed on 2026-12-09 with `TARGET_PASS` kept at 0.9, and the review flow and the Repeating screen (R21, R22) the same day; part-way lines wait for the review sessions of W2, and retraining is excluded |
| W5 | Simulator | Daily review load for different caps (R5) and the study schedule (R14), on synthetic players | An experiment under `ml/experiments/` | R5, R12–R14, R17 | An experiment record states the review load per cap with its scope; the team chooses `BATCH_CAP` |
| W6 | ML | Whether study results should set a line's starting stability and difficulty instead of its first review (option 3, against R17) | An investigation under `ml/experiments/` | R16 data, from simulated players first | A verdict recorded with its scope; R17 changes only if the team accepts it |
| W7 | Documentation | Records and pages in step with what lands | Records named in section 1; the two proposal pages, until they become topic pages | Each landing | Every landing updates its record, the page that explains it and the worklog, as the kit's [record-first rule](../../.docs-kit/rules/documentation.md#record-first-page-on-request) requires |

`backend/ml_engine.py` is shared: W4 owns its grading functions
(`mistake_limit`, `time_band`, `grade_details`, `grade_session`), W2 owns the
rest. Coordinate edits to it under the
[parallel work rules](../../.docs-kit/rules/engineering/delivery.md#parallel-work).

## 4. Settings

| Setting | Starting value | Where it is used |
|---|---|---|
| `BATCH_CAP` | 15 new own moves, recommended | R5, R8 |
| `MAIN_BRANCH_THRESHOLD` | 5% reach, popularity option only | R8 |
| `MAX_OPENINGS_IN_STUDY` | 3, suggested | R11 |
| `STUDY_SESSIONS` | 3 | R14 |
| `STUDY_WINDOW_DAYS` | 4 | R14 |
| `FAILS_TO_RESTUDY` | 2 in a row | R23 |

All are starting values to tune after testing, not measured choices.

## 5. Not agreed yet

- `MAIN_LINE`: which line is each opening's main line. The catalog names a
  main line in 29 of its 82 families; the others need one marked, for example
  from the master-game counts of the catalog rebuild analysis.
- Filling a batch: when the next candidate would take the batch over
  `BATCH_CAP`, the suggestion stops (suggested) or skips to a smaller
  candidate further down.
- R10 for openings with hundreds of lines: how the tree stays readable (for
  example by collapsing branches and zooming into one); not designed yet.
- W1: whether bullet games are left out of the counts (suggested, not decided).
- Side in storage (R24, R25, W2): answered on 2026-12-07. The owner chose
  "option B use family side only", so R24 and R25 step 2 are dropped (see
  [2.4](#24-side)) and decision 4 of the Catalog & Data record stays.
- The research the design leans on (retrieval practice, fading guidance,
  successive relearning) is cited on the Learning proposal page; nothing in
  this plan has been measured on players.

## 6. Completion

The redesign is complete when W1–W5 and W7 have landed, the app runs the full
cycle (batch, three study sessions, Repeating with corrections and restudy)
from the family side, and the records describe the
implemented behaviour. W6 may finish later. Then this plan is deleted, with
approval, and its lasting content stays in the records.
