# TEMPO system architecture

This record describes source at `54c6d0c`, inspected on 2026-11-25, and separates implemented mechanisms from accepted requirements, proposals and runtime evidence. The app is a React browser app that talks JSON over HTTP to one Python process: a Flask app whose controllers check moves, keep accounts and call Py-FSRS, and which stores everything in one SQLite file. [Project context](../../PROJECT_CONTEXT.md) owns terminology and settled requirements; [App & Practice](../app-practice/app-practice.md) owns browser routes, HTTP contracts, board behavior, persistence/resume and the unresolved Repeating deviations. [Catalog & Data](../catalog-data/catalog-data.md) owns store operations, schema and catalog provenance. [Session grading](../session-grading/session-grading.md) owns the grading rule.

An earlier version of this record described source at `788e060` (2026-11-15). Since then the server became a Flask app (`5be8698`), accounts were added (`4754804`, `7ef4fe7`, `9e01e62`), the decided grading rule replaced the old one (`52e9535`), the first review moved to the player's next day (`5264e64`), the runtime weights became the per-move fit (`fd3fe89`) and hosting files were added (`5be8698`, `b76e12d`, `d728b37`). The sections below describe the current source.

## Components and deployment

The [architecture diagram](component-flow.mmd) connects the browser, the Python process, SQLite and offline training. `backend/web.py` builds a Flask app (`create_app`, lines 168–185) with `static_folder=None`: `/api/<path>` GET and POST requests go to one `Handler`, and every other GET is served from `frontend/dist` with `Referrer-Policy: no-referrer`. JSON responses carry `Cache-Control: no-store` (lines 40–46). Request bodies are limited to 4,096 bytes (`MAX_CONTENT_LENGTH`, line 171) and must be a JSON object (`read_json`, lines 58–71).

The app runs in two shapes, both from the same `create_app`:

