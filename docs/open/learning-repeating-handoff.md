# Handoff: Learning and Repeating proposal pages

Update (2026-12-22): most of both designs runs in the app since 2026-12-15
(`9fae912`), and Repeating was accepted on 2026-12-14; the
[plan's status](learning-repeating-redesign.md) says what is left. The rest of
this handoff is as written earlier.

Status (2026-12-09): **the Learning design is accepted as a future
specification, not implemented.** Priyaaaanshu (team member) asked on
2026-12-09: "now we have to make it official". The seven Learning topic
records, starting at the
[Learning overview](../topics/learning-why/learning-why.md), are now the
reference; where this handoff differs from them, the records hold. Repeating
is still a proposal pending team confirmation. Nothing in the app changes.

Earlier status: **proposal pending team confirmation.** This
file hands the documentation work over to a teammate and their agent. It
summarises what the owner (Bogdan) decided in chat between 2026-11-30 and
2026-12-02.

Read `AGENTS.md` first and follow its routes. The agents' build plan for the
redesign is [learning-repeating-redesign.md](learning-repeating-redesign.md).
That plan says not to start building the app until the team confirms. This
handoff only covers the documentation pages.

## 1. Do not modify

**Superseded on 2026-12-09.** Priyaaaanshu's request of 2026-12-09 to make
the Learning design official covers all seven Learning pages, including
`learning-why/index.md` and its figures: they are rewritten from their
records. The freeze below applied before that request.

- **`docs/topics/learning-why/index.md`** ("Why Learning works the way it
  does") is finished and agreed with the owner. Do not change its text,
  slides, order or figures. Its figures come from `learning_figures.py`
  (`memory-chart`, `mainline-tree`, `journey`). Do not change those functions
  either, unless the owner asks. The owner had it changed on 2026-12-07 for
  the decisions below (default batch order, limits as suggestions); treat
  that version as final too.
- Do not refer to, or compare with, the **current** Learning and Repeating
  modes on any page. The pages describe the proposed design on its own terms.

## 2. Working rules the owner asked for

- **Audience:** someone new to chess and to TEMPO. Explain every base concept
  in plain words the first time it appears, especially on the first slide of
  each page: opening, line, main line, variation, batch, review, your side,
  and chess notation.
- **Diagrams:** use one only where it helps people understand. Use real
  diagrams and charts that carry information, not text placed in boxes.
- **App screens:** draw mockups labelled "Mockup · proposed, not built ·
  sample content". No screenshots.
- **Proposal labels:** every page keeps `page_only = "proposal under
  discussion"` and the orange Proposal banner on its first slide. Since
  2026-12-09 this holds only for the Repeating page: the Learning pages
  explain their records and say once that the app does not work this way
  yet.
- **Commits:** commit only when the owner asks. Never push; the owner pushes
  himself.

## 3. What exists

### Pages (nav group "Learning" in `docs/site/site.toml`)

| Order | Page | Source | State |
|---|---|---|---|
| 1 | How does Learning mode work? | `docs/topics/learning-why/index.md` | Rewritten from its record on 2026-12-14 (`c81b4ed`) |
| 2 | An opening is a tree | `docs/topics/learning-opening-tree/index.md` | Rewritten from its record on 2026-12-14 (`c81b4ed`); shortened to three chapters on 2026-12-23 |
| 3 | Your repertoire | `docs/topics/learning-repertoire/index.md` | Rewritten from its record on 2026-12-14 (`c81b4ed`) |
| 4 | Batching (slug `learning-redesign`) | `docs/topics/learning-redesign/index.md` | Rewritten from its record on 2026-12-14 (`c81b4ed`) |
| 5 | How popularity is measured | Merged into `docs/topics/learning-redesign/index.md#popularity` (record kept at `docs/topics/learning-popularity/learning-popularity.md`) | Merged on 2026-12-16 |
| 6 | Studying a batch | `docs/topics/learning-study/index.md` | Rewritten from its record on 2026-12-14 (`c81b4ed`) |
| 7 | When you can start more | `docs/topics/learning-more/index.md` | Rewritten from its record on 2026-12-14 (`c81b4ed`) |
| – | Repeating: proposed redesign | `docs/topics/repeating-redesign/index.md` | Replaced on 2026-12-14 (`8934ba2`) by a Repeating group: this page is its overview, with four more pages |

The slug of "Batching" stays `learning-redesign` so that older links still work.

The old page `learning-and-repeating.html` is still built but hidden from the
navigation.

### Figures and styles

- `docs/topics/learning-redesign/learning_figures.py` fills every
  `<!-- fig:NAME --> … <!-- /fig -->` region on the seven Learning pages.
  - Run `python docs/topics/learning-redesign/learning_figures.py` to write the
    figures, and the same command with `--check` to compare only. The
    generator check in `site.toml` runs `--check`.
  - It reuses the boards from `docs/topics/app-practice/board_figures.py` and
    checks lines 982–996 (Alekhine Defense) of the catalog before the
    2026-12-08 rebuild, in
    `backend/catalog_data/source_catalog.sqlite`.
  - Figures:
    - Boards: `board-start`, `board-white`, `board-you`, `board-show`,
      `board-fade`, `board-wrong`.
    - Graphs: `alekhine-static` and `alekhine-explorer` (the interactive
      graph, driven by `docs/site/components/batch-explorer.js`).
    - Charts on the Batching page: `caro-batches` (invented percentages,
      labelled as such) and `batch-count` (lines 993 and 990).
    - Charts on the Why page: `memory-chart` (an illustration, not data),
      `mainline-tree` (real 365chess counts) and `journey`.
    - Charts on the Studying page: `study-calendar` and `help-steps`.
- All styles live in `docs/topics/learning-redesign/learning-redesign.css`.
  Class prefixes are `lx-`, `lj-` (journey) and `lr-` (boards).

### Building and checking

The documentation kit needs Python 3.12. On the owner's machine the venv is
`$HOME/docs312`.

```
python .docs-kit/docsite.py build --draft
python .docs-kit/docsite.py lint --strict --draft
python .docs-kit/docsite.py build --draft --check-reader
```

`--draft` is needed until the new pages are committed. Check new figures at
1440 px and 390 px wide. Keep labels at 11 px or larger; wide charts scroll
sideways on a phone.

## 4. The agreed design (still a proposal)

**Learning superseded on 2026-12-09** by the seven Learning topic records.
Known differences from the summary below, resolved there: an opening is
learned from its family side only; the next batch is prepared only when the
player taps "Learn a new batch"; in study sessions 2 and 3 the right move is
shown at once and the line goes on, with the mistakes shown again when the
line ends; a forced relearn is recorded; a position is the board; the main
line follows "Book, then masters"; the rebuilt catalog names a "Main Line" in
18 of 72 families, not 29 of 82.

### Learning

- **Repertoire:**
  - Changed on 2026-12-07: an opening is learned from its family's side
    only (owner: "option B use family side only"); R24 is dropped. The
    earlier design let you choose your side, with the other side a separate
    repertoire entry. The Repertoire page (`learning-repertoire/index.md`)
    still shows that side choice and its mockup; the owner asked to fix the
    page once everything is discussed and the work is ready to implement.
- **Opening graph:** each opening is drawn as a graph of named lines. Labels
  say "move N: White chooses" or "move N: you choose one".
  - Where it is your move, you keep exactly one move.
  - Where it is the opponent's move, you may prepare any number of replies.
- **Batches:**
  - A batch holds about **15 new moves**, a recommendation: above it the app
    warns, but never blocks. Only your own moves count, and a move shared by
    several lines counts once.
  - The first suggested batch is the **main line**. This is a suggestion; you
    can change it.
- **Batch order** (changed by the owner on 2026-12-07):
  - **Default:** the main line first, then a plain depth-first walk of the
    opening's tree: after a branch is finished, go back to the nearest
    opponent turn with an uncovered move. Needs no game counts.
  - **Option (a player setting):** the earlier popularity order. Best-first by
    reach, the product of the opponent's move shares along the line (your own
    moves count as 100%), staying in the main branch until the remaining
    candidates there are under **5%**, then the whole opening.
  - Which line is each opening's main line is open: the catalog names one in
    29 of 82 families.
  - When the next candidate would go over 15 new moves, the suggestion stops.
    This rule was suggested, not agreed.
- **Batch rules:**
  1. One own move per position.
  2. Any number of opponent moves.
  3. No gaps.
  4. (Recommendation, not a rule) about 15 new moves; a warning above it.
- **Popularity (for the option only):**
  - One measure over all ratings, from game counts by move sequence; the data
    team provides the counts. Rating bands may come later.
  - Leaving out bullet games was suggested, not agreed.
  - Real example counts from 365chess, used on the pages:
    - After `1.e4 c6` (147,559 games): `2.d4` 79.2%, `2.Nc3` 7.7%,
      `2.Nf3` 4.8%, `2.c4` 4.1%.
    - After `2.d4 d5` (113,391 games): `3.e5` 29.9%, `3.Nc3` 29.3%,
      `3.exd5` 26.5%, `3.Nd2` 12.6%.
- **Study sessions:** three sessions on different days, strongly recommended within four days (not a hard constraint).
  - Session 1 (day 0): show the moves, then less help (an arrow only after a
    mistake), then recall alone, until each line is correct once.
  - Session 2 (day 1 or 2) and session 3 (day 2 or 3): recall only. Mistakes
    are shown at the end of the line.
  - The schedule is lenient: after a pause, the sessions already done still
    count and finishing the remaining ones within four days from the return is recommended.
  - Extra practice is allowed, but only one session per day counts.
  - The first line of a session starts at move 1; every later line starts
    from the last point it shares with the line before.
  - All study moves are saved, but they do not feed FSRS (option 1). Using
    them later is a question for the ML team.
  - In the show step of session 1 the player can step back and forward
    through the moves already shown, only to look at them again; nothing is
    replayed or graded (owner, 2026-12-07).
- **Starting more:** suggestions only, never prohibitions (owner,
  2026-12-07). Each shows one warning with two choices.
  - The app never prompts you to start something new; the next batch is
    simply prepared.
  - Suggested: one batch at a time per opening.
  - Suggested: at most **3 openings in study** at once; openings that are
    only in Repeating do not count.
  - Suggested: do overdue reviews before the next batch of that opening.
- **Repertoire** (owner, 2026-12-07): it shows what you learned, what needs
  reviewing and what needs relearning, and suggests nothing new. Reviews start
  per opening ("Review opening"). Inside an opening every learned line is
  shown on the tree with only its predicted pass chance; tapping it opens a
  small menu with "Relearn" and "Review" (that line alone). The moves are
  never shown in the repertoire. Relearn is one short session like
  session 1, not recorded (no review, no FSRS, no change of due date). A new
  batch is prepared and shown on the graph only after "Learn a new batch".

### Repeating

- **What is due:** FSRS schedules each line separately, as the planner does
  today. The app groups due lines by opening, most due opening first and most
  urgent line first.
- **Reviewing early:** any opening can be reviewed at any time; early reviews
  follow the FSRS rules.
- **During a review:**
  - Moves shared with another line count as recalled.
  - No hints; corrections come after the review.
- **Failed lines:**
  - A failed line comes back soon.
  - **Two fails in a row** lead to one study session like day 0 (show, less
    help, recall).

### Tunable values

| Setting | Value |
|---|---|
| `BATCH_CAP` | 15, recommended |
| `MAIN_BRANCH_THRESHOLD` | 5%, popularity option only |
| `MAX_OPENINGS_IN_STUDY` | 3, suggested |
| `STUDY_SESSIONS` | 3 |
| `STUDY_WINDOW_DAYS` | 4 (strongly recommended) |
| `FAILS_TO_RESTUDY` | 2 |

The pages label all of these as starting values.

## 5. Next work

1. **Repeating group of pages.** Build it like the Learning group, with its
   own nav group. The existing Repeating page is to be replaced by this
   group.
   - A first page on why Repeating works the way it does, for newcomers, with
     useful diagrams.
   - A short explanation of **FSRS** with visualisations and **calendars
     showing due reviews**.
   - A **calendar page**: the app calendar shows each opening's next review
     date and a **forgetting date**, the date the chance of passing drops
     below about **60%**. For now this is only in the app calendar.
   - Pages on review order, the review session, and grading and forgetting.
     Summarise the existing FSRS, move-recall and grading pages
     (`fsrs-memory.html`, `move-recall.html`, `session-grading.html`) and
     link to them.
   - Remove the link from `repeating-redesign` to the old
     `learning-and-repeating.html`.
2. Add the calendar and forgetting-date feature to the
   [plan](learning-repeating-redesign.md). It is not in the plan yet.
3. **Optional, owner to decide:**
   - Draw the Black-side boards from Black's side; today all boards are seen
     from White.
   - Lay the journey figure on the Why page out as three steps over two. That
     figure is part of the frozen page, so ask the owner first.
4. Keep `docs/worklog.md` up to date. The entry dated 2026-12-02 covers the
   Learning group.

## 6. State of the repository at handoff

- The local branch is `main`, at `1f88997` plus uncommitted changes:
  - the seven Learning pages;
  - `learning_figures.py`;
  - the CSS;
  - `site.toml`;
  - the home page, the Repeating page, the plan and the worklog.
- They must be committed and pushed by the owner before a teammate can pull
  them.
- A private preview of the Learning pages is published as an artifact, owned
  by the owner.
