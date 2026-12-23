# Project context

TEMPO is a chess app that helps players keep the openings they have learned, by telling them which line to practise next. This file is the shared background every agent on the team reads first: what TEMPO is, the concepts it is built on, which parts are being built now, and how to build and review the repository's documentation.

> **What the TEMPO sections are.** Sections 1–10 below explain what TEMPO is, the concepts it is built on, and which parts are being built now.
>
> **What they are not.** They are not a specification. Apart from the few points marked as decided, no design decisions have been made yet for the parts listed under "What we are building now". Each part will be discussed by the team, and those discussions will decide how it is implemented. When your work reaches a question these sections leave open, raise it with your team member instead of assuming an answer.

Source: official project page, https://www.core-network.ai/ai-team-projects/tempo (these sections differ from it on one deliberate point, see section 9).

## Read first

Follow the [task routes](../AGENTS.md#read-before-the-relevant-action) before the action they govern.

## Implementation snapshot and unresolved differences

The latest full source-to-documentation pass inspected `788e060` on 2026-11-15.
The integrated implementation comes from `feature/frontend-learning` at
`c12eb50` and main's ML work at `ea3d01d`. On 2026-11-17 this snapshot was
synced with the commits through `db7c4ea` from their messages and the
changed source; those syncs were not a full source audit. These are
implementation facts, not additional accepted product decisions:

- The React app calls the Python API for catalog, Learning, Repeating and
  repertoire data. It includes resumable lessons, a 30-day review schedule,
  repertoire history and appearance settings. Screens count a line's length
  and progress in the player's own moves, not half-moves (`6e7ecc1`). Since
  `db7c4ea` the Repertoire tab shows opening families; a family's page lists
  its learned lines first with their memory detail, then lessons in progress
  and the family's other lines. Recall shown anywhere is current: the
  backend uses the FSRS-6 curve with fractional elapsed days instead of
  Py-FSRS's whole days, and the browser recomputes it each minute
  (`8a218b7`). The browser stores lesson
  progress and appearance locally. Guests still play under a browser-stored
  demo player identifier. Since `4754804` and `7ef4fe7`, a player can also
  create an account with email and password, or sign in with Google when the
  server has a client ID, and edit, sign out of or delete it under Settings →
  Profile. `backend/auth.py` keeps salted scrypt password hashes and an
  HttpOnly session cookie; a new account starts empty. Since `9e01e62` a
  player can ask for a password reset link by email: the link is single-use,
  expires after 30 minutes and signs out every session of the account once
  used. `backend/reset_email.py` sends it through the Gmail HTTPS API only
  when a sender, Gmail OAuth credentials and an HTTPS public URL are
  configured; otherwise a reset request is refused as not set up.
  [Frontend](topics/app-practice/app-practice.md) owns the routes, API and
  storage boundaries; its record still describes the demo identity only.
- Since `5be8698` (merged in `484e97d`) `backend/web.py` is a Flask app: it
  serves the API and the built `frontend/dist`. A `Dockerfile` builds the
  frontend and runs the app under Gunicorn (one worker, four threads) for
  Render hosting; `backend/hosting.py` creates the database named by
  `TEMPO_DATABASE` (`/var/data/tempo.sqlite` by default), fills an empty one
  with the catalog only from `backend/catalog_data/catalog.sqlite` (since
  2026-12-23; a restored older one moves to that catalog), and sets Secure
  cookies. Since `b76e12d` there is no persistent volume: Render's free plan
  has none, so `deploy/start.sh` restores the database from an S3-compatible
  bucket and runs the app under `litestream replicate`
  ([deploy notes](development/deploy.md)). `5be8698` says the image had not
  been built on Render; no later record says it was, and the 2026-11-26
  site refactor did not check a deployment.
- The current browser uses the opening family's side. The backend and terminal
  demo also support White, Black and Both. Since 2026-12-23 the app reads the
  catalog that `backend/catalog_build.py` builds from the whole Lichess opening
  list: 2,262 lines in 101 families, 1,466 of them learnable, with learnability
  stored in a `learnable` column. From 2026-12-08 until then it read the one
  built from the lines with at least four White moves (1,962 lines in 72
  families, 1,243 learnable). A database with an earlier catalog moves to the new
  one when the backend starts and keeps its practice data
  (`backend/catalog_switch.py`). Since 2026-12-08 Repeating also plays a line's
  stored case-1 routes in turn, counted from completed reviews. The
  rules and the switch are in [opening catalog structure](topics/catalog-data/catalog-data.md)
  and the [catalog rebuild](open/catalog-rebuild.md).
- Since 2026-12-15 (`9fae912`, `77bf766`) Learning teaches an opening in
  batches: a suggested batch of about 15 new own moves that the player can
  change, three study sessions saved on the server, then Repeating. Repeating
  reviews go by opening, hide the line's name, start later lines from shared
  moves, and pause a line that fails twice in a row until it is relearned. The
  [Learning overview](topics/learning-why/learning-why.md#1-status) and the
  [Repeating overview](topics/repeating-redesign/repeating-redesign.md#5-what-is-built)
  list what the app does differently and what is not built. Read in the source
  at `7808557` on 2026-12-22; not a full audit.
- A newly learned line's first Repeating review is due at 04:00 on the
  player's next local day, and Learning sets no FSRS memory. Since
  2026-11-27 (`e457481`) the player can also review the line early for a
  grade; practice without hints stays off the schedule
  ([first review timing](open/first-review-timing.md); simulator and training
  not changed to match yet).
- The runtime chooses a due repertoire line with its existing FSRS scheduler
  and grades each Repeating review with the decided
  [session grading rule](topics/session-grading/session-grading.md) (`52e9535`).
  Offline model fitting and the synthetic-client simulator live in `ml/tempo_ml/`;
  since `54446db` they train on [per-move recall](topics/move-recall/move-recall.md),
  which beat line-level recall on synthetic data. The web and terminal demos
  load per-move weights from `backend/fitted_global.csv`: from `fd3fe89`
  (2026-11-17) to 2026-12-12 the A1c-pass fit (seed 20261111) of that
  experiment, since 2026-12-12 the refit of the
  [2026-12-09 experiment](../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md),
  attempt 1 (seed 20261111), fitted under the rule of 2026-12-09
  ([move recall record, section 7.4](topics/move-recall/move-recall.md#74-which-weights-ship)).
  Since 2026-12-07 the scheduler
  makes each line due when its pass chance falls to 0.9, at the per-move
  recall `R*(M)` for the moves `M` the player plays in that review
  ([move recall record, section 6.1](topics/move-recall/move-recall.md#61-per-line-scheduling-in-the-app-2026-12-07)).
  The browser shows that pass chance. Since 2026-12-09 the backend grades with the
  [rule for Repeating without hints](topics/session-grading/session-grading.md#3-the-rule)
  (mistake limits 1 up to 8 moves, 2 from 9) and its pass chance counts a missed move only
  with a right retry (chance 0.5), so lines come due much sooner. The
  simulator, training and evaluation in `ml/tempo_ml/` follow it as well,
  and so do the review flow and the Repeating screen. The
  2026-12-09 experiment regenerated the training data and refitted the
  weights under it. The dated
  [FSRS experiments](topics/fsrs-training/fsrs-training.md) are synthetic
  evidence.
- The implementation permits a selected-line review (Review or Practise early
  from the opening, repertoire and schedule pages). Since 2026-12-09 a
  Repeating review shows no hints: a wrong move gets one unaided retry, a
  second miss, the "I don't remember" button or a mistake over the limit ends
  it as Again, and the missed moves are shown after it; from `42a6810` until
  then it showed the expected move as an arrow, up to four hints. Illegal
  moves are ignored, and the "Review without hints" button after a lesson
  now runs an unguided Learning session. The selected-line review conflicts
  with the settled Repeating behavior in sections 4 and 9 below. The
  [frontend's unresolved behavior choices](topics/app-practice/app-practice.md)
  track the decision needed; this documentation pass does not approve it.

The [product backlog](open/product-backlog.md) separates remaining acceptance
work from features already implemented. [Documentation setup](#documentation-website)
owns the kit and build commands; [the worklog](worklog.md#2026-11-15-relocate-the-kit-audit)
records the completed audit and its verification limits.

## 1. TEMPO in one sentence

TEMPO teaches you an opening with arrows, then tests you without them, and its AI learns your personal memory well enough to choose the right line for you to practise each day.

Put differently: TEMPO is a chess app that helps players **keep** the openings they have learned, by telling them which line to practise next.

## 2. The problem it solves

Learning a new opening is not the hard part. The hard part of studying alone is deciding *what* to study.

Most existing trainers make that decision with a fixed rule: the same rule for every user, for the life of the product. A fixed rule cannot notice that one player holds a sharp tactical line for weeks while losing a quiet positional one in days. TEMPO's answer is a planner that learns how one specific player remembers and forgets.

## 3. Core vocabulary

Please use these terms consistently so discussions across agents line up.

- **Opening**: a named chess opening (for example the Ruy López or the Sicilian Defence), played from White's or Black's side.
- **Line**: one specific sequence of moves inside an opening (a variation). The line is the unit that is learned, tested and suggested.
- **Repertoire move**: the move a line prescribes in a given position. A played move either is the repertoire move or it is not.
- **Repertoire**: the set of lines a player has learned and wants to keep.
- **Session**: one run through a line, in either mode.
- **Record of what you know / practice history**: the single shared record that both modes write to.
- **Review planner**: the "brain" of the app, which picks the next line to repeat.
- **Suggestion**: the one line the planner returns.
- **Synthetic client**: a simulated player used to generate training data (see section 7).

## 4. The two modes

### Learning Mode: learn it with help

- The **player** chooses which line to learn.
- An arrow on the board shows the move to play.
- If the player goes the wrong way, they are guided back before the move can land.

### Repeating Mode: prove it without help

- The **app** chooses the line. The player cannot pick which line to review; the line is the model's call.
- No hints and no arrows.
- A mistake is not played out on the board. The wrong move is taken back and the player tries again.

Both modes write to the same record of what the player knows.

## 5. How the app decides what to practise: the review planner

The review planner sits behind both modes.

- **It reads** the player's repertoire, their practice history, and its own earlier suggestions.
- **It returns** one line: the line that should be repeated next.
- **It starts general, then personalises.** It begins as a general model and is then fine-tuned on one player's own play.
- **It is not chess-specific by intent.** The planner is designed as a general "what should I practise next?" system. Chess is simply where it is tested first, because results are clear-cut: a move either is the repertoire move or it is not.

## 6. FSRS in brief

The ML engine will contain **FSRS** (Free Spaced Repetition Scheduler), an established open-source spaced-repetition algorithm. In plain terms, FSRS describes the memory of each item with a few quantities:

- **Stability**: roughly how long the memory lasts.
- **Difficulty**: how hard the item is for this person.
- **Retrievability**: the chance of recalling the item right now, which falls as time passes.

After each review, FSRS updates these values based on how the review went, usually expressed as a grade such as Again, Hard, Good or Easy.

How FSRS and the learned planner share the work inside the ML engine is one of the topics for discussion.

## 7. Training data: synthetic clients

**Decided:** the data used to train the ML engine's parameters will be generated synthetically. Synthetic clients, meaning simulated players, will produce practice histories that mimic real human patterns of memorisation and forgetting.

How this is done is open. **Questions to discuss:** which human memory patterns the synthetic clients should reproduce, and what those patterns are based on; how varied the clients need to be (for example, a player who keeps sharp tactical lines for weeks but loses quiet positional ones in days); how to check that the synthetic data is realistic enough; which parameters it is used to train (FSRS, the planner model, or both); how it relates to the later fine-tuning on a real player's own play.

## 8. What we are building now

Four parts are in scope at this stage. The descriptions below say what each part is *for*. They deliberately do not say how it will work, what it contains in detail, or exactly where the boundaries between parts lie. The questions listed under each part are starting points for the team discussions, not decisions.

### 8.1 Database layer

**Purpose:** holds the shared record that both modes write to and that the planner learns from.

From the concept, the system needs to keep, somewhere:

- the openings and lines (what can be learned),
- each player's repertoire,
- practice history from both modes, including what was recalled, what was missed, and how long moves took,
- the planner's past suggestions.

**Questions to discuss:** what exactly is stored and at what level of detail; which of the items above belong to this layer and which belong elsewhere (for example inside the ML engine); how data for one player is kept separate from general data; whether synthetic training data sits alongside real player data; what the other parts need from this layer.

### 8.2 Practice controller

**Purpose:** the bridge between the user interface and the rest of the system.

Behaviour from the concept that touches this part:

- starting a session in Learning Mode on a line the player chose,
- starting a session in Repeating Mode on the line the model chose, with no way for the player to pick another,
- checking played moves against the repertoire move,
- guidance in Learning Mode (arrow, guided back on a wrong move),
- taking back a wrong move in Repeating Mode so the player can try again,
- capturing the outcome of each session for the shared record.

**Questions to discuss:** which of these behaviours live in this controller and which live in the UI or elsewhere; whether anything beyond "try again" is shown after a mistake in Repeating Mode, given the no-hints rule; what the Practice controller asks of the other parts and what it hands back; what happens when a session is interrupted or abandoned.

### 8.3 ML controller

**Purpose:** the bridge between the rest of the app and the ML engine.

Behaviour from the concept that touches this part:

- asking for the next line to repeat,
- passing on what the engine needs to learn from a player's play.

**Questions to discuss:** what triggers a request for a suggestion; when and how often training or fine-tuning happens; what the engine needs as input and returns as output; how the controller relates to the database layer; what role, if any, it plays in feeding synthetic data to the engine.

### 8.4 ML engine

**Purpose:** the review planner itself, including FSRS.

From the concept:

- it returns one line to repeat next, based on repertoire, practice history and its own past suggestions,
- it starts as a general model and is fine-tuned on one player's play,
- its parameters are trained on synthetic data from simulated players (section 7),
- it is meant to work as a general "what should I practise next?" system, with chess as the first domain.

**Questions to discuss:** what kind of model the planner is; how per-player fine-tuning works; how FSRS and the learned model relate; how a brand-new player with no history is handled; how chess-specific details are kept from leaking into a planner meant to be general.

## 9. The earlier prototype

An earlier HTML prototype of TEMPO exists. The repository holds a single-file HTML prototype, `prototype/tempo.html`, added on 2026-11-13 ([App & Practice record](topics/app-practice/app-practice.md)); no record says whether it is the same one. Everything from it that matters for the current work is recorded here.

**Settled behaviour for Repeating Mode:**

1. **Mistakes are not played out.** This follows the prototype: after a mistake, the wrong move is taken back and the player tries again. The opponent's punishment is not played out on the board. This is a deliberate difference from the official project page, which describes the punishment playing out before the position rewinds.
2. **The player cannot choose the line to review.** The model picks the line to repeat, as the official project page describes. Unlike in the prototype, the player has no way to start a review on a line of their own choosing. Learning Mode is unaffected: there the player still chooses the line to learn.

**Ideas from the prototype that may come up in discussions** (none of them decided):

- classifying wrong moves by severity (inaccuracy, mistake, blunder),
- measuring response time per move,
- turning a session into an Again / Hard / Good / Easy grade based on accuracy and speed,
- showing per-line memory values to the player,
- drilling a line from both sides of the board,
- after learning a line: redo it with guidance, redo it without guidance, or move on to the next line,
- suggesting a new line for the player to learn.

**Words team members may use from the prototype:** "learn" means Learning Mode; "practice" or "drill" means a Repeating Mode session; "Repertory" means repertoire; a "discovered" line is one the player has learned at least once.

## 10. Working guidelines for agents

- Treat sections 1–9 as context, not as a spec. The only settled points are the Repeating Mode behaviour (sections 4 and 9) and the use of synthetic clients for training data (section 7). Do not present any other design choice as settled.
  - Later decisions, recorded with their dates after this rule was written: the grading rule ([Session Grading](topics/session-grading/session-grading.md)), per-move recall ([Move recall](topics/move-recall/move-recall.md)), the Learning design ([Learning overview](topics/learning-why/learning-why.md)) and the Repeating design ([Repeating overview](topics/repeating-redesign/repeating-redesign.md)). How this rule should name them is the owner's to say.
- When a question is open, lay out options and trade-offs and flag it for team discussion.
- Use the vocabulary in section 3.
- If the official project page or any other material conflicts with this file, point out the difference instead of resolving it silently.
- Remember that the planner is meant to be general beyond chess, and that both modes feed one shared record.

## Repository map

- `.docs-kit/`: initialize the shared-kit Git submodule at the project's reviewed revision.
- `docs/site/site.toml`: site identity, source repository/ref and navigation.
- `docs/topics/home/index.md`: rendered landing page and automatic site map.
- `docs/index.md`: curated reading order and the boundary between overview pages and canonical Reference records.
- `docs/topics/app-practice/index.md`: Learning and Repeating (`learning-and-repeating.html`), the player journey and browser overview.
- `docs/topics/fsrs-memory/`: How FSRS models memory, with the record `fsrs-memory.md` and the figure generator.
- `docs/topics/study-multiplicative-memory/`, `docs/topics/study-fsrs-memory/`, `docs/topics/study-move-recall/`: one study page for each of the first three experiments. The record of a study page is the experiment's own record in `ml/experiments/`; the later experiments have a record and no page.
- `docs/topics/weight-space-programming/`: the weight-space programming concept page and its record (moved from `docs/open/` on 2026-11-26).
- `docs/topics/direction/`: What comes next; its record links each open direction to its owner.
- `docs/topics/system-architecture/index.md`: technical component and deployment boundaries.
- `docs/topics/catalog-data/index.md`: The catalog (`opening-catalog.html`), how the catalog looks today: openings, lines, lengths, first moves, tree and game counts.
- `docs/topics/catalog-shaping/index.md`: How the catalog was made (`catalog-shaping.html`), from the Lichess list to the present catalog: its sixteen rules on real lines and the result. Its record is `docs/open/catalog-rebuild.md`.
- `docs/topics/database/index.md`: Database design (`database.html`), the tables, a line's columns, line identity and how practice survives a new catalog. Its record is `docs/topics/catalog-data/catalog-data.md`.
- `docs/topics/synthetic-clients/index.md`, `docs/topics/review-dataset/index.md`, `docs/topics/fsrs-training/index.md`: producer model (FSRS hidden memory; the multiplicative model is historical), telemetry/grading contract and parameter fitting/evaluation, respectively.
- `docs/topics/session-grading/session-grading.md`: the decided session grading rule (mistake limits by line length, time bands), its rationale, implementation targets and validation plan; implemented in the app, the simulator, training and evaluation.
- `docs/topics/move-recall/move-recall.md`, `approaches.md` (page `index.md`): the decided meaning of FSRS recall (one player move), the pass-chance scheduling target, the training arms and the two per-move training approaches; implemented in the simulator, training and evaluation, and since 2026-12-07 in the app's scheduler and display.
- `docs/topics/fsrs-training/fsrs-training.md`: fitting, evaluation, accepted metric criteria and scoped historical results.
- `docs/topics/catalog-data/provenance.md`: historical opening-library classifier, inputs and side evidence within Catalog & Data.
- `docs/development/ml.md`, `ml/pyproject.toml`: install and run commands for the `tempo_ml` package.
- `ml/tempo_ml/`: catalog reader (`catalog.py`), FSRS-6 model and trainer (`fsrs/`), the synthetic-client simulator (`simulator/`: clients, hidden FSRS memory `memory/fsrs.py` with state in `memory/state.py`, recall, practice, grading, generate) and metrics (`evaluate/`); tests in `ml/tests/`.
- `ml/configs/`: generator settings for `tempo_ml` datasets.
- `ml/experiments/`: one dated folder per `tempo_ml` run; `<folder-name>.md` is its record and the record of its study page (renamed from `SUMMARY.md` on 2026-11-26), `results/` its weights and metrics, `dataset_MANIFEST.txt` where its data lives.
- `ml/data/`: generated datasets of `tempo_ml` runs, ignored by Git.
- `docs/open/OPEN.md`: unfinished-work routes.
- `docs/worklog.md`: append-only chronology.
- `.build/docs/`: ignored generated output, never source.
- `graphify-out/`: local knowledge graph of the repository built by the graphify skill (`/graphify .`), ignored by Git; it holds machine-specific interpreter and root paths and is rebuilt or updated locally.

- `frontend/`: React browser application. See [frontend ownership and scope](topics/app-practice/app-practice.md).
- `backend/`: Python application (Flask app in `web.py`), accounts (`auth.py`) and password reset email (`reset_email.py`), hosted entry point (`hosting.py`), the catalog import tool (`catalog_build.py`, settings in `catalog_rules.py`, inputs and the built catalog in `catalog_data/`), the switch of older databases to that catalog (`catalog_switch.py`), requirements, demo data, and tests in `backend/tests/`.
- `Dockerfile`: container image for Render hosting (frontend build, Gunicorn, `backend.hosting:hosted_app()`).

## Build and review

### Python backend

From the repository root:

```powershell
python -m pip install -r backend/requirements.txt
python -m backend.web
```

The server (Flask since `5be8698`; reinstall the requirements on an older environment) listens on `127.0.0.1:8000` and uses the SQLite catalog and FSRS weights in `backend/`. It also serves `frontend/dist` once `npm run build` has produced it, so the built app runs at `http://127.0.0.1:8000` without the Vite server. Google sign-in stays off until the server gets `--google-client-id` or `TEMPO_GOOGLE_CLIENT_ID`. Password reset emails stay off unless `TEMPO_RESET_FROM`, `TEMPO_GMAIL_CLIENT_ID`, `TEMPO_GMAIL_CLIENT_SECRET`, `TEMPO_GMAIL_REFRESH_TOKEN` and an HTTPS `TEMPO_PUBLIC_URL` (or Render's `RENDER_EXTERNAL_URL`) are set. The server and the terminal demo write practice history into the database they use; pass a copy with `--database` to keep the tracked `backend/tempo_demo.sqlite` unchanged. Run `.\backend\run-demo.cmd` from the repository root for the terminal demo.

Run the backend tests (session grading, accounts, first review timing and the catalog import tool; none starts the Flask server) from the repository root:

```powershell
python -m unittest discover -s backend/tests -t .
```

Build the catalog from the opening list, `backend/catalog_data/lichess_openings.tsv`, into a new file ([import tool](open/catalog-rebuild.md#6-the-import-tool)). `backend/catalog_data/catalog.sqlite` is its committed output. When the backend opens a database with another catalog, `backend/tempo_demo.sqlite` included, it gives the database this one and keeps the practice data ([catalog decision 9](topics/catalog-data/catalog-data.md#9-older-databases-are-upgraded-when-the-backend-starts)). After a change of the catalog, remake `backend/opening_walk.json` with `python -m backend.opening_walk`:

```powershell
python -m backend.catalog_build --out new_catalog.sqlite
```

With `--source backend/catalog_data/source_catalog.sqlite` it builds the app's earlier catalog, of 2026-12-08 ([unfiltered source](topics/catalog-data/catalog-data.md#unfiltered-source-not-adopted-2026-12-23)).

### Frontend development

Use Node.js 22.12 or later in the Node 22 line (or another Vite-supported release). From the repository root:

```powershell
cd frontend
npm ci
npm run dev
```

With the Python backend running, open `http://127.0.0.1:5173`. Stop the server with Ctrl+C. Run `npm run build` in `frontend/` for TypeScript checking and a production build; `npm run typecheck` checks TypeScript alone. Generated `dist/` and installed `node_modules/` are ignored. Frontend commands do not build the documentation website.

Run `npm test` in `frontend/` for the helper and sample-line tests, including memory labels, schedule grouping, variations, guided retry, castling, session grading and move counts. These are not HTTP or integrated browser tests. The local merge checks used Node.js 24.13.0; earlier records name their original environments.

### Documentation website

The project pins Documentation Kit 6.5.0. Run from the project root after
`git submodule update --init --recursive`. Use Python 3.12 or a later supported
version and Node.js for formula checking. Keep the documentation environment
separate from the application environment. On Windows:

```powershell
python -m venv .build/docs-env
.build/docs-env/Scripts/python.exe -m pip install -r .docs-kit/requirements.txt
.build/docs-env/Scripts/python.exe .docs-kit/docsite.py build --project .
.build/docs-env/Scripts/python.exe .docs-kit/docsite.py build --project . --check
.build/docs-env/Scripts/python.exe .docs-kit/docsite.py build --project . --check-reader
.build/docs-env/Scripts/python.exe .docs-kit/docsite.py lint --project . --strict
```

On POSIX, use `.build/docs-env/bin/python` for the same commands.

Several pages are generated or carry generated figures. Each generator has a
`--check` mode that fails when the file on disk differs; run them with the
application environment (they import `numpy`, `pandas`, `fsrs` or the
`tempo_ml` package) from the repository root after changing a page, its
record's numbers or their inputs:

```bash
for g in app-practice/board_figures.py catalog-data/catalog_figures.py \
         fsrs-memory/fsrs_memory_figures.py move-recall/draw_figures.py \
         session-grading/page_figures.py synthetic-clients/figures.py \
         system-architecture/build_page.py fsrs-training/build_page.py \
         study-fsrs-memory/build_page.py weight-space-programming/figures.py \
         direction/build_page.py learning-redesign/learning_figures.py; do
  python docs/topics/$g --check || echo "out of date: $g"
done
```

Each topic record says how to regenerate its page. `docs/site/site.toml`
declares this loop and the backend tests as `[[checks]]`, so
`.build/docs-env/bin/python .docs-kit/docsite.py check --project .` runs
build, strict lint, a trial publish, the page generators and the backend
tests. The checks use `$TEMPO_APP_PYTHON`, else `.build/app-env/bin/python`,
an application environment with `backend/requirements.txt` and
`ml[test]` installed.

The pre-push gate runs that command before every push. Switch it on once
per clone, in the main checkout:

```bash
git config core.hooksPath "$(git rev-parse --show-toplevel)/.docs-kit/hooks"
```

A new worktree needs `git submodule update --init .docs-kit` before its
first push. `git push --no-verify` skips the gate once. The browser check
`docs/site/checks/browser_checks.cjs` (slide faces and text size of one page
at 1600 and 390 px, with the kit's `assertSlideFaces` and `assertTextSize`;
at 390 px the text size leaves out drawing labels, which the kit's figure
rule asks to be 11 px only in a window of 1280 px or wider) is run by hand against a loopback server; it needs Node 22 and Playwright,
which the project does not install.

The kit is pinned at `f2666a3` (`v6.5.0`; 5.0.0 `25c058d` until 2026-11-25,
then 5.5.1 `e0433b4` until 2026-11-26, then 5.6.1 `b176311` until
2026-11-27, then 5.8.0 `679c4bf` until 2026-11-28, then 5.10.0 `eb9086d` until
2026-11-28, then 6.0.0 `5afd204` until 2026-11-28, then 6.1.0 `293b9f8` until
2026-11-28, then 6.1.1 `5c5a911` until 2026-11-29, then 6.2.0 `17393e9` until
2026-11-29, then 6.3.1 `d943a36` until 2026-11-30, then 6.4.0 `0898fce` until
2026-12-02); its requirements file declares
the documentation dependencies. The [worklog](worklog.md#2026-11-15-relocate-the-kit-audit)
records the interpreter and packages used for the completed audit. A fresh
machine still needs its environment installed. Manifest-hashed SVG figures
use LF checkout through `.gitattributes`; their sources and identities live
in `docs/figures/manifest.json`.

For an iteration, append `--page system-architecture` to build; this does not validate unrelated output. For browser review:

```bash
.build/docs-env/Scripts/python.exe -m http.server 8321 --bind 127.0.0.1 --directory .build/docs
```

Open `http://127.0.0.1:8321/html/system-architecture.html` through the approved browser surface. Check the listener's owner before reuse. Review wide, narrow and paired reading; inspect keyboard focus, reduced motion, no-JavaScript fallback and print. Consult the kit README for shared-engine development checks; Node.js is needed only for applicable JavaScript checks, not ordinary content builds.

## Documentation hosting

The [GitHub Pages workflow](../.github/workflows/pages.yml) checks out the pinned Documentation Kit, builds `.build/docs`, and runs strict lint before deploying. It publishes from `main`. The Pages artifact contains the generated documentation site.

`reference_listing = true` enables kit 5's automatic Reference section, as
requested on 2026-11-15. Tracked Markdown under `docs/` and `ml/experiments/` is listed there using the kit's normal eligibility rules. The
starter Guide page and its source record have been removed. Home, six
Learning pages, five Repeating pages and sixteen other pages (explanation and setup, studies,
lessons, supporting, direction; one of them hidden) form the main navigation; [the reading index](index.md#reading-order)
defines the order of the sixteen and which canonical records each overview explains. A local build or commit is
not a GitHub Pages deployment.

A repository administrator enables the workflow under **Settings → Pages → Build and deployment → Source → GitHub Actions**. Once the first deployment succeeds, the workflow's `github-pages` environment shows the live URL.

## Documentation publication choices

### Reference publication

Decided on 2026-11-15: enable the default automatic Reference listing and
remove the starter Guide. No project-specific exclusions are configured;
the build manifest lists the exact eligible sources. The prior opt-out is
superseded. The user explicitly authorized checking and publishing this change.

Decided by the owner on 2026-11-26: `reference_roots = ["docs",
"ml/experiments"]`. The Reference section lists `docs/` and the experiment
records the pages link; the root `README.md`, `AGENTS.md`, `CLAUDE.md` and
the former `deploy/README.md` are no longer published as pages.
`record_roots = ["ml/experiments"]` makes lint read those records too.

### Kit optional choices {#kit-551-optional-choices}

Adopted on 2026-11-26 at the owner's request, from the 5.1.0 to 5.5.0
migrations: the pre-push gate and `[[checks]]` (see
[documentation website](#documentation-website)), the router section that
offers the kit owner's global agent instructions in `AGENTS.md`,
`record_roots` above, and the tracked browser check with `assertTextSize`.
The deployment notes moved from `deploy/README.md` to
[docs/development/deploy.md](development/deploy.md), which clears the
conformance finding that no `README.md` may sit below the repository root.

### Source audit and topic coverage

Since the 2026-11-26 site refactor there are fifteen topic folders with a
page: the explanation topics `app-practice`, `catalog-data`, `fsrs-memory`,
`move-recall`, `session-grading`, `synthetic-clients`, `review-dataset`,
`system-architecture` and `fsrs-training`; the studies
`study-multiplicative-memory`, `study-fsrs-memory` and `study-move-recall`;
`lessons`; `weight-space-programming`; and `direction`. The original eight topics each
has a human `index.md` and scoped source-to-topic coverage in its canonical
record. Historical library provenance is a supporting Catalog & Data record;
product acceptance is `docs/open/product-backlog.md`; package setup is
`docs/development/ml.md`. The completed retraining plan is retired with its
accepted criteria and unique probe in Training and its protocol pinned in Git.
The [reading index](index.md#reading-order) names each
owner. Source inspection and successful rendering do not establish full app
acceptance, human calibration or production readiness.

The shared site engine is unchanged. Historical worklog entries preserve their
original paths; the site uses a documented date cutoff for links superseded by
this consolidation. Current record/page links are checked separately.

### Requiring formula checks on every host

The local strict lint run compiles formulas with Node and the kit's KaTeX.
`formula_check_required` remains unset, so a host without Node can skip that
check with a note. Options: require it and explicitly provision Node wherever
lint runs, or retain the kit default. Recommend requiring it for CI after the
owner agrees to that dependency. The migration's owner decision is still open;
local formula success is not a claim that every host enforces it.

## Documentation index

[Documentation reading index](index.md) · [Open work](open/OPEN.md) · [Worklog](worklog.md).