- **Local.** `web.main` (lines 188–200) accepts `--database`, `--weights`, `--port` and `--google-client-id`; its defaults are `backend/tempo_demo.sqlite`, `backend/fitted_global.csv`, 8000 and `TEMPO_GOOGLE_CLIENT_ID`. It rejects a missing database or weights file, then calls Flask's `app.run(host="127.0.0.1", port=...)`, so it listens on loopback only. Cookies are not marked `Secure`. In development, Vite proxies `/api` to the fixed target `http://127.0.0.1:8000` for both `dev` and `preview` (`frontend/vite.config.ts`, lines 4–9), so changing the Python port alone does not change Vite's routing.
- **Hosted.** The `Dockerfile` and `backend/hosting.py` run the same app under Gunicorn with `Secure` cookies; [Hosting](#hosting) describes it. No deployment is verified in this record.

| Component | Current responsibility and source |
|---|---|
| Chess UI | React 19 app built with Vite (`frontend/package.json`); catalog, lesson, schedule, repertoire, account and settings screens; calls the API with `fetch` and renders the server's session state. `chess.js` checks legal moves on the board. `frontend/src/App.tsx`, `frontend/src/components/`, `frontend/src/lib/practiceApi.ts`, `frontend/src/lib/auth.ts` |
| Flask app and `Handler` | Routes JSON requests, decides which player a request acts for, maps errors to HTTP status codes and serves the built frontend. `backend/web.py` |
| Accounts | Users, sign-in sessions and password resets in three tables of the same SQLite file; scrypt password hashes, Google ID-token checks. `backend/auth.py`; reset emails `backend/reset_email.py` |
| Practice controller | Owns one active in-memory session per player, loads lines, checks attempts, records events, picks the opening to review and the order of its due lines, and coordinates completion. Also direct-line review, resume and early close. `backend/practice_controller.py` |
| ML controller | Loads `player_lines` for selection and records planner suggestions; initializes first-learning progress; loads a saved FSRS card and the current session's attempts to complete a review. `backend/ml_controller.py` |
| ML engine | Selects the earliest due repertoire line for `/api/review` (terminal demo; the browser's order comes from the Practice controller), grades a finished review, and delegates card updates and recall to Py-FSRS with the loaded 21 weights. `backend/ml_engine.py` |
| SQLite store | One file: opening families and lines, practice events, player progress, and the account tables. One short-lived connection per operation, foreign keys on, `BEGIN IMMEDIATE` for writes. `backend/store.py` |
| Offline generation and fitting | The maintained `ml/tempo_ml/` package generates synthetic data, fits FSRS-6 and evaluates weights. `backend/synthetic_clients.py` is a separate presentation-data generator. The web app does not run either pipeline or replace its weights from experiment output. |

The ML controller stores suggestions but does not read suggestion history for selection. The selector receives repertoire rows, not the complete practice-event history. A learned planner that consumes past suggestions and per-player fine-tuning are intended capabilities, not current web behavior. Offline training exists; [FSRS training](../fsrs-training/fsrs-training.md) owns its methods, results and limits.

## Path of one review

A planner-chosen review takes three kinds of browser request. The browser code is `frontend/src/App.tsx` (lines 150–163) and `frontend/src/components/LessonPage.tsx` (lines 82–99); every practice request goes through `practiceRequest` (`frontend/src/lib/practiceApi.ts`, lines 82–99), which posts JSON with the browser's player ID.

1. `POST /api/repertoire`. `Handler.do_POST` in `backend/web.py` resolves the player (see [Accounts and sign-in sessions](#accounts-and-sign-in-sessions)). `PracticeController.repertoire` reads the player's lines in a read transaction, computes each pass chance and returns them with `suggested_family_id`, the opening with the most due lines (`_suggested_opening`). With an empty repertoire or nothing due the browser shows a message and opens no session (`startReview` in `App.tsx`).
2. `POST /api/review/opening` with that opening. `start_review_opening` orders the opening's due lines by pass chance, lowest first (`_review_queue`), keeps the queue in memory and opens the first line from the family's side through `_open_line`, which stores a new `Session` in memory. Nothing is written. Each later line of the queue opens with `POST /api/review/next`.
3. `POST /api/move`, once per attempt. The browser measures `response_time_ms` with `performance.now()` from the moment the position is ready for the player (`LessonPage.tsx`, lines 49–52 and 88–91). `submit_move` (lines 203–246) takes the lock, checks the move by exact UCI equality, and opens one write transaction that inserts a `move_attempted` event. On the final move the same transaction also calls `MLController.complete_review` (lines 42–63): it reads the saved card and this session's attempts, `MLEngine.schedule_review` (lines 206–212) grades them and calls Py-FSRS `Scheduler.review_card`, and the new card, `last_reviewed_at` and `next_review_at` are written to `player_lines`; a `session_completed` event with the grade follows. The transaction commits; only then does the controller advance or delete the in-memory session. The reply carries the grade and the grading details.

The Learning path uses `POST /api/learning` instead of steps 1–2; its final move calls `initialize_progress` in the same transaction. Direct-line review uses `POST /api/review/line`, which opens the session with the family side. Until review sessions by opening (2026-12-15) the browser started with `POST /api/review` and `POST /api/review/side`: the first picks the earliest due line and logs `line_suggested`, the second sets the side. Both still exist for the terminal demo and tests. Steps 1 and 2 were read in the source on 2026-12-23 at `f353d09`.

## Learning and Repeating

The [practice contract](../app-practice/app-practice.md#screens-and-practice)
owns Learning/Repeating behavior and the difference between the settled
planner-only requirement and the current chosen-line path; Repeating has
shown no hints since 2026-12-09.
Architecturally, the Practice controller handles move/session state; the ML
controller handles stored progress and the engine; the store owns database
transactions. Both modes append to the same `practice_events` history.

### Session and transaction boundaries

`Session` (`backend/practice_controller.py`, lines 28–38) holds player and line IDs, mode, name, prescribed moves, selected side, full-line move index, the monotonic move-start time and, for Learning, the player's time zone. The dictionary is keyed by player ID and holds one session UUID and `Session` per player in this process (lines 49 and 155–156).

`PracticeController.lock` (line 50, a `threading.Lock`) serializes start, side selection, move submission and early close across all players in the shared controller. Catalog and repertoire reads do not take that lock. The lock is per process: it does not coordinate several server processes. Starting a valid line installs a new session and replaces the previous one; completion and early close delete it. Sessions have no expiry or persistence, so a server restart loses every open session. A planner response with no due line does not open or replace a session.

`Store.transaction` (`backend/store.py`, lines 200–211) opens a new SQLite connection, turns foreign keys on, and for a write issues `BEGIN IMMEDIATE`, which takes SQLite's write lock at the start. The connection is used as Python's `sqlite3` context manager, which commits when the block ends normally and rolls back when it raises; the connection is then closed.

For a submitted move, `submit_move` computes the next index and the response time, then writes a `move_attempted` event inside a write transaction (lines 223–237). If the move completes the line, that same transaction initializes Learning progress or updates the review card, and writes `session_completed`. Only after the transaction exits does it advance or delete the in-memory session (lines 239–242). A failed database write raises before those lines, so the session does not advance and the database keeps none of that request's rows. Successful persistence followed by a lost HTTP response has no request-ID or idempotency recovery: the browser can fall behind the committed state.

The response time is the browser's measurement when the request carries `response_time_ms`; it must be a number from 0 to 3,600,000 ms and is rounded (`checked_response_time`, lines 14–21). Without it, the controller uses server monotonic time since the side choice or the previous attempt (lines 216–219). The current browser always sends it for moves.

Learning initializes a missing `player_lines` row only: existing progress,
first learned date, last review and due date survive later Learning completions.
An unfinished session may leave attempts without a completion. Since 2026-12-09 a Repeating review
ends in the backend on a second miss, "I don't remember" or a mistake over the limit (`_end_review`), and the
leaving path (`abandon_review`) grades Again only a review whose wrong attempt waits for its retry and
discards any other; an Again grade, schedule update and completion are written in one transaction before the
session is deleted. A practice replay (`replay_review`) writes its completion without a grade and no schedule
update ([App & Practice](../app-practice/app-practice.md#review-replays-and-leaving)).
Browser saves and their resume limitations are owned by
[App & Practice](../app-practice/app-practice.md#saved-lessons-and-interrupted-sessions).

`_open_line` reads catalog moves; Learning additionally checks learnability.
`_choose_side` permits White, Black and Both for lines of at least two plies,
or only White for a one-ply line. Single-side progression includes scripted
opponent moves; Both progresses one ply. Move correctness is exact UCI equality
against that sequence, not chess-engine analysis of candidate moves.

## Review scheduling

### Due-line selection

The browser reviews by opening. `PracticeController._suggested_opening` picks
the opening with the most due lines, ties to the lowest pass chance among
them; `_review_queue` orders that opening's due lines by pass chance, lowest
first, then by walk order. The rules belong to
[Review sessions](../repeating-session/repeating-session.md). Neither step
writes an event.

The older `/api/review`, which the terminal demo and tests use, selects one
line across all openings. `MLController.suggest` loads only that player's `player_lines` in a write
transaction. An empty repertoire yields `learn_first`; no due row yields
`none_due`. `MLEngine.select_line` (`backend/ml_engine.py`, lines 102–108) keeps rows whose `next_review_at` is at or before server UTC
`now`, then chooses the smallest `(next_review_at, learned_at, line_id)`.
This orders saved due-date strings under the store's timestamp representation;
it is not a learned ranking over the full event history. A selection writes
`line_suggested` without a session ID, then the Practice controller opens the
session awaiting side. There is no log of an empty/no-due suggestion.

Direct-line review instead verifies repertoire membership, uses the opening
family side, and opens immediately, including before due time and, since
2026-11-27 (`e457481`), before a line's first review is due; it refuses only a
line paused under "To relearn". It writes no `line_suggested`. Earlier suggestions are recorded but never read by selection.
The browser's main Start review is the path by opening; its per-line actions
are the direct path. The API surface and unresolved product choice belong to
[App & Practice](../app-practice/app-practice.md#unresolved-repeating-behavior).

### Initial card, grading and update

First Learning completion creates an unreviewed Py-FSRS card due at 04:00 on the player's next local day (`first_review_due`, lines 34–43; `initial_schedule`, lines 156–164; the browser's IANA time zone arrives with `/api/learning`, UTC when absent). Stability and current recall remain null until the first review, which initializes them; Learning sets no memory ([first review timing](../../open/first-review-timing.md#implemented-in-the-app)).

A finished Repeating review is graded by `MLEngine.grade_details` (lines 111–150), which implements the decided [session grading rule](../session-grading/session-grading.md) since `52e9535`: only each move's first attempt counts, the number of first-attempt mistakes is compared with a limit that grows with the line's length, and the mean of the capped times of the correct first attempts after the first player move falls into one of four time bands. The constants are `CAP_MS = 20000`, `T_EASY_MS = 1500`, `T_SLOW_MS = 3500` and `T_VERY_SLOW_MS = 8000` (lines 11–14). The session grading record owns the rule, its rationale and its limits; these are app rules, not validated human-memory cutoffs.

`complete_review` reads attempts ordered by event ID, restricted to player, line and session, then updates that player's saved FSRS state, `last_reviewed_at` and `next_review_at`. Early close passes `forced_grade="Again"` and returns no grading details. Other unfinished sessions do not update the schedule.

The engine calls Py-FSRS with the saved card, grade and timestamp to update stability and due date. Personalization beyond each player's evolving card state remains planned.

### Weight and dependency boundary

`MLEngine.from_weights_file` (lines 70–92) requires exact ordered columns `w0` through
`w20`, one complete data row and 21 finite numeric values. It constructs
`fsrs.Scheduler(parameters=weights, learning_steps=(), relearning_steps=())` and rejects the file if the dependency
adjusts any value. With no learning or relearning steps, every review is scheduled by the FSRS interval alone. `create_backend` without
a weights file uses dependency default weights, with the same empty steps (lines 94–99); `web.main`, `hosting.hosted_app` and the terminal launcher
supply `backend/fitted_global.csv`. `backend/requirements.txt` permits `fsrs>=6,<7`, `Flask>=3.1,<4` and `tzdata>=2024.1`
without a lock file.

**Where the runtime weights come from.** Since 2026-12-12, `backend/fitted_global.csv` is the refit of the [2026-12-09 experiment](../../../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md), attempt 1 (seed 20261111); on 2026-12-12 its 21 values were compared with `ml/experiments/2026-12-09-retrain-revised-rule/results/refit/fsrs6_general_parameters.json` (`parameters`) and are equal. From `fd3fe89` (2026-11-17) to 2026-12-12 the file was the A1c-pass fit of seed 20261111 from the [move recall experiment](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md), equal to `ml/experiments/2026-11-16-move-recall/results/seed-20261111/A1c-pass/fsrs6_general_parameters.json` (compared on 2026-11-25). Both fits were trained on simulated clients with per-move recall, the refit on reviews graded by the rule of 2026-12-09; since 2026-12-07 the scheduler matches per-move weights ([move recall record, 6.1](../move-recall/move-recall.md#61-per-line-scheduling-in-the-app-2026-12-07)). Why the refit ships is in the [move recall record, 7.4](../move-recall/move-recall.md#74-which-weights-ship). Updating the file is a manual commit; the app never reads experiment output.

`initial_schedule` serializes a `Card` due at the next-day time; `schedule_review` deserializes
the saved card, calls `Scheduler.review_card` with `Rating[grade]` and the review
timestamp, and serializes the returned card as JSON into `player_lines.fsrs_state`. Since 2026-12-07 `schedule_review` takes the review's player moves `M` and uses a copy of the scheduler whose `desired_retention` is `R*(M)`, so a line is due when its pass chance falls to 0.9 ([move recall record, section 6.1](../move-recall/move-recall.md#61-per-line-scheduling-in-the-app-2026-12-07)); `MLEngine.target_recall(M)` returns `R*(M)`; memory is `card.stability` plus the FSRS-6 forgetting
curve at the fractional days since `card.last_review` (`MLEngine.recall_after`,
the same curve as `get_card_retrievability`, which counts whole days only),
with both values null before initialized stability.

The app sets `desired_retention` per line length, as above, and does not set `enable_fuzzing`. In the local app environment (`fsrs` 6.3.2, read on 2026-11-25 with `inspect.signature(Scheduler.__init__)`) their defaults are 0.9 and `True`, and `maximum_interval` defaults to 36,500 days. A Docker build installs whatever `fsrs` version in the allowed range is current at build time; that version was not checked. With fuzzing on, a due date is randomized around the interval, so a precise 0.9 crossing cannot be inferred from the due time alone. Display semantics and snapshot freshness belong to
[App & Practice](../app-practice/app-practice.md#memory-displays-and-limits).

## Accounts and sign-in sessions

Since `4754804` and `7ef4fe7` (2026-11-16) a player can play as a guest or with an account; `9e01e62` (2026-11-17) added password reset by email. `backend/auth.py` creates three tables in the practice database (lines 20–45): `users` (UUID hex `user_id`, unique `email`, `name`, nullable `password_hash`, unique nullable `google_sub`), `auth_sessions` (SHA-256 `token_hash`, `user_id`, `expires_at`) and `password_resets` (one row per user, SHA-256 `token_hash`, `expires_at`).

**Which player a request acts for.** `Handler.do_POST` (`backend/web.py`, lines 97–110) looks up the `tempo_session` cookie first (`Accounts.user_for_token`, `auth.py` lines 217–226: SHA-256 of the token, unexpired row joined to `users`). A signed-in request always acts as the account's `user_id`, whatever `player_id` the body carries. Without a valid cookie the body must carry a `player_id` that parses as a UUID; it is normalized to 32 hex characters, and a UUID that belongs to a registered account is refused with 401 ("Sign in to use this account"). A body without a parseable UUID gets 400 (the `ValueError` branch, lines 111–112). The guest UUID is made by the browser with `crypto.randomUUID()` and kept in `localStorage` under `tempo-player` (`frontend/src/lib/practiceApi.ts`, lines 83–87). Practice rows are keyed by that player ID in both cases, so a new account starts empty and a guest's progress stays with the guest; on sign-in the browser keeps the guest ID aside and restores it on sign-out (`frontend/src/lib/auth.ts`, lines 38–52). A guest ID is a record selector, not an authenticated identity: anyone who knows an unregistered guest UUID can act as that guest.

**Cookie.** A successful register, login or Google sign-in creates a session (`_sign_in`, lines 284–292): a random token of 32 bytes (`secrets.token_urlsafe(32)`), stored only as its SHA-256 hash, valid for `SESSION_DAYS = 30` days (line 47). The cookie is `tempo_session=<token>; Path=/; HttpOnly; SameSite=Lax; Max-Age=2592000`, plus `Secure` in the hosted app (`web.py`, lines 52–56). Logout deletes that session row and clears the cookie.

**Passwords.** `hash_password` (lines 64–67) uses `hashlib.scrypt` with a 16-byte random salt, `n = 2**14` (16,384), `r = 8`, `p = 1` and a 32-byte key, stored as `scrypt$16384$8$1$<salt>$<digest>`; `password_matches` recomputes with the stored parameters and compares with `hmac.compare_digest` (lines 70–77). Passwords must be 8 to 200 characters (lines 49–50, 96–100). Emails are trimmed and lower-cased.

**Google sign-in.** It is off unless the server has a client ID (`--google-client-id` or `TEMPO_GOOGLE_CLIENT_ID`); `/api/auth/me` returns that ID so the browser can load Google's script (`frontend/src/components/AuthPage.tsx`, line 12). The server sends the browser's ID token to `https://oauth2.googleapis.com/tokeninfo` (lines 103–106) and accepts it only when `aud` equals the client ID, `iss` is Google, `email_verified` is true and `exp` is in the future (lines 198–201). It then finds the user by `google_sub`, else by email, and links the Google identity to an existing email account; otherwise it creates a user without a password (lines 204–213).

**Password reset.** When email is configured, `POST /api/auth/forgot-password` answers 202 for any well-formed address, whether or not an account uses it; the work runs on a background pool of 2 threads, with at most 16 requests waiting (429 beyond that) (`web.py`, lines 29–38 and 121–128). `request_password_reset` (`auth.py`, lines 152–173) does nothing for an unknown or password-less account, or when a link was requested in the last 5 minutes; otherwise it stores the SHA-256 of a new 32-byte token valid for `RESET_MINUTES = 30` (line 48) and sends the link, deleting the token again if sending fails. `reset_password` (lines 175–187) accepts the 43-character token once, sets the new hash, and deletes the reset row and every session of the account. The sender (`backend/reset_email.py`, lines 11–47) exists only when `TEMPO_RESET_FROM`, three Gmail OAuth settings and an HTTPS `TEMPO_PUBLIC_URL` (or Render's `RENDER_EXTERNAL_URL`) are set; it posts the message through the Gmail HTTPS API. Without them a reset request answers 503 ("not configured yet").

**Profile and deletion.** Changing name or email, or the password, requires a signed-in session; a password change requires the current password unless the account has none (Google-only). Deleting an account requires the password, or typing `DELETE` for an account without one, and removes its sessions, practice events, repertoire and user row in one transaction (lines 257–271).

Unit tests in `backend/tests/test_accounts.py` cover password hashing, registration, login, logout and expiry, account settings, deletion and the Google checks with a stubbed token service. No test in `backend/tests/` covers the reset flow, the Flask routes or the hosted startup.

## Hosting

The repository contains a container setup for Render. **No deployment is verified here.** The message of `5be8698` (2026-11-17) says "The Docker image has not yet been built on Render"; no later commit or record in the repository says that it was built or that a service runs.

- **Image** (`Dockerfile`). Three stages: `node:22-bookworm-slim` runs `npm ci` and `npm run build` for the frontend (lines 1–7); `alpine:3.20` downloads Litestream 0.5.17 and checks its SHA-256 (lines 10–16); `python:3.13-slim-bookworm` installs `backend/requirements.txt` plus `gunicorn==23.0.0`, copies the backend, `fitted_global.csv`, the catalog (`catalog_data/catalog.sqlite`, since 2026-12-23) and the built `frontend/dist`, and sets `TEMPO_DATABASE=/var/data/tempo.sqlite` (lines 18–29).
- **Start** (`deploy/start.sh`). Gunicorn binds `0.0.0.0:${PORT:-10000}` with `--workers 1 --threads 4` and builds the app with `backend.hosting:hosted_app()` (lines 8 and 13–14). One worker means one Python process, so the controller lock and the in-memory sessions cover every request; four threads serve requests concurrently around that lock.
- **App factory** (`backend/hosting.py`, `hosted_app`). Opens the database named by `TEMPO_DATABASE`; since 2026-12-23 it gives the database the image's catalog, `catalog_data/catalog.sqlite`, if it holds another or none, and keeps the practice data ([catalog decision 9](../catalog-data/catalog-data.md#9-older-databases-are-upgraded-when-the-backend-starts)), as the local app does; builds the app with the bundled weights and `secure_cookies=True`. With `TEMPO_DEMO_REPERTOIRE_EMAIL` set it seeds repertoire and review history for that existing account (`backend/demo_repertoire.py`, `d728b37`).
- **Keeping the database** (`b76e12d`). `docs/development/deploy.md` says Render's free plan has no permanent disk and starts every deploy or restart with an empty `/tmp`. With `LITESTREAM_BUCKET` set, `start.sh` restores the SQLite file from S3-compatible storage if a copy exists, then runs Gunicorn under `litestream replicate`, which uploads changes about once a second and once more on shutdown (`docs/development/deploy.md`, lines 8–12; `deploy/litestream.yml`). Without the bucket the app starts with a warning that nothing is backed up. The README asks for one instance only and says changes from the last second before a crash can be lost. The earlier plan of a persistent volume at `/var/data` (`5be8698`; still the `Dockerfile` default) is superseded by this setup for the free plan; the README tells the operator to set `TEMPO_DATABASE`, for example to `/tmp/tempo.sqlite`.

HTTPS termination is Render's, not the app's; the app only marks cookies `Secure`. None of the above was built or run for this record.

## Presentation demo

Run `backend\run-demo.cmd` from the repository root on Windows; [project context](../../PROJECT_CONTEXT.md#build-and-review) owns setup commands. The launcher calls the practice and ML controllers, loads the 21 weights from `backend/fitted_global.csv`, and prints grade, stability, next review time and a fresh player ID. Its default is a clean Both-side review graded Good. `--side black --grade Again` demonstrates a wrong move followed by retry. Timing is simulated and repeatable within the run.

The demo writes player events and progress to `backend/tempo_demo.sqlite`. In DB Browser for SQLite, inspect `practice_events` and `player_lines` by its printed player ID. The supplied `backend/synthetic_reviews.csv` is a separate historical export recorded as 50,400 sessions from 30 simulated agents on 140 representative lines; it was not regenerated after catalog cleaning/merges. Its count and catalog scope do not describe a newly generated run.

`demo.run_demo` chooses the first learnable line by line ID with at least two
plies, creates a fresh `demo_<12 hex characters>` player and drives the same
controllers without HTTP or browser state. `--grade` selects Again, Hard,
Good or Easy; `--side` selects White, Black or Both. The default launcher runs
Good/Both with the supplied database and weights. It overrides the controller's
clock with one UTC timestamp and a synthetic elapsed counter: 0.7 s per
Learning move. It then checks that nothing is due and moves the timestamp to
the line's first due time on the next day. Review times per attempt come from
the [session grading](../session-grading/session-grading.md) constants in
`ml_engine.py`: Easy 0.75 s (fast), Good 2.5 s (normal), Hard 9 s (very slow)
with no mistakes, and Again 2.5 s with one more first-attempt mistake than the
line's limit (3 for Both on the 11-ply demo line, 2 for White or Black). Each
mistake submits `0000` on a different move and asserts that the index did not
advance before the correct move. The demo prints the grading breakdown:
mistakes, limit, moves, mean time and band.

The demo contains executable assertions for the learned-line suggestion,
expected grade, positive persisted stability and a future due timestamp. The
launcher first checks `import fsrs`; it uses `python -B` and propagates the
demo's exit status. These are demonstration/self-check entrypoints, not a
separate backend test suite. They were inspected, not run in this pass. They
write new practice rows to the selected SQLite database; use the project run
instructions when intentionally running them.

## Offline and runtime boundary

The web server neither generates synthetic clients nor trains weights.
`backend/synthetic_clients.py` is a standalone presentation-data CSV producer;
its database reader opens SQLite read-only and synthetic events go to the
CSV, not `practice_events`. It can use fixed demonstration lines, all catalog
lines, or the first catalog line per family. Its default scheduler disables
fuzzing, unlike the runtime, which keeps the dependency default. This historical
export is separate from the run that produced the supplied app weights.
The maintained generation/fitting/evaluation package is `ml/tempo_ml/` with
configs in `ml/configs/` and dated records in `ml/experiments/`.
[Synthetic clients](../synthetic-clients/record.md) and
[FSRS training](../fsrs-training/fsrs-training.md) own producer contracts,
methods and evidence; [weight and dependency boundary](#weight-and-dependency-boundary) names the run behind the app's CSV. The app consumes only an explicitly
configured CSV. It does not discover newer runs, automatically import their
weights, train on live history or fit per-player parameters.

## Verification scope

The 2026-11-25 pass read the source named in each section at `54c6d0c`, compared the runtime weights with the experiment file (equal), and read the installed `fsrs` 6.3.2 scheduler signature in the local app environment. It ran no server, browser, demo, container or deployment. The project's backend, ML and frontend test suites were run as page-landing checks; the backend suite has no test that starts the Flask app. Historical demo/integration checks and their environments are in [App & Practice validation](../app-practice/app-practice.md#validation) and [the worklog](../../worklog.md). No hosted deployment, HTTPS setup, Litestream restore or live personalization is verified here.

### Source-to-topic coverage

The 2026-11-25 review covered every backend Python runtime, account, hosting,
controller, engine and demo module, the hosting files and the browser's API
and timing call sites at `54c6d0c`. Data/store details are assigned to
Catalog & Data; offline source/test coverage belongs to its producer/training
records.

| Reviewed files / symbols | Canonical topic and newly filled gaps | Verification limit |
|---|---|---|
| `backend/web.py`: `Handler`, `create_app`, `main`; `frontend/vite.config.ts` | Architecture: Flask routing, identity resolution, cookie format, body limit, static hosting, CLI file/port requirements and fixed proxy target; App & Practice: route/error contract | Source only; no listener or request exercised |
| `backend/auth.py`, `backend/reset_email.py`; `frontend/src/lib/auth.ts`, `frontend/src/lib/practiceApi.ts` | Architecture: tables, sessions, scrypt, Google checks, reset flow, guest/account IDs | Account unit tests exist; reset flow and Google network call not exercised |
| `backend/practice_controller.py`: `Session`, `_open_line`, `_choose_side`, `submit_move`, `abandon_review`, `create_backend` | Architecture: lock, process-local lifetime, transaction order, exact move checking, response time; App & Practice: session response, resume and feedback | No concurrency, failure injection or controller run |
| `backend/ml_controller.py`: `suggest`, `initialize_progress`, `complete_review` | Architecture: selection inputs/events, first-learning idempotence, session-attempt filtering and card update | No database state mutation or runtime query |
| `backend/ml_engine.py`: `from_weights_file`, `select_line`, `grade_details`, `initial_schedule`, `memory`, `schedule_review`; `backend/requirements.txt`; `backend/fitted_global.csv` | Architecture: weights parser and provenance, defaults/version limits, saved-card lifecycle; Session grading owns the rule | Installed `fsrs` signature read locally; container version unchecked; no numerical scheduling run |
| `Dockerfile`, `deploy/start.sh`, `deploy/litestream.yml`, `docs/development/deploy.md`, `backend/hosting.py`, `backend/demo_repertoire.py` | Architecture: image stages, Gunicorn process model, catalog seeding, Litestream replication, opt-in demo seed | Image not built; no deployment checked |
| `backend/demo.py`, `backend/run-demo.cmd` | Architecture: direct-controller entrypoint, synthetic clocks, side/grade options, assertions and writes | Assertions read, not executed |
| `backend/store.py`, `backend/tempo_demo.sqlite` | Catalog & Data owns schema, catalog upgrade preservation, timestamps, transaction/connection implementation and artifact identities; `Store.transaction` call sites reviewed here | Separate assigned audit |
| `backend/synthetic_clients.py` (runtime boundary/read-only reader); `backend/synthetic_reviews.csv` | Producer/training records own generation and historical artifact provenance | Boundary source inspected; CSV values/row counts not remeasured here |

Inference is marked where failure or integration behavior follows control flow
without an executed case. Runtime and accepted product choices remain distinct.

## Standalone architecture HTML

`docs/topics/system-architecture/system-architecture.html` duplicates an
older architecture page and also supplies the component figure's inline SVG source
and extraction recipe (`docs/figures/manifest.json`). On 2026-11-25 its SVG was
redrawn for the current components and its stale sentences were brought up to date.
Options: retire the standalone page after moving the
drawing source and checking consumers, or retain its synchronization duty.
Recommend retirement only after the owner approves those exact changes;
the figure source and existing route must remain available until then.

## Human overview and figure sources

The page [How the app is built](index.md) explains this record in six chapters: components, the path of one review, transaction boundaries, runtime weights, accounts, and hosting. Public anchors `components`, `practice`, `session-transactions`, `live-demo`, `architecture-diagram`, `runtime-review`, `completion-boundary` and `weight-boundary` stay; `accounts`, `hosting`, `process-lock`, `sign-in-routes` and `run-shapes` are new. Each chapter opens with a slide face. Player-facing behavior is explained on [Learning and Repeating](../app-practice/index.md).

Figures and their generators. All drawings on the page, and Figure 1, are written by `build_page.py` in this folder:

- `index.md` is generated: `build_page.py` fills `index.md.tmpl` (the page text) with the inline SVG that `page_figures.py` draws, using the helpers in `svg_lib.py`. The slide faces have a wide and a narrow drawing; `system-architecture.css` shows one by the face's width.
- Figure 1, the component map, is `docs/figures/tempo-system-architecture.svg`. `component_map.py` writes the drawing body into the inline SVG of the standalone HTML, and the recipe in `docs/figures/manifest.json` extracts the file; `build_page.py` runs that recipe and fails when the manifest's sha256 differs.
- Figures 2 to 7 (one review, the last-move timeline, threads and the lock, the weight path, sign-in routes, local and hosted runs) and the six slide faces draw facts from the sections of this record named in each caption. No data file is read.

Regenerate from the repository root with `python docs/topics/system-architecture/build_page.py`; `--check` writes nothing and exits 1 when `index.md`, the standalone HTML or the figure file differs from what the generators produce. Edit `index.md.tmpl` or the generators, never `index.md`.

Numeric ledger: every number the page shows, with the section of this record that states it. Components: port 8000 on `127.0.0.1`; 21 weights. Initial card, grading and update: first review at 04:00 on the next local day. Weight and dependency boundary: columns `w0`–`w20`, seed 20261111, arm A1c-pass, `fsrs` 6.3.2, target recall 0.9. Accounts: HTTP status 400 and 401; 32-byte token; 30-day sessions; SHA-256; passwords 8–200 characters; 16-byte salt, scrypt `n` 16,384, `r` 8, `p` 1; reset links 30 minutes, one request per 5 minutes. Hosting: base images `node:22`, `alpine:3.20`, `python:3.13`; Litestream 0.5.17 and about one upload per second; `gunicorn==23.0.0`; 1 worker and 4 threads; `0.0.0.0` and port 10000 by default; commit `5be8698` dated 2026-11-17.
