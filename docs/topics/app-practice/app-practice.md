# App & Practice

## Current Learning and Review flow

Local review prototype (2026-11-26, not yet accepted): during guided Learning,
the player can play an alternative catalog move on the board when another
learnable line in the same family shares the preceding sequence. The browser
opens a matching line at that position and submits the move to that session;
the opponent's reply still follows the selected line. At a choice, dots mark pieces with catalog moves. Selecting or picking up one of
those pieces shows arrows and translucent pieces at its destinations. Other source
dots stay visible so the player can switch pieces before playing a move.
A white/black bar beside the Learning and Review boards estimates the position locally using
a two-ply search, material and piece placement. Positive scores favor White.
The player chooses a variation by dragging a piece or tapping its start and end squares. The prototype
awaits team feedback before adoption.

The React application in `frontend/` uses the Python HTTP API in `backend/web.py`. It loads the SQLite opening catalog and browser player's repertoire, starts Learning and Repeating sessions, submits moves, and shows the saved schedule and review history. This describes source at `788e06039dd2869b23261dd80ea8fc49367ab33c`, inspected on 2026-11-15; it does not settle product choices left open in [project context](../../PROJECT_CONTEXT.md).

Since 2026-12-15 (`9fae912`, `77bf766`) Learning works in batches with three study sessions, and Repeating reviews go by opening; the [Learning overview](../learning-why/learning-why.md#1-status) and the [Repeating overview](../repeating-redesign/repeating-redesign.md#5-what-is-built) hold that behaviour and its status. The flow, screen and HTTP sections below were not rewritten for it: they do not list the study, batch, relearn and opening-review endpoints.

The browser currently lets the player choose a review line, which conflicts with the settled Repeating contract; [unresolved Repeating behavior](#unresolved-repeating-behavior) records the difference and the decision needed. Since 2026-12-09 a review shows no hints: a wrong move gets one unaided retry, and the missed moves are shown after the review ([Session Grading record, section 11]([Session Grading record, section 4.1](../session-grading/session-grading.md#41-review-behaviour)).

## Scope and ownership

Zeel owns the React frontend. This merged record owns the app journey, browser screens and inputs, HTTP practice contract, local identity/progress and display semantics. Backend components and scheduling mechanism belong to [System Architecture](../system-architecture/system-architecture.md); catalog/store/schema/provenance belong to [Catalog & Data](../catalog-data/catalog-data.md); offline fitting belongs to [FSRS training](../fsrs-training/fsrs-training.md). Setup and run commands belong to [project context](../../PROJECT_CONTEXT.md#build-and-review). Remaining acceptance and the Repeating decision are routed through the [product backlog](../../open/product-backlog.md).

## End-to-end flow

1. The local backend reads its configured catalog and weights. The browser
   fetches catalog/repertoire for its demo UUID; opening family and learnable
   line rules come from [Catalog & Data](../catalog-data/catalog-data.md).
2. Since 2026-12-15 lines are learned in batches: a line joins the repertoire
   when its batch's third study session is finished
   ([Learning overview](../learning-why/learning-why.md#3-the-loop)). The rest
   of this step describes the older single-line lesson, whose code remains.
   The player chooses a Learning line. Correct move responses advance the
   board; unfinished successful positions are saved locally. First completion
   adds it to the shared repertoire with its first test due at 04:00 on the
   player's next local day; the browser sends its time zone when the lesson
   starts. A player can also select the line for an early graded review, which updates its memory and schedule. Practice without hints leaves the schedule alone. The [first review timing record](../../open/first-review-timing.md#implemented-in-the-app)
   holds the rule, its reasons and the deferred simulator follow-up.
3. Normal Start review opens the opening with the most due lines and plays its
   due lines one after another, lowest pass chance first ([Review sessions](../repeating-session/repeating-session.md)); the saved attempts and final
   grade feed the same shared SQLite history and schedule. Direct-line review
   remains an implemented deviation, as recorded below; revealed moves were
   removed on 2026-12-09.
4. Repertoire/schedule screens fetch the resulting saved dates and recall
   snapshots. [System Architecture](../system-architecture/system-architecture.md#review-scheduling)
   owns selection, timing, grading and FSRS; its
   [presentation demo](../system-architecture/system-architecture.md#presentation-demo)
   drives that controller flow with simulated timing, independently of the
   browser. Offline generation/fitting is a separate pipeline, not a web action.

## Screens and practice

The implemented hash routes are `#/home` (also the empty/unknown-route fallback),
`#/learn`, `#/family/<encoded family name>`, `#/lesson`, `#/review`,
`#/repertoire`, `#/repertoire/<encoded family name>` and `#/settings` (the
account and password reset routes are listed with accounts). `App.readRoute` decodes the family argument;
there is no URL-addressable session identifier. Opening `#/lesson` after a
page reload shows Learning when no in-memory browser session exists. Hash
navigation updates the document title and scrolls to the top.

Line lengths and progress on every screen count **moves**: the player's own
moves from the side they play, not half-moves. A 7-half-move line is 4 moves
as White and 3 as Black (every half-move with Both). `playerMovesIn`,
`playerMoveCount` and `progressMoves` in `frontend/src/lib/catalog.ts` hold the
rule; the API and saved lesson progress still store half-move indices
(`total_plies`, `ply`).

- **Dashboard:** due-review actions, unfinished lessons, and a selectable 30-day schedule with overdue lines grouped into today. It displays saved due dates; it does not simulate future reviews or refitting.
- **Learning:** search by family, variation or ECO code; filter White, Black or all families; open a family to select a learnable variation. Family previews use a shortest catalog line. Only lines the catalog marks `learnable` can start Learning, 16 of them with lines below them; [opening catalog structure](../catalog-data/catalog-data.md) owns that rule and distinguishing labels for same-name lines.
- **Lesson:** the browser automatically uses the family's side. Learning shows an arrow and move notation, accepts click, keyboard and drag interactions, offers promotion pieces, and shows the opponent's reply together with a correct move. Wrong moves leave the position unchanged. Completion marks the line learned and refreshes repertoire data. Related variations are ranked by shared opening plies, then length; the next suggestion is the first unlearned line in that order.
- **Extended lines** (since 2026-12-22): a line the catalog rebuild extended ([rule CR13](../../open/catalog-rebuild.md#36-extend-short-lines-hybrid-rule)) carries the tag "Extended +N moves" ("Extended +1 move"), where N counts the player's own moves that were added. A project member chose the wording. It shows after the line's name in the opening page's tree (not at 640 px or narrower, where most tags were cut off; tapping the line shows it in the panel) and suggested batch, in the selected line's panel, in the lesson header and its list of variations, and in the study session header. An opening card counts them, "23 extended lines", over the lines the type filter leaves, and shows nothing when there are none. The reason shows on hover: "The named line was short. We added the most-played moves from real games.", and "One original move also changed." where the opponent's last stored move was replaced. In the selected line's panel and the two headers a tap, click or Enter on the tag also opens it. Repeating, Repertoire and relearn sessions do not show the tag: a review hides which line it is. `ExtendedTag` in `frontend/src/components/common.tsx` draws it and `frontend/src/lib/extension.ts` holds the wording; the numbers come from the [catalog](../catalog-data/catalog-data.md#opening_lines-12-fields). On a phone the tag follows the name in the tree, so for most lines it needs a sideways scroll there; the selected line's panel shows it in full.
- **Repeating:** the main Start review action opens the opening with the most due lines and plays its due lines, lowest pass chance first ([Review sessions](../repeating-session/repeating-session.md)). The browser selects its family's side automatically. Per-line Review and Practise actions also start a chosen repertoire line, including a first review before it is due. Since 2026-12-09 the review shows no hint ([Session Grading record, section 11.2](../session-grading/session-grading.md#41-review-behaviour)): a wrong move shakes the board, is taken back and leaves one more unaided try ("Not this move. One more try."); illegal moves are ignored. A second wrong attempt on the same move, the I don't remember button beside the board, or a mistake over the line's limit ends the review at once as Again. The result card then shows the grade, its reason, each missed move with the right move and, after an early end, the untested rest of the line. Its Play it again as practice action replays the same review as practice ([replays](#review-replays-and-leaving)); after an Again it also offers Learn this line again. The Repeating page's introduction states this rule.
- **Repertoire:** since 2026-11-17, a grid of the opening families the player has started (a learned line or an unfinished local lesson), in the Learning page's card style: the family's preview board, lines learned out of the family's learnable lines, the weakest current chance to pass, and due, in-progress or next-test chips. Tabs filter families (all, with a due line, all learned lines fresh, with a lesson in progress); search covers family, line names and ECO; side chips filter White or Black. Families with due lines come first, then the soonest next review. Opening a family (`#/repertoire/<encoded family name>`) shows a page laid out like the Learning family page: its line list puts learned lines first (most urgent first, each with its pass-chance bar, "% chance to pass now" and due chip), then lessons in progress, then the family's other lines. The selected item's panel shows, for a learned line, the memory status, Review now or Practise early, Learn again, board, moves, learned/last/next review dates, memory strength and review history; for a lesson, its progress with Continue and Start over; for any other line, Start learning.
- **Settings:** nine themes and six recoloured Lichess piece sets, with credits. Desktop navigation has a Settings control; mobile navigation includes Settings directly. The current shell has no mobile drawer.

The backend still accepts White, Black or Both sessions. The browser exposes no side choice: `App.startLearning` and `App.startReview` use `family_side`. This UI choice is implemented behavior, not a newly settled product rule.

## Identity and persistence

Since `4754804` a player can also create an account and sign in; `backend/web.py:99–107` makes a signed-in player always act as their account. A guest request uses the browser's `player_id` instead, and a guest ID that belongs to a registered account is refused with 401. This section describes the guest identity; accounts are not otherwise covered by this record yet.

`frontend/src/lib/practiceApi.ts` creates a UUID in browser `localStorage` under `tempo-player` and sends it as `player_id` on every POST. This is a local demo identity, not authentication or an account system. Clearing it selects a new player identity; it does not delete the old player's SQLite records.

SQLite owns learned lines, move attempts, completed reviews and schedules. `tempo-lesson-progress` stores unfinished Learning positions in this browser; resuming opens a new backend session with `resume_at`. The backend validates that the position is inside the line and belongs to the selected side. Active sessions remain in backend memory: one per player per app process. Starting another session replaces the previous one; restarting the backend loses active sessions. Leaving a review through ordinary navigation does not complete or grade it.

`tempo-appearance` stores theme and piece choices; `tempo-learning-side` stores the Learning family filter. Local preferences and unfinished lessons do not synchronize across browsers. The browser stores no password; accounts, their passwords and session cookies are handled by the server (`backend/auth.py`, `backend/web.py`).

### Saved lessons and interrupted sessions

`LessonPage.submit` saves a Learning position only after a correct,
non-final server response. It stores `{ply, total, side, at, withoutHints}` by
line ID, where `at` is browser time (`frontend/src/lib/progress.ts:5`,
`LessonPage.tsx:97–99`). Starting a lesson and making only wrong attempts
does not create a save. Completion clears the save; Start over clears it
before opening the new session. Re-learning a previously learned line does
not reset its existing schedule or first learned date.

`App.startLearning` resumes only when the saved side matches the current
family side; a lesson saved without hints resumes without hints
(`App.tsx:122–123`). The controller requires a nonzero saved index to be inside the
line and on the selected player's turn (any ply for Both). This validates
an index, not a replay of prior browser attempts. The new session's timer
starts afresh; the old attempts stay attached to their original session.
An invalid nonzero resume request opens/replaces the active session before
validation fails. The browser clears the save and shows “starts again”, but
its catch branch does not send a second start request or open the lesson;
the next explicit start begins from scratch.

The progress cache catches JSON parse failures and storage-write failures,
but does not validate saved object shapes. It keeps progress in memory when
a write fails. The player ID storage calls have no such fallback. Saved
lessons and preferences are keyed per browser origin, not per player ID;
replacing only `tempo-player` leaves them in that browser. No storage-event
listener synchronizes open tabs. These are inspected code boundaries, not
tested corruption or multi-tab behavior.

Lesson Back clears the browser session reference and navigates away. For a
running Repeating review it first calls `review/abandon` and waits for the
answer; leaving the page in other ways (shell navigation, closing or
reloading the tab) sends the same request with `keepalive` and does not wait
([review replays and leaving](#review-replays-and-leaving)). A Learning
session left this way stays open in the backend until a later start replaces
it. Completion, an ended review and a left review delete the active backend
session; leaving Learning keeps any attempted-move events but creates no
completion or schedule update.
There is no endpoint to enumerate or recover active sessions, and no durable
review resume. Process restart loses them. Session and elapsed-time mechanics
are owned by [System Architecture](../system-architecture/system-architecture.md#session-and-transaction-boundaries).

A separate same-process return boundary follows from the inspected React
control flow: `App.tsx` retains only the initial start response, while
`LessonPage` keeps subsequent responses in its own local state. Shell
navigation unmounts that page without clearing App's starting response.
Browser Back or a hash return to `#/lesson` can therefore remount the old
starting/resumed board position and reset local mistake/hint state while the
backend is already farther through the line. A subsequent move can receive
a stale-index 400, or a closed-session 404 after completion. This is a
source-derived inference from `App.tsx`'s start callbacks/lesson branch and
`LessonPage.tsx`'s local state/submit handler, not an executed browser failure.
The explicit Lesson Back path clears the App session and is distinct from
shell/hash navigation. Correcting return synchronization is unfinished app
work; this documentation pass does not alter it.

## What one session saves

Checked against source at `54c6d0c` on 2026-11-25. All rows go to the
SQLite file through `backend/store.py`; `practice_events` and `player_lines`
are defined in its schema (`store.py:39–64`).

- **Review start.** Start review reads `suggested_family_id` from
  `/api/repertoire` and opens that opening with `/api/review/opening`
  (`PracticeController.start_review_opening`); neither this nor a chosen-line
  review writes a row. The older `/api/review` asks `MLController.suggest`,
  which picks the due line with the earliest due time (`MLEngine.select_line`)
  and writes one `line_suggested` row; the terminal demo and tests still use
  it, the browser does not (read on 2026-12-23 at `f353d09`).
- **Every attempt the server sees.** `PracticeController.submit_move`
  (`backend/practice_controller.py:203–246`) writes one `move_attempted` row per
  attempt, right or wrong, with mode, side, `move_index`, `is_correct` and the
  attempt's browser-measured `response_time_ms`. The
  [session grading record](../session-grading/session-grading.md) owns how that
  time is measured and used. An illegal move that the browser ignores reaches
  the server as nothing and writes nothing.
- **Completion, in the same transaction as the final attempt.** A Learning
  session that completes a line not yet in the repertoire inserts its
  `player_lines` row: `learned_at`, an empty FSRS card and `next_review_at` at
  04:00 on the player's next local day (`MLController.initialize_progress`,
  `ml_controller.py:26–40`; `first_review_due`, `ml_engine.py:32–43`). Learning
  a line that is already in the repertoire changes nothing in `player_lines`. A
  Repeating session grades the review from its attempts, updates the FSRS card,
  `last_reviewed_at` and `next_review_at` (`MLController.complete_review`,
  `ml_controller.py:42–63`). Both then write one `session_completed` row, with
  the grade for a review.
- **Early end of a review.** A second miss on one move, I don't remember or a
  mistake over the limit grades the review Again at once in the same way
  (`PracticeController._end_review`), with `MLController.complete_review`.
- **Practice replay.** A review replayed from the result screen writes its
  `move_attempted` rows and a `session_completed` row with `fsrs_rating` NULL,
  and changes no schedule. Review history and the count that picks a line's
  next move order skip rows without a grade.
- **Leaving a review.** `abandon_review` saves Again, updates the schedule and
  writes `session_completed` when a wrong attempt waits for its retry;
  otherwise, and for a practice replay, it writes nothing more.
- **Leaving Learning.** Rows already written stay. Nothing else is written: no
  `session_completed` row and no schedule change.

A worked example on the human page uses the learnable catalog line 2446,
“Italian Game: Giuoco Pianissimo, Normal” (C50, White family), whose moves are
`e2e4 e7e5 g1f3 b8c6 f1c4 g8f6 d2d3 f8c5`: 8 half-moves, 4 of them White's.
Played as White, the player's moves have `move_index` 0, 2, 4 and 6; each
correct move advances the index by two, because the session also plays
Black's reply. The line, its moves and its leaf status were read from
`backend/tempo_demo.sqlite` on 2026-11-25. Its example attempts are a
construction from the code, not a recorded session.

## Board input and feedback

`ChessBoard` draws the position reconstructed by `learning.positionAt` from
the server's prescribed `played_moves`; the browser does not optimistically
play an attempted move. The one exception, since `42a6810`, is the line's
final player move: when the attempt equals the line's move, `LessonPage.submit`
shows it while the server confirms it (`frontend/src/components/LessonPage.tsx:78–83`).
White is at the bottom except in Black sessions.
For Black, the server includes White's initial move automatically. Both-side
sessions start at zero and advance one ply; single-side sessions advance by
two, capped at the line end, including the opponent's reply.

- Click a piece of the side to move, then a destination square. Selecting
  another friendly piece changes the selection. Squares are labelled native
  buttons, so keyboard focus and Enter/Space can use the same click path;
  no arrow-key board-navigation system is implemented.
- Pointer dragging starts only for the current side's piece with the primary
  pointer button. Movement beyond 5 px becomes a drag, handled across the
  window; release off-board, on the source square, or pointer cancellation
  produces no attempt. A completed drag suppresses its following click.
- A pawn aimed at its promotion rank opens Queen/Rook/Bishop/Knight buttons
  before sending UCI with a suffix. Cancel clears that choice. Castling uses
  the king's from/to squares; reconstruction through `chess.js` moves the rook.
- Input is blocked while a request or promotion choice is pending, while the
  review's end screen is shown, and after completion.

Since `42a6810` the browser lists the legal moves of the shown position with
`chess.js` and ignores an illegal attempt without sending it
(`LessonPage.tsx:55–56,76`). A legal attempt goes to the server as coordinate
UCI, and the controller checks exact equality with the line's UCI string
(`practice_controller.py:209`); no chess engine judges whether the move is
good. A legal move from another line is therefore wrong: it records an
incorrect attempt, leaves the position unchanged, clears the selection and
shakes the board. In Learning the arrow does not prevent a wrong legal
attempt from being submitted.

A correct response that includes the opponent's reply shows the position
after that reply at once; the 450 ms Learning reply delay of the `c12eb50`
rebuild was removed in `41f1cb0`. In Repeating the backend holds the rule
(`PracticeController.submit_move`): it keeps each move's wrong attempts,
never names the expected move while the review runs, and ends the review on
a second wrong attempt at one move or when the review's mistakes exceed
`mistake_limit(M)`. The browser keeps only display state (the mistake count
and whether a retry is pending) and draws the corrections it receives at the
end. Learning without hints (“Practise without hints”) still reveals the move
after a mistake as an arrow and accepts only that move, with no limit.

## HTTP interface

`backend/web.py:30–69` owns dispatch and request validation; `frontend/src/lib/practiceApi.ts` owns browser requests and response types. All POSTs require a JSON object with a UUID `player_id`; the server normalizes it to hexadecimal. The body must contain 1 to 4,096 bytes. Additional required fields are listed below; unlisted request fields are ignored.

| Method and path | Additional fields | Result and owner |
|---|---|---|
| `GET /api/lines` | None; no player ID | Catalog metadata and `learnable`, without moves or player progress; `Store.list_lines` |
| `POST /api/catalog` | None | Every catalog line, moves, parent, family side, `learnable` and player `learned`; `Store.learning_catalog` |
| `POST /api/learning` | `line_id`, `side`; optional `resume_at` | New Learning session; `PracticeController.start_learning` |
| `POST /api/review` | None | Planner-selected session awaiting side, or `learn_first` / `none_due`; `start_repeating` |
| `POST /api/review/side` | `session_id`, `side` | Select White, Black or Both for a waiting review; `choose_review_side` |
| `POST /api/review/line` | `line_id` | Chosen learned-line review from family side; `start_review_line`; see the unresolved deviation below |
| `POST /api/review/abandon` | `session_id` | Leave a running review: `closed` with `fsrs_rating` Again when a wrong attempt waits for its retry, else `discarded` with no grade; a practice replay is always discarded; `abandon_review` |
| `POST /api/review/give-up` | `session_id` | "I don't remember": end the running review as Again with `ended` `gave_up`; the ended-review session response; `give_up_review` |
| `POST /api/review/replay` | `session_id` of the review that just ended | Start a practice replay of it, same move order and side; `practice` true; `replay_review` |
| `POST /api/move` | `session_id`, `move_index`, `move_uci` | Correctness and updated session. A Repeating response that ends the review (finished, second miss or over the limit) is the ended-review session response; `submit_move` |
| `POST /api/repertoire` | None | Server `now`, top-level `target_recall` (the 0.9 pass-chance target), `retry_chance` (since 2026-12-09), forgetting-curve `decay`, learned lines with dates, stability, current per-move recall, the line's `moves` `M`, `mistake_limit` `L(M)` and `pass_chance` `p_pass(R, M)`, and completed review history with each review's side; `repertoire` |

Session responses contain status, session and line IDs, name, mode, side, available sides, move index, total plies, played moves, a Learning-only `hint`, `practice` (true for a replay) and `route`: in Repeating, the name of the stored route whose move order the review plays, else null ([catalog rebuild, section 5](../../open/catalog-rebuild.md#5-proposed-schema-additions)); the review-complete card names it. The move index is zero-based across the full line.

The ended-review session response has status `complete`, played moves up to
where the review stopped, `fsrs_rating` (null for a practice replay),
`grading` (grade, `ended`, `moves`, `mistakes`, `limit`, `mean_ms`, `band`)
and `corrections`: `moves`, the move order played in UCI; `missed`, one
entry per missed move with `move_index`, `played` (its wrong attempts in UCI,
empty for a move given up on) and `expected`; and `ended_at`, the move index
the review stopped at, or null when it was finished. The untested rest is
`moves` after `ended_at`. This contract was chosen by the owner on 2026-12-09
([review replays and leaving](#review-replays-and-leaving)). The browser chooses a side after a planner response before opening the board. Both-side sessions advance one ply; single-side sessions include the opponent reply automatically.

The handler returns JSON errors: 400 for missing/invalid request fields and controller validation failures, 404 for unknown routes or missing lines and sessions. Browser requests use relative `/api/` paths. Vite development and preview proxy them to `http://127.0.0.1:8000`; the Python server can also serve built `frontend/dist`. There is no HTTPS termination in this local server. Accounts sign in through `backend/auth.py` with a session cookie.

### Validation and failure boundaries

The handler checks `Content-Type` parsed as `application/json`, a numeric
`Content-Length` in the stated range, valid JSON, an object body and a string
UUID. A signed-in request is identified by its session cookie. A guest
request has no such check: knowledge of a guest's player UUID selects that
guest's records. All route matches use `self.path`
exactly; a query string or trailing slash changes the route. Unknown API GETs
and unknown POSTs return `{"error": "Unknown API endpoint"}`. Non-API GETs
delegate to Python's static-file handler; its errors need not be JSON.

| Controller condition | Response class / source message |
|---|---|
| Missing required field, wrong callable argument type, malformed JSON/UUID or rejected size/content type | 400, caught `KeyError`, `TypeError` or `ValueError`; messages come from the exception |
| Unknown line | 404, `Unknown opening line` |
| Learning a heading (a line the catalog marks `learnable` 0) | 400, `This line is a heading; learn one of the lines below it instead` |
| Direct review outside this player's repertoire | 404, `This line is not in your repertoire` |
| Session absent, replaced, completed or ID belongs to another player | 404, `Unknown or closed practice session` |
| Side unavailable for line, or choosing side twice | 400, `This line cannot be played from the selected side` / `The review is not waiting for a side` |
| Wrong/stale move index or no side yet | 400, `The move does not belong to the current position` |
| Bad nonzero resume position | 400, `The saved position does not belong to this line and side` (or a caught type error before that check) |
| Leaving a session that is not a review, or giving up a review with no side yet | 400, `Only a running review can be left` / `Only a running review can be given up` |
| Replay of anything but this player's review that just ended | 404, `Only the review that just ended can be played again` |

Field presence is stronger than field-type validation: there is no common
schema requiring integer `line_id`/`move_index` or string UCI. SQLite binding,
Python comparisons and the named controller checks govern other malformed
values. UCI values unequal to the expected string can be counted wrong rather
than rejected. Exceptions outside the handler's listed classes are not mapped
to a documented JSON error. Unsupported HTTP methods retain the base handler's
behavior. These limitations follow source inspection, not exhaustive fuzzing.

`practiceRequest` requires a JSON response content type, surfaces the server's
`error` on unsuccessful JSON responses, and gives a backend-start message for
non-JSON responses. It has no automatic retry, timeout or response-shape
validation. Catalog and repertoire loading failures show a Retry banner;
session actions show a toast. Catalog retry also refreshes repertoire. Move
requests carry the current session ID and full-line move index, so replaying
an already advanced/final request is not idempotent. A lost response can leave
the browser behind committed server state; recovery was not exercised here.

## Memory displays and limits

The repertoire endpoint computes current recall and stability from the saved Py-FSRS card. Both are null before the first review. Recall uses the FSRS-6 forgetting curve with elapsed time in fractional days (`MLEngine.memory`), because Py-FSRS's `get_card_retrievability` counts whole days and showed 100% for the first 24 hours after every review; at whole days the two agree. The endpoint also returns the curve's `decay`, and the browser recomputes each line's recall from its stability and `last_reviewed_at` (`recallNow` in `frontend/src/lib/memory.ts`) whenever its one-minute clock ticks, then turns it into the line's pass chance with the line's `moves` and `mistake_limit` and the top-level `retry_chance` (`passChance`; since 2026-12-09 the formula of the [session grading record, section 11.7](../session-grading/session-grading.md#38-pass-chance-and-scheduling), before it the binomial tail of the [move recall record, section 3.3](../move-recall/move-recall.md#33-the-scheduler-targets-a-09-pass-chance)). Since 2026-12-07 rings, bars, "% chance to pass now", the due texts and "Chance to pass before" show that pass chance, not per-move recall, so a line is due when its shown chance reaches 90%. The browser uses scheduled `next_review_at` for due labels and calendar-day countdowns, presents UTC timestamps in the browser's local time zone, and refreshes repertoire data when memory screens open or sessions complete.

The UI calls the due-date countdown “days until forgetting.” Its implemented meaning is time until the scheduled review, not time until memory is lost. Do not claim that every due timestamp is the exact instant recall crosses the target: rounding to whole days and Py-FSRS's fuzzing also move due dates. The app sets both the learning and the relearning steps empty, so they play no part, and leaves fuzzing at the library's default, which is on ([FSRS memory record, section 6](../fsrs-memory/fsrs-memory.md#6-from-the-target-recall-to-a-due-date)).

The server returns `now`, but `App` uses `Date.now()` for due-state displays
and refreshes that browser clock every 60,000 ms. “Due” compares the exact due
timestamp; day labels compare local midnights. Pass-chance colors are at/above the
returned target (0.9), within 0.1 below it, or lower. Before first review, the ring
says `new`, the bar uses a full “not tested” style and stability is not measured;
none of those are an observed 100% recall value. Review history bars show
elapsed days between learning/reviews, not historical stability measurements.

`timeline` places all overdue lines and today's later reviews in day zero,
then shows 29 further bins and a later count. Dashboard's “rest of the week”
means the next six bins, not the remaining named calendar week. Review queue
shows all due lines, the next six future date groups and a remaining count.
The timeline adds fixed 86,400,000-ms days after local midnight; daylight-saving
transitions and browser/server clock differences were not tested and are not
guaranteed calendar-correct. Its copy equating due dates with exact target
crossings overstates what those saved dates establish. Scheduling and grades
are owned by [System Architecture](../system-architecture/system-architecture.md#review-scheduling).

## Unresolved Repeating behavior

**Question:** should Repeating retain the settled requirements in [project context](../../PROJECT_CONTEXT.md#9-the-earlier-prototype), or should the merged browser behavior become an explicitly revised contract?

Source first checked at `788e060` and rechecked at `54c6d0c` on 2026-11-25 shows two deviations:

- **Line selection:** `PracticeController.start_review_line` (`backend/practice_controller.py:88–106`) and `/api/review/line` allow a player to choose a learned line. The Review or Practise button on dashboard line cards (`MemCard`, `frontend/src/components/common.tsx:76`), the Review button on review-queue rows (`MemRow`, `common.tsx:87`), Review without hints on the family page (`FamilyPage.tsx:54`) and Review now or Practise early on the repertoire page (`RepertoirePage.tsx:216`) call this path. From 2026-11-17 to 2026-11-27 the browser ran Learning without hints instead when a line's first review was not due yet; since `e457481` that review starts too. A chosen-line review is graded and reschedules the line. Of the review starts, only `/api/review` records a planner suggestion through `MLController.suggest`, and the browser no longer calls it ([what one session saves](#what-one-session-saves)).
- **Hints (resolved; the code before 2026-12-09):** `PracticeController.submit_move` (`backend/practice_controller.py:243–246`) returned the expected move after a wrong Repeating attempt. `LessonPage` (`frontend/src/components/LessonPage.tsx:14,35,110–121`) drew it as an arrow after each of the first four mistakes in a review and ended the review at the fifth, as [board input and feedback](#board-input-and-feedback) described then. The settled contract says no hints and no arrows.

Options:

- Restore the settled contract: planner selection only for Repeating and retry feedback without revealing the move. Keep line choice and arrows in Learning.
- Explicitly revise the product contract to permit chosen-line reviews (the first version of this option also permitted up to four review hints, answered on 2026-12-09), documenting the effect on graded review telemetry.
- Keep strict planner-selected Repeating and design a separate optional guided practice flow, deciding whether its telemetry updates the same schedule.

Recommendation: restore the settled contract unless the user explicitly chooses revised behavior. No source change is made by this documentation pass. The implementation decision and any changed review acceptance checks wait on that answer; no inspected record explicitly supersedes the settled contract. The product to-do requesting direct Repeating access is also in conflict and must be resolved with it.

**Hints answered on 2026-12-09 and implemented the same day.** The owner accepted Repeating without hints: one unaided retry per move, Again on a second miss or on an "I don't remember" button, and the missed moves shown only after the review ([Session Grading record, section 4.1](../session-grading/session-grading.md#41-review-behaviour) and [section 7.11](../session-grading/session-grading.md#711-the-2026-12-09-revision-repeating-without-hints)). The review flow and the Repeating screen follow it since 2026-12-09; the hints bullet above describes the code before that. Line selection is not decided by it and stays open.

### Review replays and leaving

On 2026-12-09 the owner chose, in chat, the three points the Session Grading
record's handoff left open (section 11.10, deleted on 2026-12-09). Each was offered with an
alternative and the agent's recommendation; the owner chose the
recommendation each time:

- **Corrections contract.** "On every ending response": whichever response
  ends a review carries `corrections`, rather than a separate request after
  the end. The backend would otherwise have to keep the ended session.
- **What a replay is.** "From the result screen": only a replay started with
  Play it again on the result screen of the review that just ended is
  practice (`POST /api/review/replay`). Any other review is graded, also a
  second review of the line the same day. The alternative, any review of a
  line already graded that local day, was not chosen: with the 0.9 target an
  Again can come due again the same day, and that due review would then
  never be graded. Known weakness: the backend remembers only each player's
  last ended review in the app process, so a restart loses the replay.
- **Leaving.** "Keep abandon + add give-up": `POST /api/review/abandon`
  keeps its name and serves leaving (Again with a pending miss, discarded
  otherwise), and `POST /api/review/give-up` serves the I don't remember
  button. Known weakness, from section 6.8: leaving after a corrected miss
  discards the review, so a player can avoid a Hard grade by leaving.

## Structure

### Source-to-topic coverage

The bounded 2026-11-15 inventory reviewed all 23 files under `frontend/src`
at `788e060`, plus the frontend entry/configuration/test group and prototype
boundary. The table names functional coverage and filled documentation gaps;
it does not claim executed acceptance from rendered routes or from helper
test names. Backend coverage is in
[System Architecture](../system-architecture/system-architecture.md#source-to-topic-coverage).

| Reviewed files / symbols | Owning sections and newly filled gaps | Verification limit |
|---|---|---|
| `frontend/src/main.tsx`, `frontend/index.html`, `frontend/src/App.tsx`: `readRoute`, `startLearning`, `startReview`, `refreshRepertoire` | Screens, saved lessons, time displays: React StrictMode entry, hash fallback, family side, resume failure, clock and refresh behavior | Source only; no browser startup or routing check |
| `frontend/src/components/Shell.tsx` | Screens: fixed desktop navigation, mobile bottom navigation, due badge, Settings access; shell navigation does not close backend practice | Native focus/route rendering not run |
| `frontend/src/components/DashboardPage.tsx`, `ReviewPage.tsx`, `RepertoirePage.tsx` (all in `frontend/src/components/`) | Screens/memory: current due-date schedule, overdue grouping, six future queue groups, local unfinished lessons, filters and history-gap bars | No DB/HTTP/UI consistency or timezone check |
| `frontend/src/components/LearnPage.tsx`, `FamilyPage.tsx` | Screens: family/variation/ECO search, side filter storage, shortest-line preview, full-line family detail, selected repertoire review | Catalog data/rules separately audited by Catalog & Data |
| `frontend/src/components/LessonPage.tsx`: `submit`, `wrongMove`, `complete`, `relearn`, `attemptMove`; `frontend/src/components/ChessBoard.tsx` | Board/session: exact move attempts, 450-ms Learning reply, promotion/castling, click/keyboard/pointer boundaries, first/second mistake choices, completion refresh | No integrated interaction, accessibility or network-failure run |
| `frontend/src/components/common.tsx` | Memory: date formatting, line labels, rings/bars, target color bands, direct Review/Practise actions, polite toast | No rendered gauge or screen-reader check |
| `frontend/src/components/SettingsPage.tsx`, `frontend/src/lib/appearance.ts`, `frontend/src/assets/pieces.json` | Screens/design: nine themes, six bundled recolorable piece sets, credits, validated preference defaults, cached SVG data URIs | Asset keys/consumer mechanism inspected; no visual/individual SVG fidelity audit |
| `frontend/src/lib/practiceApi.ts`, `frontend/src/lib/app.ts`, `frontend/src/lib/progress.ts` | Identity, API, saved lessons: UUID requests, context/types, local cache, error and storage limitations | No storage corruption, multi-tab or HTTP request exercised |
| `frontend/src/lib/catalog.ts`, `frontend/src/lib/learning.ts`, `frontend/src/lib/memory.ts` | Screens/board/memory: learnable grouping, same-name distinguishing SAN, closest-line ordering, reconstructed chess positions, exact due vs local-day labels and fixed-day timeline | Inspected algorithm; no fresh numerical or DST execution |
| `frontend/src/styles.css` | Screens/design: theme variables, board/drag styling, focus-visible rules, responsive breakpoints and reduced-motion stylesheet | No fresh wide/narrow overflow or contrast review |
| `frontend/src/data/openings.ts`, `frontend/src/lib/variations.ts`; `frontend/tests/learning.test.mjs`, `variations.test.mjs`, `memory.test.mjs` (all in `frontend/tests/`) | Validation: three old sample openings/local White-only demo, historical continuation grouping; 12 helper tests cover sample/castling/retry, labels, due bands/timeline and current catalog ranking | Tests read, not run; old local demo/grouping is not the live backend lesson |
| `frontend/vite.config.ts`, `frontend/package.json`, `frontend/package-lock.json`, `frontend/tsconfig.json`, `frontend/.gitignore` | Structure/setup boundary: proxy/plugins, commands/dependencies, strict no-emit TypeScript, ignored build/install output | Config read; lock is dependency support, no dependency install or app build |
| `prototype/tempo.html` | Design source: standalone historical browser-local trainer with embedded catalog, weights and scheduling; not the current React/API entrypoint | Header/scheduling/storage boundary inspected; no full prototype behavior qualification |

The stack is React 19, TypeScript, Vite 8, Tailwind CSS 4, Lucide and `chess.js` 1.4.0. The lockfile owns exact dependency resolutions.

The app stylesheet imports DM Sans and Manrope from Google Fonts, with system
fallbacks; piece drawings are bundled JSON rendered as SVG data URIs.
At 860 px or below, the sidebar becomes five-item bottom navigation; session,
family/detail and appearance layouts collapse at 1,100 px. At 640 px,
additional detail/action layouts stack. A reduced-motion media rule disables
CSS animation/transitions, but source inspection alone does not establish
keyboard completeness, contrast, overflow or all motion behavior.

## Design source

The initial dashboard adapted the user-supplied `Tempo - Chess Learning.zip`, from Figma file `RuaZoTR5SPWuefaVP1TYHO`, Code Layer `2:3`, preserving its colors, typography and icon/card structure. The export's authentication photograph, browser password/account implementation and Figma-specific scripts were excluded. The later rebuild at `c12eb50` uses `prototype/tempo.html` as its design source and connects the screens to the backend. These historical sources do not establish current pixel-level fidelity to Figma.

The checked-in single-file prototype identifies its own browser-only
`tempo-prototype-v1` store, embedded fitted weights and scheduling code. Its
header's family count belongs to that prototype snapshot, not the current
catalog. The React entrypoint loads `src/App.tsx` through `src/main.tsx`;
the Python handler serves `frontend/dist`. Neither path loads the prototype.
Prototype-specific scheduling, calibration and local persistence therefore
do not establish current runtime behavior.

## Validation

The 2026-11-15 audit compared source at `788e060` with these records. Executed
checks were file inventories, focused source/record inspection, read-only
branch/status/source-identity checks, and record link/diff checks. It ran no
app tests, builds, servers or browser sessions. Runtime behavior and visual
rendering were not reverified. Failure-path implications above follow source
control flow, not executed malformed-input, storage or concurrency tests.

Historical checks remain in [the worklog](../../worklog.md):

- The 2026-11-11 installation was initially blocked by Windows Controlled Folder Access; after the user allowed Node, dependencies installed and the build passed. Dashboard/navigation review included desktop/mobile, Escape/focus behavior in the then-existing drawer, no observed overflow and no console errors. Those drawer checks do not describe the current shell.
- The 2026-11-12 sample Learning demo passed three tests and a build, with browser checks of a White-side Ruy López lesson, local bookmarks and keyboard use. Dashboard simplification and sizing checks also predate the current schedule/repertoire screens.
- The 2026-11-13 catalog integration on Node.js 26.13.1 passed four tests and a build. The then-current Learning list showed 1,889 learnable lines and distinguishing labels without observed console errors.
- The `c12eb50` rebuild entry records controller checks on a database copy, all three terminal-demo sides, 12 frontend tests, a build and browser checks at 1440 by 900 and 375 by 812. These covered Black-side Learning, review mistakes/Again, re-learning, saved-lesson resume, drag interaction and theme changes, with no observed console errors or horizontal overflow.
- The `5d6b81c` merge entry records `npm ci` with zero reported vulnerabilities, 12 tests and a successful build on Node.js 24.13.0. Backend, ML, documentation and browser checks were not rerun for the merge.

`npm test` selects the ten files that `frontend/package.json` lists, with 52 helper and sample tests (counted in the source on 2026-12-23, not run). The older variation tests exercise `lib/variations.ts`; the current lesson uses `closestLines` in `lib/catalog.ts`. That suite alone does not verify the HTTP interface, browser persistence or integrated review behavior.

## Human overview and figure sources

The human page `learning-and-repeating.html` (formerly `whole-flow.html`, with
no redirect) explains this record for a chess player; the source topic stays
`app-practice`. Since 2026-11-25 its chapters are:

| Chapter id | Teaches | Former anchors kept on it |
|---|---|---|
| `two-modes` | Learning and Repeating as the settled building blocks | `catalog`, `tempo-end-to-end-flow`, `prepare-the-catalog-and-weights` |
| `board-input` | How a played move is checked before it lands | (same id) |
| `open-difference` | Where the app differs from the settled Repeating rule | (new) |
| `learning-to-schedule` | What one session saves, from first move to schedule | `from-learning-to-the-next-review`, `present-and-inspect`, `run-inspect-and-explain-the-training-data`, `requests-and-memory` |
| `resume-and-identity` | How an unfinished lesson resumes | `storage-boundaries`, `lesson-resume` |

Run commands moved to [project context](../../PROJECT_CONTEXT.md#build-and-review);
HTTP, field and display details stay in this record. Architecture owns
components, deployment and schedule mechanics; Catalog & Data owns catalog
preparation and provenance; FSRS and grading have their own pages.

The page's diagrams, tables and slide faces are source-authored HTML and
inline SVG: the page source is their generator. Their inputs are this record's
sections named in each caption, the source files they cite at `54c6d0c`, and
the worked-example line 2446 from [what one session saves](#what-one-session-saves).

The three chess boards are generated. The page marks each one with
`<!-- board:NAME -->` and `<!-- /board -->`, and
[`board_figures.py`](board_figures.py) writes the inline SVG between the marks.
It also writes the twelve piece images that the boards place,
[wK](../../figures/chess-piece-wK.svg), [wQ](../../figures/chess-piece-wQ.svg), [wR](../../figures/chess-piece-wR.svg), [wB](../../figures/chess-piece-wB.svg), [wN](../../figures/chess-piece-wN.svg), [wP](../../figures/chess-piece-wP.svg), [bK](../../figures/chess-piece-bK.svg), [bQ](../../figures/chess-piece-bQ.svg), [bR](../../figures/chess-piece-bR.svg), [bB](../../figures/chess-piece-bB.svg), [bN](../../figures/chess-piece-bN.svg), [bP](../../figures/chess-piece-bP.svg): the “Chunky” piece set by RhosGFX (CC0, from the Lichess
project), set `rhosgfx` of `frontend/src/assets/pieces.json`, with the app's
Forest theme colours from `frontend/src/lib/appearance.ts`. Regenerate from
the repository root with `python docs/topics/app-practice/board_figures.py`;
`--check` compares without writing and exits 1 when the page or a piece file
is out of date. `docs/figures/manifest.json` lists the piece files as `chess-piece-<code>.svg`. The
boards are drawings of the implemented rules, not captures of the running app
and not measurements.

Numeric ledger: 04:00 local time is the first-review rule; until 2026-12-09
four hints and the fifth mistake were `REVIEW_HINT_LIMIT = 4`, removed with
the hints; 8 half-moves, 4 White moves and
`move_index` 0, 2, 4 and 6 belong to line 2446; 30 days is the implemented
display horizon, 5 px is a drag threshold, and 60,000 ms is the browser clock
refresh. They are source constants or catalog facts, not measured latency or
recall accuracy. Local ports 8000/5173 and startup commands are configuration
owned by project context. Historical experiments and app checks retain their
original dates and scopes.
