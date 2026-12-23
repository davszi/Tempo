# Worklog

Append-only chronology, newest entries first. Keep detailed evidence in its producing experiment or topic.

## 2026-12-23 Check four pages against the catalog and the code

At the owner's request, every statement of [An opening is a tree](topics/learning-opening-tree/index.md), [The catalog](topics/catalog-data/index.md), [How the catalog was made](topics/catalog-shaping/index.md) and [Database design](topics/database/index.md) was checked: the numbers by a separate count from the database and by a fresh build, which gave the committed catalog row for row; the rest against the code, the records and Git. Historical decisions were compared with the records only. Corrected:

- **An opening is a tree:** the app still refuses a second own move at one position; the second chapter said it only warns. The lines of an opening do not always start with the same move: in 16 of the 67 openings with more than one line they do not.
- **The catalog:** 1…c5 has 169 lines, and 165 of them are Sicilian.
- **How the catalog was made:** the Caro-Kann today has 6 rows without a parent, not one tree. A generated heading is also called "after" a move when its lines share only the name of the row above.
- **Database design:** 657 merged lines have a stored route and 86 have none. Of the lines to learn, five pairs in different families have the same moves today; the page gave the number of an earlier analysis. One practice table refers to a family, not to a line.

No application code changed.

Checks: every step of `docsite.py check` in UTF-8 mode on Windows, run in parallel parts; the changed chapters viewed at 390 and 1400 px. The formula check and the frontend tests were skipped, because Node.js was not found. Commit hash assigned by the landing commit.

## 2026-12-23 Remove the game-count chapter from The catalog

At the owner's request, [The catalog](topics/catalog-data/index.md) no longer has the chapter that compared master and online games, which the entry below had redrawn. The numbers stay in the [record](topics/catalog-data/catalog-data.md#sizes-lengths-first-moves-and-games), and `catalog_figures.py` still checks the main ones. No application code changed.

Checks: every step of `docsite.py check` in UTF-8 mode on Windows, run in parallel parts. The formula check and the frontend tests were skipped, because Node.js was not found. Commit hash assigned by the landing commit.

## 2026-12-23 Compare master and online games by share

The owner found that the game-count chapter of [The catalog](topics/catalog-data/index.md) made little sense, because the two databases differ so much in size. Its figure now shows how often a game reaches each line, as a share of all games in each database, instead of raw counts. By share, 1,106 of the 1,466 lines are more common among masters. The numbers are in the [record](topics/catalog-data/catalog-data.md#sizes-lengths-first-moves-and-games). No application code changed.

Checks: `docsite.py check --project .` in UTF-8 mode on Windows; the chapter viewed at 390 and 1400 px in its dark theme. The formula check and the frontend tests were skipped, because Node.js was not found. Commit hash assigned by the landing commit.

## 2026-12-23 Count the problems on the whole opening list

The owner found Figure 2 of [How the catalog was made](topics/catalog-shaping/index.md) outdated: it counted the 1,889 lines of the shortened list. The figure, its table and the counts in the chapters of CR4, CR5, CR6, CR8, CR10, CR13 and CR16 now come from the whole list the catalog is built from. A new script, `findings.py` in `evidence/unfiltered-source`, makes the counts and first reproduces those of 2026-12-08; both are in the [catalog record](topics/catalog-data/catalog-data.md#unfiltered-source-not-adopted-2026-12-23). The table's example of a short line was the Hillbilly Attack, which is only the start of a longer line; it is the Edinburgh Variation now. No application code changed.

Checks: `docsite.py check --project .` in UTF-8 mode on Windows; the changed chapter viewed at 390 and 1400 px in its dark theme. The formula check and the frontend tests were skipped, because Node.js was not found. Commit hash assigned by the landing commit.

## 2026-12-23 Show today's result on "How the catalog was made"

The owner found the results chapter outdated: it ended at the 1,243 lines of 2026-12-08. [The page](topics/catalog-shaping/index.md) now ends with every step from the 3,865 named lines to today's 1,466, and with the Caro-Kann Defense before the rebuild and today. The owner kept all chapters and drawings of the rules; the drawing of CR12 now shows the counts of today's build.

Gone from the page are the results of 2026-12-08, the chapter on the whole opening list, the Scotch Game and the list of decisions. They stay in the [rebuild record](open/catalog-rebuild.md#4-results), sections 4 and 7, and in the [catalog record](topics/catalog-data/catalog-data.md#unfiltered-source-not-adopted-2026-12-23), which gains the steps of the present build. No application code changed.

Checks: `docsite.py check --project .` in UTF-8 mode on Windows; the page viewed at 390 and 1400 px in its dark theme. The formula check and the frontend tests were skipped, because Node.js was not found. Commit hash assigned by the landing commit.

## 2026-12-23 Split the database and catalog pages into three

At the owner's request, the two pages "The database" and "The catalog" are three, each with one question; the rules, the data and the application code are unchanged.

- **[The catalog](topics/catalog-data/index.md)** shows how the catalog looks today. New are the figures of its size, line lengths, first moves, extended lines and game counts, and a table of all 101 openings; the figure of opening sizes now counts lines to learn instead of stored rows. The numbers are in the [record](topics/catalog-data/catalog-data.md#sizes-lengths-first-moves-and-games).
- **[How the catalog was made](topics/catalog-shaping/index.md)** is a new address, `catalog-shaping.html`. It takes the way from the Lichess list to the catalog, the findings, the rules, the results and the decisions. The chapters on the Caro-Kann and the Scotch are one chapter now, the Scotch drawings in a fold.
- **[Database design](topics/database/index.md)** keeps `database.html`: tables, the columns of a line, practice rows, identity, line IDs and how practice moves to a new catalog.

Links in the documentation point at the new places. Links from outside to a rule on `opening-catalog.html#…` now open the top of The catalog.

Checks: `docsite.py check --project .` in UTF-8 mode on Windows; the three pages viewed at 390 and 1400 px in their dark theme. The formula check and the frontend tests were skipped, because Node.js was not found. Commit hash assigned by the landing commit.

## 2026-12-23 Shorten "An opening is a tree" to three chapters

At the owner's request ("Shorten it"), [the page](topics/learning-opening-tree/index.md) keeps its chapters on the tree and on who chooses at a split. Its five chapters on the catalog (where lines come from, branch names, last moves, move orders, extended lines) repeated the database and catalog pages; they are now one short chapter, "What the catalog's lines are", that links there. Figures 3 to 7 and their styles are gone. The facts and examples stay in the [record, sections 8 and 9](topics/learning-opening-tree/learning-opening-tree.md#8-the-catalog-facts-a-learner-meets), and `check_tree_facts` in `learning_figures.py` still checks them against the catalog on every run. No application code changed.

Checks: `docsite.py check --project .` in UTF-8 mode on Windows; the page viewed at 390 and 1400 px in its dark theme. The formula check and the frontend tests were skipped, because Node.js was not found. Commit hash assigned by the landing commit.

## 2026-12-23 Settle the four questions after the catalog switch

The owner decided the questions the switch had left open ([catalog rebuild, section 7](open/catalog-rebuild.md#7-decisions)): holders of lines 451 and 1235 are simply asked the new moves, the default suggestions keep the catalog order, all main lines stay, and the 27 openings new to the app go to the end of the Specialist group in Learning. Only the last one changes the app: `frontend/src/data/openingDifficulty.json` now ranks each of the 101 openings once, so no opening is listed under "Unranked".

Checks: a script compared the list with the catalog; `docsite.py check --project .` in UTF-8 mode on Windows. The frontend tests and build and the formula check were skipped, because Node.js was not found. Commit hash assigned by the landing commit.

## 2026-12-23 Show the catalog of the whole opening list on the pages

The site pages and their figures now describe the catalog the app reads since the switch below: 2,262 lines in 101 openings, 1,466 of them learnable. No backend code, data or rule value changed. Main was merged first (`de985ea`).

- **The database** draws the path without the length filter, 3,865 named lines to 2,262, and the app's present tables. **The catalog** keeps the results and decisions of the rebuild of 2026-12-08 as dated history and has a new last chapter on the whole list, with a new Figure 27; the decision board is now Figure 28.
- **Learning and One review** take their trees, batches and counts from `backend/tempo_demo.sqlite` and `main_lines.csv`. The suggested first batches of the examples are unchanged. Batch 2 of the Caro-Kann now meets 3.e5 with the Botvinnik-Carls Defense, so the repertoire example shows it and the Maróczy Gambit instead of the Van der Wiel and Short lines.
- **Grading a review:** 1,176 lines allow one mistake and 290 allow two. The averages over the learnable lines come from the script of 2026-12-09 on the present lengths: Again in 31.6% of reviews at a per-move recall of 0.9, before 32.1% ([record, section 8.6](topics/session-grading/session-grading.md#86-the-current-rule-in-numbers-design-arithmetic)).
- **Home, What comes next, Fitting FSRS weights, Per-move recall and How the app is built** state the present numbers, and the last one that a database with an earlier catalog is moved to the present one at the start.

Seen and left: some older figures have labels under 10 px at a width of 390 px, most of all in How the app is built, Grading a review and The catalog; they had the same size before.

Checks: `docsite.py check --project .` in UTF-8 mode on Windows and every page generator's `--check`; every changed page measured at 390 and 1400 px in its dark theme, its changed figures viewed. The formula check was skipped, because Node.js was not found. The frontend tests and the ML tests were not run. Landed in `de985ea`, `dd58a9e`, `326bef2`, `269002e` and the commit of this entry.

## 2026-12-23 Switch the app to the catalog of the whole opening list

The owner decided it after reading the new learnable lines: "Switch the app". The app now has 2,262 lines in 101 openings, 1,466 of them learnable, instead of 1,962 in 72 with 1,243. The owner was told that this accepts the recorded sides of the new openings, four less certain ones included (East Indian Defense and Wade Defense Black, King's Knight Opening and Yusupov-Rubinstein System White), and asked for no change. Rule values and the choice of lines are unchanged.

- **Import tool:** its default source is the whole opening list, and one pair of count files holds all counts. The built catalog is tracked as `backend/catalog_data/catalog.sqlite`; the app's database of 2026-12-08 stays as `catalog_2026-12-08.sqlite`.
- **Older databases** move to the new catalog when the backend starts, in one transaction, and keep all practice data (`backend/catalog_switch.py`; [catalog decision 9](topics/catalog-data/catalog-data.md#9-older-databases-are-upgraded-when-the-backend-starts)). Progress on line 451 goes to 429 and on 1235 to 1260 with its schedule unchanged. The hosted app uses the same path; the image was not built.
- **Main lines and walk:** the 72 earlier openings keep their main lines; the rule named the 29 new ones without network requests ([record](topics/learning-redesign/evidence/main-lines/main-lines.md#the-catalog-of-2026-12-23)). `backend/opening_walk.json` is remade.
- **Pages** still describe the catalog of 2026-12-08; their scripts read that file by name. No page or figure was changed.
- **Open** ([list](topics/catalog-data/catalog-data.md#open-questions)): how holders of 451 and 1235 meet moves they never saw, 21 earlier lines the default suggestions now leave out, the rank of 27 new openings, and eight main lines the rule would change.

Correction: the comparison script said the newer counts fill empty counts on five headings of the earlier catalog; it is six (1078, 4049, 4050, 4060, 4073, 4074).

Checks: `docsite.py check --project .` in UTF-8 mode on Windows (build, strict lint with 0 warnings, trial publish, page generators, 154 backend tests: 27 added, 7 removed or replaced); 118 ML tests; `compare.py --check`; copies of seven historical databases upgraded with every event and progress row kept; the app of `06038ee` and then this one run over HTTP on one database copy (learning list, a line that came back, a full session, a former holder of 451). Skipped: frontend tests and build and the formula check, because Node.js was not found, and the Docker image. Landed in `b45412e`, `e9127de` and the commit of this entry.

## 2026-12-23 Correct the 47 smaller contradictions across the docs

At a project member's request, the medium and small conflicts of the audit at `f353d09` are corrected in the records and their pages. No application code changed. What the documents now agree on:

- **Learning figures:** the Caro-Kann walk and popularity trees and the suggested Alekhine batch 2 are computed from the catalog; batch 2 has 12 of 15 new moves. The example repertoire shows a failed line with Relearn only, and the review drawing no longer says "not in the app yet".
- **Catalog and database:** five catalog and practice tables plus three study tables; 72 families, 16 learnable lines with lines below them, 234 Sicilian lines, rebuilt on 2026-12-08.
- **Grading and simulator:** the pass chance example under the rule of 2026-12-09 is 0.890776, with the older value dated; the validation plan has five steps; the multiplicative memory left the code on 2026-11-17.
- **Entry pages and routes:** the page counts, the generator list and the status of settled items.

Left for the owner: the wording of the rule in [project context](PROJECT_CONTEXT.md) that later decisions changed, the catalog questions still marked open in the [catalog record](topics/catalog-data/catalog-data.md), and the audit's four uncertain findings.

Checks: documentation build, strict lint, trial publish, every page generator's `--check` and the backend tests, in UTF-8 mode on Windows; the redrawn figures viewed at 390 and 1600 px in their dark theme. The formula check and the frontend tests were skipped, because Node.js was not found. The app was not run. Commit hash assigned by the landing commit.

## 2026-12-23 Correct fifteen statements that contradicted each other across the docs

At a project member's request ("Fix the 15"), the serious conflicts found by a read-only audit of all pages and records at `f353d09` are corrected. No application code changed. What the documents now agree on:

- **Weights and scheduling:** the team chose the app's weights on 2026-12-11 and 12, they were refitted under the rule of 2026-12-09, the app schedules by per-move recall since 2026-12-07, and longer lines come back at a higher recall.
- **Learning and reviewing:** a line can be reviewed before its first due time since `e457481`; Start review opens the opening with the most due lines; lines join Repeating after a batch's three study sessions; a review shows no hint after a mistake; the mistake limits are 1 up to 8 moves and 2 from 9.
- **Decided, not built:** playing every line of a study session from move 1. The app still always rewinds to the branch point.
- **Simulator and catalog:** one retry per move, 1,243 learnable lines read, 1,962 lines in 72 families, sibling branches in catalog order, and an import tool that exists since 2026-12-08.

The review drawings of [How the app is built](topics/system-architecture/index.md) now show the requests the browser sends, `/api/repertoire` and `/api/review/opening`; `/api/review` remains for the terminal demo and tests. The audit's 47 smaller conflicts are handled separately, and four need a person's decision.

Checks: documentation build, strict lint, trial publish, every page generator's `--check` and the backend tests, in UTF-8 mode on Windows; changed pages viewed at 390 and 1600 px in their dark theme. The formula check was skipped, because Node.js was not found; no formula was added or changed. The behaviour was read in the source; the app was not run. Commit hash assigned by the landing commit.

## 2026-12-23 Drop 37 lines from the unfiltered candidate catalog (not adopted)

The owner read the 262 new learnable lines of the candidate and chose to drop the 37 that no longer play the move they are named after. The candidate now has 2,262 lines in 101 families, 1,466 of them learnable; before the drop it had 2,311 in 104 with 1,503. The app's catalog is unchanged, and its own 55 lines with a changed last move stay.

- **How:** `OWNER_DROPPED_LINES` in `backend/catalog_rules.py` lists the lines with the name and moves the owner saw; the import tool drops them after growth and before CR14, and stops when a listed line differs.
- **Effect on the rest:** Hungarian Opening, Kangaroo Defense and Polish Defense leave, 12 headings go, and the four lines merged into dropped ones go with them. No other line changes its moves, name or learnability ([Catalog & Data](topics/catalog-data/catalog-data.md#unfiltered-source-not-adopted-2026-12-23)).

Checks: the 37 IDs match the owner's definition; two builds from tracked inputs gave identical files; the build from `source_catalog.sqlite` still equals the app's catalog; `compare.py --check`; `docsite.py check --project .` in UTF-8 mode on Windows (build, strict lint with 0 warnings, trial publish, page generators, 132 backend tests, 2 of them new). The formula check was skipped, because Node.js was not found. No page or figure was changed. Commit hash assigned by the landing commit.

## 2026-12-23 Build the unfiltered candidate catalog (not adopted)

With the online counts fetched through the owner's Lichess token, the build that the entry below left waiting now runs: the whole opening list gives 2,311 lines in 104 families, 1,503 of them learnable, against 1,962 in 72 with 1,243 today. The app's catalog, the earlier count files and every rule value are unchanged.

- **Existing learnable lines:** 1,241 of 1,243 keep their moves, name and side; lines 451 and 1235 merge into restored lines.
- **Restored lines:** 262 of the 1,146 become learnable and 216 headings. [Catalog & Data](topics/catalog-data/catalog-data.md#unfiltered-source-not-adopted-2026-12-23) has the full comparison, the effect of the lower CR12 bar at 3 own moves and the rebuild commands.
- **Counts:** 2,642 master and 1,356 online counts were added in `masters_unfiltered.json` and `online_unfiltered.json`. `--fetch` now saves every 20 counts, sends a neutral User-Agent and never passes the token to another host.
- **Evidence:** `compare.py` and `comparison.json` replace `settled.py` and `settled.json`, which described the state without online counts and stay in Git at `10671f3`.

Checks: two builds from tracked inputs gave identical files; `compare.py --check`; `docsite.py check --project .` in UTF-8 mode on Windows (build, strict lint with 0 warnings, trial publish, page generators, 130 backend tests, 2 of them new). The formula check was skipped, because Node.js was not found. No page or figure was changed. Commit hash assigned by the landing commit.

## 2026-12-23 Say on the synthetic players page that reviews start at move 1

With a project member's approval, [Synthetic players](topics/synthetic-clients/index.md#session-walkthrough) and its [record, section 6](topics/synthetic-clients/record.md#specification-versus-implementation) now say that a simulated review always starts at the line's first move, while the app can start a line part-way after shared moves. Until now only the grading record and page said so. The open item stays in the [session grading record, section 6.9](topics/session-grading/session-grading.md#69-part-way-lines); no code changed.

Checks: documentation build, strict lint with 0 warnings, trial publish, every page generator's `--check` and 125 backend tests, in UTF-8 mode on Windows; the changed paragraph viewed at 390 and 1600 px in the page's dark theme. The formula check was skipped, because Node.js was not found; no formula was added or changed. Commit hash assigned by the landing commit.

## 2026-12-23 Build a catalog source without the length filter (not adopted)

At the owner's request, `backend.catalog_build --from-list` writes a source with all 3,865 lines of the Lichess opening list, grouped as before into 125 families; the filter had left 2,719 lines in 82. The rebuild rules are unchanged, and so are the app's catalog and `source_catalog.sqlite`.

- **No candidate catalog yet:** the build needs online-games counts for the restored lines, and the Lichess explorer answers 401 without a personal token. 404 positions are missing to decide which lines are played enough and at least 144 more to grow lines. No count was guessed.
- **Added:** the opening list from `825e9d8`, 1,811 master counts in `masters_unfiltered.json` (`masters.json` is untouched), and the sides of 22 restored families from the historical labels, which the owner has not confirmed.
- **Settled so far:** [Catalog & Data](topics/catalog-data/catalog-data.md#unfiltered-source-not-adopted-2026-12-23) says what happens to the restored lines and to existing ones without the missing counts. The typical master count at 3 own moves falls from 177 to 16.5.

Checks: with the filter switched back on, the step reproduces `source_catalog.sqlite` and the build reproduces the app's catalog; `docsite.py check --project .` in UTF-8 mode on Windows (build, strict lint with 0 warnings, trial publish, page generators, 128 backend tests, 5 of them new). The formula check was skipped, because Node.js was not found. No page or figure was changed. Commit hash assigned by the landing commit.

## 2026-12-23 Keep the catalog's counts in the catalog record

With a project member's approval, [section 8 of the opening tree record](topics/learning-opening-tree/learning-opening-tree.md#8-the-catalog-facts-a-learner-meets) no longer repeats the numbers of openings, sides and learnable lines or the lengths of lines. It links the [catalog shape](topics/catalog-data/catalog-data.md#catalog-shape-after-the-rebuild-2026-12-08), which already states them, and keeps what Learning does with the catalog and the page's examples. One sentence of [An opening is a tree](topics/learning-opening-tree/index.md) now names both records; the page's numbers and figures are unchanged.

Checks: documentation build, strict lint with 0 warnings, trial publish, every page generator's `--check` and 125 backend tests, in UTF-8 mode on Windows; the changed sentence viewed at 390 and 1600 px in the page's dark theme. The formula check was skipped, because Node.js was not found; no formula was added or changed. Commit hash assigned by the landing commit.

## 2026-12-23 Keep only open items in the grading page's list

With a project member's approval, the list under "What remains open" on [Grading a review](topics/session-grading/index.md#next) shows open items only. Three finished rows are gone; the [record](topics/session-grading/session-grading.md#6-open-items) keeps their content: the memory update after a passed review with mistakes (6.1), the weights trained under the rule (6.10) and the practice replay before the next line (6.11). The part of the weights row that is still open, `w17 = 0` before the next refit, has its own row.

Checks: documentation build, strict lint with 0 warnings, trial publish, every page generator's `--check` and 125 backend tests, in UTF-8 mode on Windows; the page viewed at 390 and 1600 px in its dark theme. The formula check was skipped, because Node.js was not found; no formula was added or changed. Commit hash assigned by the landing commit.

## 2026-12-23 Ignore practice replays when the next line starts

At a project member's request ("Fix the replay"), an opening's next line now starts from the last graded review, not from a practice replay of it. Before, a clean replay after an Again let the next line skip the moves the player had just failed: in the reproduced case it started at half-move index 24, now at 0. A mistake in a replay no longer brings back cleanly played moves either.

- **Code:** `PracticeController` keeps the last graded review (`graded`) apart from the last ended one (`ended`), which still serves replays, also a replay of a replay. No endpoint or stored data changed.
- **Tests:** two new ones in `backend/tests/test_learning_batches.py`, both failing before the change.
- **Records:** [session grading, sections 4.3 and 6.11](topics/session-grading/session-grading.md#611-a-practice-replay-moves-the-next-lines-start), the page Grading a review, and the open-work route.

Checks: documentation build, strict lint with 0 warnings, trial publish, every page generator's `--check` and 125 backend tests, in UTF-8 mode on Windows. The formula check was skipped, because Node.js was not found. The app was not played in a browser. Commit hash assigned by the landing commit.

## 2026-12-23 Correct the open items of the grading rule

At a project member's request, every open item on [Grading a review](topics/session-grading/index.md#next) was compared with the code and experiments at `3f44a63`; the outdated ones are corrected in the [record](topics/session-grading/session-grading.md#6-open-items), the page and the open-work route.

- **Guided Learning:** settled in the app since study was accepted as not feeding FSRS (R17, 2026-12-09); open in the simulator only.
- **Validation plan:** the pass-rate half of check 1 ran in the 2026-12-09 refit on simulated players. The page What comes next and its record say so too.
- **8-move dip:** against 9-move lines it holds only below a per-move recall of about 0.909, not where lines come due.
- **Weights:** the page now names the `w17 = 0` question to settle before the next refit.
- **New open item:** a clean practice replay after an Again lets the opening's next line skip the failed moves (section 6.11). Reproduced by the [2026-12-23 script](topics/session-grading/evidence/2026-12-23-known-weaknesses/known_weaknesses.py); the fix is proposed, not decided, and no app code changed.

Checks: documentation build, strict lint with 0 warnings, trial publish, every page generator's `--check` and 123 backend tests, in UTF-8 mode on Windows; the 2026-12-23 script; Grading a review viewed at 390 and 1600 px in its dark theme, with no sideways overflow. The formula check was skipped, because Node.js was not found, and the local preview did not draw formulas; no formula was added or changed. No simulation, training or browser session of the app was run. Commit hash assigned by the landing commit.

## 2026-12-23 Split the database and catalog page in two

At a project member's request, the page "The database and the catalog rebuild" is now two pages: [The database](topics/database/index.md) with its first seven chapters, at the new address `database.html`, and [The catalog](topics/catalog-data/index.md) with the other twenty, at the existing address `opening-catalog.html`.

- **Text:** chapters moved unchanged, except the sentences that said what the page holds, a short introduction in the catalog page's first chapter, and links that now cross between the pages. The catalog page numbers its figures 1 to 27, formerly 9 to 35.
- **Addresses:** outside links to one of the seven moved chapters, such as `opening-catalog.html#provenance`, now open the catalog page without finding the chapter. Every link inside the repository points to the right page.
- **Generator:** `catalog_figures.py` fills the marked regions of both pages and stops when a region is in neither or in both. The record stays [Catalog & Data](topics/catalog-data/catalog-data.md) for both pages.
- **Around the pages:** the sidebar, publication list, home page and reading order list both pages; the pages How the app is built, What comes next and An opening is a tree link to the one that fits.

Checks: documentation build, strict lint with 0 warnings, trial publish, every page generator's `--check` and 123 backend tests, run one by one in UTF-8 mode on Windows; both pages viewed at 390 px and at 1280 or 1600 px in their dark theme, and the home page's cards at 1280 px, with no sideways overflow. The formula check was skipped, because Node.js was not found; neither page has formulas. Commit hash assigned by the landing commit.

## 2026-12-23 Shorten the catalog page's chapter titles

At a project member's request, 25 of the 27 chapter titles of [The database and catalog](topics/catalog-data/index.md) are shorter, for example "A line is recognised by its family and moves, never by its name" is now "Family and moves identify a line". "Longer lines get a lower bar" and "What the owner decided" stay. Only titles changed: the text, figures and section anchors are the same, and the rule table keeps the full sentence for each rule.

Checks: `docsite.py check --project .` in UTF-8 mode on Windows (build, strict lint with 0 warnings, trial publish, page generators, 123 backend tests); the rendered page at 390 and 1600 px in its dark theme, with no title cut off. The formula check was skipped, because Node.js was not found; the page has no formulas. Commit hash assigned by the landing commit.

## 2026-12-23 Make full lines default and rewind to branch point optional in study sessions

At the owner's direction, updated [Studying a batch](topics/learning-study/index.md) and its record [learning-study.md](topics/learning-study/learning-study.md):

- **Record updated (`learning-study.md`, sections 6 and 8):** R15 now specifies playing every variation from move 1 to the end by default, with rewinding the board back to the branching point shared with the next line as an optional setting in Settings.
- **Slide 5 (`#line-order`) and Figure 7 (`line_order()` in `learning_figures.py` / `learning-redesign.css`):** renamed the chapter to *Line order: full lines or rewind* and rebuilt Figure 7 as a side-by-side comparison of **Default · Full lines from move 1** (28 moves) against **Optional setting · Rewind to branch point** (15 moves with curved orange rewind arrows).

Checks: `learning_figures.py --check`, `docsite.py build --project Tempo --page learning-study`, and `docsite.py lint --project Tempo --strict` (0 warnings, 529/529 formulas). Commit hash assigned by the landing commit.

## 2026-12-23 Replace Repeating calendar number lines with an app calendar mockup

At the owner's direction, updated [What does the calendar show?](topics/repeating-calendar/index.md):

- **Merged the two redundant number-line slides into one (`#calendar`):** kept Slide 1 (`#dates`, the 90%/60% pass-chance curve) and replaced Slides 2 and 3 with a single calendar UI chapter (`The calendar in the app`), keeping the worked-example table underneath.
- **Replaced `rv_calendar()` in `docs/topics/learning-redesign/learning_figures.py` and `learning-redesign.css`:** drew a month-grid calendar (`January 2027`, with `All · Reviews · Forgetting` filters and planned-review markers) paired with a selected-day detail card showing both the review date (`Jan 7`) and the forgetting date (`Mar 15`, 67 days of slack), keeping paused `To relearn` lines on Repertoire and off the calendar.

Checks: `learning_figures.py --check`, `docsite.py build --project Tempo`, and `docsite.py lint --project Tempo --strict` (0 warnings, 529/529 formulas). Commit hash assigned by the landing commit.

## 2026-12-22 Explain the catalog and extended lines on the opening tree page

At a project member's request, [An opening is a tree](topics/learning-opening-tree/index.md) gained five chapters on the catalog ideas a learner meets in Learning; the two existing chapters are unchanged.

- **New chapters:** where the lines come from, names that only mark a branch, why every line ends on your move, two move orders kept as one line or two, and extended lines. They link to [The database and the catalog rebuild](topics/catalog-data/index.md) for the rules and schema.
- **The tag "Extended +N moves":** the page and the [record, section 9](topics/learning-opening-tree/learning-opening-tree.md#9-extended-lines-and-their-tag) explain it as the app's source shows it since `ef8ea57` and `b1a09b3`; their wording was brought up to date when this branch was merged with that code. Counted in the two catalog files: 231 of 1,243 learnable lines are extended, in 54 openings; 55 of them lost the last move of the named line.
- **Figures 3 to 7** are drawn by `learning_figures.py`, which stops when a count or example on the page no longer matches the catalog.

Checks: `docsite.py check --project .` in UTF-8 mode on Windows (build, strict lint with 0 warnings, trial publish, page generators, 116 backend tests); the drawn moves and boards replayed with python-chess; the rendered chapters viewed at 390 and 1600 px. The formula check was skipped, because Node.js was not found; the page has no formulas. Commit hash assigned by the landing commit.

## 2026-12-22 Leave the extended tag out of the tree on phones

At a project member's choice, the opening page's tree no longer shows "Extended +N moves" at 640 px or narrower: at 390 px, 13 of the 16 tags in the Caro-Kann tree were cut off until scrolled sideways. Tapping a line still shows its tag and the reason in the line's panel; the suggested batch keeps its tags. The change is in `frontend/src/components/OpeningTree.tsx`, and [App & Practice](topics/app-practice/app-practice.md#screens-and-practice) says where the tag shows.

Checks: `docsite.py check --project .` (documentation build, strict lint, trial publish, page generators, backend tests). The frontend was not built, type-checked or run, because npm and its packages are not installed here. Commit hash assigned by the landing commit.

## 2026-12-22 Tag extended lines in Learning

At a project member's request, Learning now shows "Extended +N moves" on every line the catalog rebuild extended (CR13), where N counts the player's own moves that were added; the member chose the wording. [App & Practice](topics/app-practice/app-practice.md#screens-and-practice) says where the tag shows and what it explains. Opening cards show a count, such as "23 extended lines". Repeating, Repertoire and relearn sessions do not show it.

- **Stored in the catalog:** `opening_lines` gains `own_moves_added` and `original_move_changed`, written by the import tool ([schema](topics/catalog-data/catalog-data.md#opening_lines-12-fields)). 231 learnable lines in 54 families were extended; in 55 of them one original move changed, always the opponent's stored last move. Headings are never marked.
- **`backend/tempo_demo.sqlite`:** a fresh build equalled the shipped families, lines and routes in every existing column, so the two columns were added and filled in place; nothing else changed. SHA-256 `a32c2aede5181abff4a3323af724f2fa3294053c9d8655da70f49fe12209e836`, before `5f24494e93998ae17fccfc4977bbc238ac1842e3a6efdf133a27797cb4a530c2`.
- **Existing databases:** `Store` adds the columns with 0; the hosted app fills them from the shipped catalog where the line ID and moves match, without touching player data. A local copy keeps 0, and shows no tag, until it is replaced.
- **Page:** Figures 6 and 27 of [The database and catalog](topics/catalog-data/index.md) list the new columns.

Checks: 123 backend tests (7 new), the page generators, the documentation build and strict lint. `npm test` ran by file with a Node 24.17.0 found on the machine: 36 tests passed, 3 of them new, and `learning`, `memory` and `variations` could not load because `chess.js` is not installed here. `npm run build` and the real app in a browser were not run, because the frontend packages and npm are missing. In their place, TypeScript 5.9.3 with stand-in library types reported the same 50 errors before and after the change, and the real components, rendered to static HTML with stand-ins for React, icons and `chess.js` on data from the real API, were checked in Edge at 1600 and 390 pixels: no page overflow, tags at 11 px. Commit hash assigned by the landing commit.

## 2026-12-22 Correct the status of the Learning and Repeating designs

At a project member's request, the records and pages that called Learning in batches and Repeating by opening "not built" now say what runs in the app since `9fae912` and `77bf766` (2026-12-15).

- **Checked against the source at `7808557`, by reading; the app was not run.** The [Learning overview, section 1](topics/learning-why/learning-why.md#1-status) lists where the app differs: it still blocks a second own move at one position, joining branches get no reviews, the popularity order is not built, opening cards still draw the batch bar, and phones show a compact tree instead of a list. The Repeating calendar is not built, and the Repertoire screen breaks ties between openings by date.
- **Also corrected:** the README's catalog counts (1,962 lines, 72 families, 1,243 learnable, counted in `backend/tempo_demo.sqlite`) and its statements on review hints and accounts; part-way lines in the Session Grading record and page; the project context, documentation index, open-work routes, plan and handoff.
- **Mockup label:** the Learning pages' drawn screens said "Design · not in the app yet"; `learning_figures.py` now labels them "Mockup · sample content". The calendar drawing keeps the old label.
- **Not done:** the App & Practice record's flow, screen and HTTP sections still describe the app before batches; the record now says so.

Checks: `docsite.py check --project .` in UTF-8 mode on Windows (build, strict lint with 0 warnings, trial publish, page generators, 116 backend tests). Commit hash assigned by the landing commit.

## 2026-12-22 Remove outdated status slide from Repeating overview

At the owner's direction, removed Slide 4 (`#built`, *What runs today*) from [How does Repeating mode work?](topics/repeating-redesign/index.md) because four of the five items it listed as unbuilt were already implemented in `9fae912` and `77bf766`, updated the status note in Slide 1, and renumbered the remaining figure to Figure 4.

Checks: `learning_figures.py --check`, `docsite.py build --project Tempo`, and `docsite.py lint --project Tempo --strict` (0 warnings). Commit hash assigned by the landing commit.

## 2026-12-22 Reorder Batching before Repertoire, refine Pacing and mockups

At the owner's direction, reorganized the Learning navigation and refined the Batching, Repertoire, and Pacing pages:

- **Reordered Batching before Your repertoire and moved batch customization:** swapped `Batching` ahead of `Your repertoire` in `docs/site/site.toml`, moved the `#adjust` slide out of [Batching](topics/learning-redesign/index.md) into [Your repertoire](topics/learning-repertoire/index.md) as Slide 4 (**Learn a new batch**) with a side-by-side panel + **Show on tree** mockup (`batch_adjust()`), and updated links in [Studying a batch](topics/learning-study/index.md).
- **Cleaned up Batching rules and restored Repertoire Slide 3 mockup:** folded `"Any number of your opponent's moves"` into the **One move of yours per position** card on [Batching](topics/learning-redesign/index.md#rules) (leaving 3 cards), and restored the Caro-Kann `Show lines` tree mockup with inline `Classical 58%` popover from `8811526` in `rep_opening()`.
- **Refactored Pacing of studying batches:** renamed [Pacing of studying batches](topics/learning-more/index.md) (formerly *When you can start more*), renamed its slides to **No imposed limits** and **Warnings**, removed the redundant starting-values slide (`#open`), replaced Slide 1's duplicated text blocks with the combined `more_pacing()` SVG diagram, and unified Slide 2's three warning dialogs under one Figure 2 caption.

Checks: `learning_figures.py --check`, `docsite.py build --project Tempo`, and `docsite.py lint --project Tempo --strict` (0 warnings, 535/535 formulas). Commit hash assigned by the landing commit.

## 2026-12-22 Redesign Studying a batch slides and figures

At the owner's direction, shortened every slide title and redesigned the visual walkthroughs across [Studying a batch](topics/learning-study/index.md):

- **Shortened slide headings and trimmed overlap:** renamed all seven slides (`Starting an opening`, `A batch is studied in three sessions`, `Session 1 offers help`, `Sessions 2 and 3`, `No replaying shared moves`, `Pauses and extra practice`, `What gets saved`), removed the separate `#look-back` slide (folded into Step 1 of Slide 3), replaced `"at once"` with `"immediately"`, and merged the rationale on `#saved` above Figure 9.
- **Added new Studying figures in `docs/topics/learning-redesign/learning_figures.py` and `learning-redesign.css`:** replaced `#fig-help` with `study_s1_flow()` (3-step pipeline + retry loop) and upgraded `#fig-steps` to a 3-board strip of the same move (`5...Bg6`) across Show, Less help, and Alone; added `study_s23_flow()` and split `study_wrong()` into 3 numbered steps; replaced `line_order()` with a staggered Move 1–10 waterfall chart (`15` moves played vs `28`); and added `study_cases()` (3-track weekly schedule for on time, pause, and extra practice).

Checks: `learning_figures.py --check`, `docsite.py build --project Tempo`, and `docsite.py lint --project Tempo --strict` (0 warnings, 535/535 formulas). Commit hash assigned by the landing commit.

## 2026-12-22 Refine Repertoire opening card and Batching diagrams

At the owner's direction, updated the Repertoire opening card specification and several Batching slides and figures:

- **Removed batch progress bar from opening cards:** updated [Your repertoire record](topics/learning-repertoire/learning-repertoire.md) (sections 3 and 8), [Your repertoire](topics/learning-repertoire/index.md), and `rep_card()` / `rep_card_parts()` in `docs/topics/learning-redesign/learning_figures.py` so opening cards no longer display a total-batches progress bar.
- **Aligned the default walk and popularity trees on Batching:** replaced `#fig-dfs` in [Batching](topics/learning-redesign/index.md) with an exact twin of the `#fig-pop-order` Caro-Kann tree (recoloured and numbered for the default depth-first walk, with the shaded `main branch after 2.d4` zone on both trees and the dark sub-labels removed from both).
- **Redrew Move share and Position reach figures:** replaced the `pop_shares()` bar charts in `docs/topics/learning-redesign/learning_figures.py` (with CSS in `docs/topics/learning-redesign/learning-redesign.css`) with two larger side-by-side chessboards using proportional-thickness arrows and percentage badges; added a game-funnel SVG diagram to `pop_reach()`; and labelled the three dataset requirements and open items clearly on `#counts`.

Checks: `learning_figures.py --check`, `docsite.py build --project Tempo`, and `docsite.py lint --project Tempo --strict` (0 warnings, 535/535 formulas). Commit hash assigned by the landing commit.

## 2026-12-22 Reduce the catalog page's identity chapter to one idea

At a project member's request, the chapter "A line is recognised by its family and moves, never by its name" of [The database and catalog](topics/catalog-data/index.md) presents only that idea. A new Figure 8, drawn by `rule_figures.py`, shows two London System lines with one name and different moves, and one list of nine moves stored in two families.

- **Removed from the page:** the drawing of the Hunt Variation across the rebuild and the `Store.add_line` steps with their text. [Catalog & Data](topics/catalog-data/catalog-data.md#storage-operations-and-constraints) keeps those facts. Later figures move down by one number, to 35 in all.
- **Moved:** the fold on what the database checks, to the chapter on the five tables. Its sentence on upgrading older layouts now links to decision 9.

Checked: `catalog_figures.py --check`; both chapters at 1600 and 390 pixels in the dark theme. Commit hash assigned by the landing commit.

## 2026-12-22 Name lines instead of numbering them on the catalog page

At a project member's request, [The database and catalog](topics/catalog-data/index.md) calls lines by their opening names, because a reader is never told what a number such as 982 stands for. Eight captions, the text and Figures 2, 5, 7, 8, 16 and 27 changed. A number stays only as the value of a `line_id` field in the table rows of Figures 7 and 16, and the text says what it is.

Figure 5 no longer marks headings the rebuild added, and its chapter no longer mentions the rebuild, which the page explains later. The records keep the IDs, so every example can still be traced.

Checked: `catalog_figures.py --check`; a search of the page's visible text for line IDs; the six figures at 1600 and 390 pixels in the dark theme. Commit hash assigned by the landing commit.

## 2026-12-22 Drop the Both session from the catalog page's session-side figure

At a project member's request, Figure 2 of [The database and catalog](topics/catalog-data/index.md) shows line 996 played as Black and as White only; its "Session: Both" row is gone, and the caption and the paragraph below no longer mention playing both sides. The backend still accepts a Both session, and [Catalog & Data](topics/catalog-data/catalog-data.md#session-sides-on-line-996) still records it. No code outside the figure generator changed.

Checked: `catalog_figures.py --check`; the figure at 1600 and 390 pixels in the dark theme. Commit hash assigned by the landing commit.

## 2026-12-22 Explain Good with mistakes by example on the Grading a review page

A project member found the chapter "Good with mistakes" hard to follow and its percentages unclear. The chapter now opens with one drawing: an 8-move and a 10-move line with 0 to 3 mistakes and the grade each review gets. The text compares one mistake on both lines, then says why a long line has this room. The bar chart of Hard shares is gone; one sentence keeps its 10-move result as counts out of 100 reviews, and [record section 8.6](topics/session-grading/session-grading.md#86-the-current-rule-in-numbers-design-arithmetic) keeps the full table. The rule and its numbers are unchanged. The record's page-source table follows.

Checked: every grade in the drawing against `grade_details` in `backend/ml_engine.py`; the chapter at 1600 and 390 pixels in the dark theme; `docsite.py check` steps on the committed state. Commit hash assigned by the landing commit.

## 2026-12-22 Map a merged line's moves to the line it merged into on import

Built the second half of CR15, found missing earlier the same day. `Store.add_line` in `backend/store.py` now looks up `opening_line_routes`: when a family's moves are stored only as a merged line's route, it returns the line they merged into and changes nothing. On a copy of `backend/tempo_demo.sqlite`, adding the Bayonet Attack's moves returns 3900 and leaves 1,962 rows; before, it added line 4228. New lines and existing lines behave as before. The tracked database is unchanged.

- **Tests:** three new ones in `backend/tests/test_catalog_switch.py` (a stored route, the same moves in another family, an existing line's ID, name and ECO code), and the existing new-line test also checks that the ID is new. The route test fails on the earlier code (4228 instead of 3900).
- **Records and page:** the [rebuild record, CR15](open/catalog-rebuild.md#38-identity-and-output), [Catalog & Data, decision 6](topics/catalog-data/catalog-data.md#6-moves_uci-is-a-lines-permanent-identity) and [The database and catalog](topics/catalog-data/index.md) state it as built; `OPEN.md` no longer lists it.

Checks: 116 backend tests; `docsite.py check --project .` on the committed state. Commit hash assigned by the landing commit.

## 2026-12-22 Rewrite the database and catalog page around diagrams and real lines

At the owner's direction ("too much text in places", "more like a presentation", with examples of the CR rules), rewrote [The database and catalog](topics/catalog-data/index.md). Rule meanings and results are unchanged:

- **Page:** each chapter that explains a concept opens with a drawing and then says what the drawing shows. CR1 to CR16 are stated in plain words, each with a case from the catalog; the long tables and the analysis detail are in folds.
- **Drawings:** the new `docs/topics/catalog-data/rule_figures.py` draws the rule examples and checks each one against the tracked catalog and analysis files. `catalog_figures.py` calls it and has clearer labels in the older drawings.
- **Records:** the [rebuild record, section 3.9](open/catalog-rebuild.md#39-worked-examples-the-page-draws) lists the examples and their sources, and [Catalog & Data](topics/catalog-data/catalog-data.md) describes the page's chapters and generators.
- **Found while checking the rules against the code:** the second half of CR15 is not built. `Store.add_line` does not look up `opening_line_routes`, so importing a merged line's moves again creates a new line. The page says so, and the [rebuild record, section 8](open/catalog-rebuild.md#8-open-questions) keeps it as open work. No backend code changed.

Checks: `catalog_figures.py --check`; two catalog builds with different hash seeds, equal to each other and to `backend/tempo_demo.sqlite`; captures of every chapter at 1600 and 390 pixels in the dark theme; `docsite.py check --project .` on the committed state. Commit hash assigned by the landing commit.

## 2026-12-22 Explain only the current rule on the Grading a review page

At a project member's request, "Grading a review" no longer compares the
grading rule with earlier ones, because a new reader does not know that they
existed. The chapter on the earlier rules and its figure are gone. The Again
chance figure now sets the rule against a retry that is always right, and the
days-until-due figure shows the rule alone with the recall each move needs.
Reasons that stood in a comparison are stated directly: why the limit depends
on line length, why no hand speed is subtracted, and what the retry chance
does to the intervals. The rule and its numbers are unchanged. The
[Session Grading record](topics/session-grading/session-grading.md) already
held every removed fact in sections 7.1, 7.10 and 8, or links its owner; its
page-source table, the reading index and the review dataset record follow.
The anchor `earlier-rule` stays, on the paragraph that links the record's
decisions; the review data page's link to it now goes to the record's
section 7.1, which states the earlier rule.

Checked: `page_figures.py --check`, a look at every changed chapter at a wide
and a narrow width, and `docsite.py check` on the committed state. Commit
hash assigned by the landing commit.

## 2026-12-16 Revert the default batch walk to basic depth-first search without master counts

At the owner's direction, reverted the 2026-12-09 `"Most-played first"` master-count sorting in the default batching suggesting algorithm back to basic pre-order depth-first search in catalog order after the main line, leaving the optional 5%-threshold popularity setting unchanged:

- Updated `backend/opening_walk.py` (`family_walk`), regenerated `backend/opening_walk.json` (72 openings, 1,243 lines), and updated the walk assertions in `backend/tests/test_learning_batches.py`.
- Updated [Batching record](topics/learning-redesign/learning-redesign.md) (sections 6, 10, and 12), `docs/topics/learning-redesign/learning_figures.py`, [Batching](topics/learning-redesign/index.md), [Studying a batch](topics/learning-study/index.md), and [Your repertoire](topics/learning-repertoire/index.md) figures.

Checks: `python -m backend.opening_walk`, `learning_figures.py --check`, `docsite.py build --project Tempo`, and `docsite.py lint --project Tempo --strict` (0 warnings, 535/535 formulas). `backend/tests/test_learning_batches.py` was not run locally because `.venv` lacks `python-chess`. Commit hash assigned by the landing commit.

## 2026-12-16 Revise Learning pages, soften 4-day and one-move limits, and merge popularity into Batching

At the owner's direction, revised the Learning documentation records and pages:

- **Softened two constraints to strong recommendations:** updated `STUDY_WINDOW_DAYS` (4 days) in [Studying a batch](topics/learning-study/learning-study.md#3-schedule), [When to start more](topics/learning-more/learning-more.md#7-starting-values) and [Learning overview](topics/learning-why/learning-why.md#3-the-loop) so the 4-day study window is strongly recommended rather than a hard constraint; updated one own move per position (R2) in [An opening is a tree](topics/learning-opening-tree/learning-opening-tree.md#3-rule-1-one-own-move-per-position) and [Batching](topics/learning-redesign/learning-redesign.md#3-rules-every-batch-follows) so the batching algorithm suggests one move per position while players remain free to learn additional moves in the same position with a warning.
- **Restructured Batching and merged Popularity:** split `docs/topics/learning-redesign/index.md` into grouped chapters (`Main suggesting algorithm`, `Optional setting: ordering by popularity`, `Comparison and open items`), moved `How popularity is measured` into the optional setting group (removing `learning-popularity.html` from `docs/site/site.toml` and retiring `docs/topics/learning-popularity/index.md` while keeping [learning-popularity.md](topics/learning-popularity/learning-popularity.md)), restored the illustrative Caro-Kann 5%-threshold tree diagram (`8811526`) with its CSS, removed the `#main-line` slide and `#fig-count` diagram from Batching, and shortened all Batching slide titles.
- **Trimmed overlap and shortened titles across Learning pages:** removed repeated `<dl class="lx-terms">` term boxes from every Learning page except `learning-why/index.md`, removed the duplicate `#relearn` slide from `learning-repertoire/index.md` (linking to `repeating-relearn.html`), removed the `#position` slide from `learning-opening-tree/index.md`, and shortened slide headings on `learning-why`, `learning-opening-tree` and `learning-repertoire`.

Checks: `learning_figures.py --check`, `docsite.py build --project Tempo`, and `docsite.py lint --project Tempo --strict` (0 warnings, 535/535 formulas compiled). Commit hash assigned by the landing commit.

## 2026-12-14 Make the Repeating design official in five records with checked pages

The project member accepted Repeating in the team's name ("Accepted, like
Learning"), from a teammate's description of 2026-12-10, now kept as
[evidence](topics/repeating-redesign/evidence/repeating-mode-explained.txt).
The `repeating-mode-spec.md` it names was not available, so the description,
the plan and the Session Grading record are the sources ("Use the .txt and
the repo"). Five new records, one per topic as the project member asked ("5
topics"), hold R18 to R23 and two new requirements: the
[overview](topics/repeating-redesign/repeating-redesign.md),
[One review](topics/repeating-review/repeating-review.md),
[Reviewing an opening](topics/repeating-session/repeating-session.md),
[A line you keep forgetting](topics/repeating-relearn/repeating-relearn.md) and
[The calendar](topics/repeating-calendar/repeating-calendar.md). The new requirements are R28, the line's name hidden during
a review, and R29, a calendar with a forgetting date at `FORGET_PASS` 0.6,
a starting value. Decided the same day:

- inside an opening the lowest pass chance comes first, replacing R20's walk
  order ("Lowest pass chance first");
- ties between lines go to the batch's walk order ("Batch's walk order");
- ties between openings go to the lowest pass chance among their due lines
  ("Lowest pass chance among its due lines").

The worked example
([overview, section 10](topics/repeating-redesign/repeating-redesign.md#10-worked-example))
continues the Repertoire example for days 19 to 21. Each review is graded by
the app's `grade_details` and scheduled by `schedule_review` with the shipped
weights. 1008 starts at move 5 after 1005. 2851, at 89.0%, is reviewed before
2854, at 89.8%, and a mistake at its move 9 makes 2854 start at move 9.
Forgetting dates come 61 to 199 days after the review dates. Three
alternative reviews of 2851 show that a same-day pass keeps its due day 33,
an early pass on day 27 makes it due on day 41 and one on day 33 on day 49.
Each record has a page with a slide face on every chapter, 18 chapters in
all: `repeating-redesign.html` ("How does Repeating mode work?"),
`repeating-review.html`, `repeating-session.html`, `repeating-relearn.html`
and `repeating-calendar.html`, with 16 figures drawn and asserted by
`learning_figures.py`; the grade table is checked cell by cell against the
grading function and the mistake-limit counts against the catalog. The plan, the
Learning overview, the open-work index, the home page link and the colour
table follow. Steps 2 to 4 of the plan's confirmation list (project context,
App & Practice record, first-review timing) are not done.

## 2026-12-14 Rerun the Learning examples with the shipped refit weights

`d64931c` shipped the per-move weights refitted on 2026-12-09, so the two
Learning examples that run the app's `MLEngine` were rerun with them, as the
project member asked before pushing. The memory example
([Learning overview record, section 7](topics/learning-why/learning-why.md#7-memory-example))
now has 10 reviews in 60 days, at 70%, 88% and 93% before reviews 2 to 4 and
89.2% to 90.4% after; reviewed once, the line falls to 46% after 3 days and
9% after 30. In the repertoire example
([Repertoire record, section 10](topics/learning-repertoire/learning-repertoire.md#10-worked-example))
the pass chances today are 90, 90, 96, 20, 92 and 91%; the cards (2 due,
1 to relearn, Ruy Lopez next review tomorrow) are unchanged. The figure
script's asserts, both records and the Why and Repertoire pages follow; the
note that the weights predict too low is replaced by one that they are not
yet checked against real reviews.

Checked: `learning_figures.py --check`, `docsite.py build --draft`,
`lint --strict --draft`, `--check-reader`, and `docsite.py check` on the
committed state.

## 2026-12-13 Find why the refit has w17 = 0

probed why the shipped refit has w17 = 0 (Krunal's report: a line reviewed again the same day stays due the next day) → the simulator's lapse floor, which FSRS-6 and the fitter lack, decisive: with the floor in the fitted model w17 comes back to about 0.53 and the loss falls, time not recorded.

No change was decided; the shipped weights remain. The choice between the
simulator's floor and a floor in the fitted model is open before the next
refit. Recorded in the
[move recall record, section 7.5](topics/move-recall/move-recall.md#75-same-day-reviews-and-w17--0),
with pointers from the
[FSRS memory record, sections 5.4 and 8](topics/fsrs-memory/fsrs-memory.md#54-the-simulators-lapse-floor),
its page, the move-recall page and the open-work list. Evidence:
`docs/topics/move-recall/evidence/2026-12-13-same-day-weights/` (script and
output; the training data matched its dataset manifest). Checked:
`docsite.py check`; an independent review of the documentation diff.
Commit hash assigned by its landing commit.

## 2026-12-12 Document the switch to the refit weights of 2026-12-09

Since Krunal's `d64931c` (2026-12-12), `backend/fitted_global.csv` holds the refit of the
[2026-12-09 experiment](../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md),
attempt 1 (seed 20261111): its 21 values equal `parameters` in
`results/refit/fsrs6_general_parameters.json` (largest difference 0). From
`fd3fe89` (2026-11-17) until `d64931c` it held the per-move A1c-pass fit
of seed 20261111 from the 2026-11-16 move-recall experiment.

Why: the refit was fitted under the grading rule of 2026-12-09, which the
app uses, the A1c-pass fit under the earlier rule. In the
[review-load experiment](../ml/experiments/2026-12-10-review-load/2026-12-10-review-load.md#results)
(results 5 and 6) it changed total reviews by −2.2% to +2.6% across the six
worlds, lowered readiness by about half a point and under-predicted the
pass chance less (+4.6 to +5.9 points against +6.1 to +7.9, seed
20261121). Decision state: on 2026-12-11 and 12 the ML owner proposed the
refit in the team chat; Krunal agreed and asked which refit; the ML owner
answered the first (seed 20261111); Krunal replaced the file in `d64931c`,
which changed only that file. Caveats: simulated players only, exploratory; 6 of the 21 weights
sit at a py-fsrs bound (w7, w10, w11, w12, w17, w18; the A1c-pass fit had
only w7 there); with w4 = 1.350391 and w5 = 0.150116 a first review graded
Good or Easy starts difficulty at the minimum 1.

Documentation: the FSRS memory figures and worked numbers were regenerated
from the new weights (`fsrs_memory_figures.py`; its asserted values, axis
ranges and the captions it now builds from the data changed), and the FSRS
memory record and page now say that difficulty starts at its floor after
Good or Easy, that w17 = 0 removes the grade from the same-day update, and
which weights moved furthest. The move-recall record's section 7.4 records
the decision, its reasons and caveats; the project context, README, session
grading, system architecture, direction, FSRS training, first-review timing
and capability map records, and the pages that explain them, state the
switch as a dated change. Intervals computed with the old decay
`w20 = 0.119761` (session grading 3.8 and 8.6, move recall 3.3) stay as
dated design arithmetic, now labelled with that decay, beside the refit's
2.88, 1.67 and 0.95 days from the refit record; no evidence script output
was changed.

Checked: `docsite.py check` (5 steps); `pytest` in `ml` (118 passed) and
on `backend` (98 passed); `fsrs_memory_figures.py --check` and the other
page generators current; browser checks of the eight changed pages at 1600
and 390 px. Commit hash assigned by its landing commit.

## 2026-12-11 Run the review-load experiment

[The review-load experiment](../ml/experiments/2026-12-10-review-load/2026-12-10-review-load.md#results)
ran from `52fc869` on the owner's laptop in 26 min 40 s (attempt 2; attempt
1 was stopped after a minute to try the cluster, which did not answer from
outside the university network). In the simulation a lower target saves
reviews only on lines under about a month old and costs more on older ones:
over a year, target 0.8 needs 11.8% and 14.8% more reviews than shipped
(two seeds) and lowers readiness by 4.5 and 4.6 points; one more allowed
mistake on lines of 13 or more moves changes almost nothing, since those
lines carry about 4% of the reviews; the refit weights change the load by
−2.2% to +2.6% and cost about half a point of readiness; the app predicts
too low a pass chance for every archetype, the diligent most. The findings
are exploratory. The 1.5 GB of daily data stays outside Git on the owner's
laptop, by the owner's choice; it is rebuilt from the pin in about 27
minutes and checked against the manifest.

Checked: `sha256sum -c` on the manifest (240 files OK); 118 tests passed
in the run; every figure inspected; the record's numbers against
`results/tables.md`; `docsite.py check`. Commit hash assigned by its
landing commit.

## 2026-12-10 Plan the review-load experiment and run players under the app's scheduler

[The review-load experiment](../ml/experiments/2026-12-10-review-load/2026-12-10-review-load.md)
asks how many reviews the app's scheduler asks of a player over 360 days,
and what a target of 0.85 or 0.8, one more allowed mistake on lines of 13
or more moves, or the 2026-12-09 refit weights save and cost in readiness,
in worlds where the true retry chance is 0.3, 0.5 or 0.7 while the app
assumes 0.5, with and without a daily budget, and with a session time new
each day or fixed per player. A new practice policy,
`tempo_ml/simulator/app_load.py`, runs the synthetic players under the
app's own `MLEngine`, loaded from `backend/ml_engine.py`, and writes daily
load, overdue lines, readiness and the pass chance the app predicted. The
players' retry chance and mistake limit become settings with the old values
as defaults; under a changed limit their hidden memory still updates with
the shipped-limit grade. The record, config, run, summary and probe scripts
are in the experiment's folder; nothing has run yet. The ML guide and the
synthetic-clients record ("App-scheduler policy") describe the module; the
capability map lists it, kept in the package by the owner's decision of
2026-12-10.

Two independent reviews shaped the design. A probe showed that the app's
scheduler meets its target where it can: reviews under a day after their
due time whose target interval had been at least 1.5 days fail 9.0% of the
time, near the 10% the target allows. Most others come back later than the
target asks, because py-fsrs schedules whole days of at least one and
because a player's next session may start earlier in the day than the line
fell due; reviews under a day late with a shorter target interval failed
27.1%, and reviews a day or more late 28.5%. The second review ran an
earlier version in full and found that which days are measured decides
whether a target of 0.8 saves or costs reviews; the measures now cover the
whole run, 30-day blocks and each player against the shipped arm, the
horizon is 360 days, and the record says these changes came after seeing a
run, so its findings will be exploratory. A third review, which ran the
whole experiment, found that py-fsrs's interval fuzz was shared by all
players in turn, so an arm that could not affect a player still changed its
reviews by several percent; each player now has its own fuzz stream. It
also found that one horizon still sets the sign of a target's saving, so
the record adds reviews and readiness by the age of a line, and that the
refit weights were fitted on seed 20261111's players, so the refit is read
from seed 20261121. A fourth review of those fixes found that the pairing test
could not detect the shared fuzz, and that the measures decision 1 rests on
were not compared player by player; both are fixed, and a full-scale run in
a scratch folder (120 runs, about 26 minutes) completed with every figure
readable and the unaffected players identical across arms.

Checked: the ML suite (118 passed), including a test that the policy's due
dates equal `MLEngine`'s own and fail when the target differs; the
2026-12-09 datasets regenerate byte-identical with the defaults; a test
that an arm unable to change a player leaves that player's days identical;
a dry run of the whole pipeline on a reduced config, its seven figures
inspected;
`docsite.py check`. Commit hash assigned by its landing commit.

## 2026-12-10 Make the Learning design official: records, main lines and seven pages

The project member (Git author Priyaaaanshu) asked on 2026-12-09 to make
Learning official: "now we have to make it official", to bring every
Learning page in line with the kit's rules and to make it accurate and easy
to understand. Asked what official means, they chose to follow the kit:
the design is an **accepted future specification, not implemented**
([From open work to subject knowledge](../.docs-kit/rules/documentation.md#from-open-work-to-subject-knowledge)).
Repeating stays a proposal.

- **Audit.** Three read-only reviews of the seven pages against the kit's
  page, figure and record rules, the plan, the rebuilt catalog and the
  Repeating rule of 2026-12-09 found about 55 problems: the dropped side
  choice still shown, "next batch already prepared" against R9, catalog
  counts from before the rebuild, a wrong pass-chance definition, invented
  percentages and sample numbers, wrong chess labels, undefined terms and
  mechanisms without a figure.
- **Records.** Each Learning topic gains its record
  (`docs/topics/learning-*/<topic>.md`) holding the accepted rules with their
  R-numbers, status, decisions and open items; the pages drop
  `page_only = "proposal under discussion"` and explain their records. The
  plan keeps open items, Repeating and the work table, with pointers for the
  moved requirements; the handoff and `OPEN.md` follow.
- **Main lines.** The member chose "Book, then masters": the book main line
  where public references agree and the catalog has it, else the rival book
  line masters play most, else the line masters play most.
  [`evidence/main-lines/`](topics/learning-redesign/evidence/main-lines/main-lines.md)
  computes it for all 72 families: book 19, rival 17, masters 36 (sources:
  English Wikipedia and Lichess opening names; no access to MCO, NCO or ECO;
  missing masters counts fetched from the public explorer without a token).
- **Decisions on 2026-12-09 and 2026-12-10**, each in its record with the
  member's words: remove the other-side chapter and state the limit; computed
  real numbers in mockups; a forced relearn is recorded, resets the fail count,
  pauses reviews until done, and plans the next review like a newly studied
  line; "position" is the board; teach joining branches (Caro-Kann 3.Nc3 dxe4
  4.Nxe4) and review them as their own lines; the walk takes the opponent
  reply masters play most first; study session 1 shows the right move after a
  mistake; cards order relearn, reviews, study; a session takes lines in the
  batch's walk order. The title "When you can start more" is kept.
- **Pages.** All seven rewritten from their records: terms on the first
  slide, one sentence that the app does not work this way yet, figures before
  prose, catalog line numbers off the pages, examples redrawn from the rebuilt
  catalog with generator asserts, the memory curve and the repertoire mockups
  computed with the app's `MLEngine`
  ([`learning-why/evidence/`](topics/learning-why/evidence/memory_example.py),
  [`learning-repertoire/evidence/`](topics/learning-repertoire/evidence/repertoire_example.py)),
  mockups tagged "Design · not in the app yet". New
  [development conventions](development/conventions.md) hold the figure
  colour table. The sidebar group is now "Learning"; unused `lx-*` CSS is
  removed.

Checked on 2026-12-10: `learning_figures.py --check`, `docsite.py build
--project . --draft`, `lint --project . --strict --draft` (0 warnings) and
`--check-reader`. The page agents report capturing every chapter of their
pages at 1440 px and 390 px and looking at them; the coordinating agent looked
at four captures itself (Why, Batching and Repertoire at 1440 px, Repertoire
at 390 px). Pass chances use the shipped weights, which the 2026-12-09 refit
found predict too low. Not committed.

## 2026-12-09 Record the second refit run and the checks across seeds

Attempt 2 of
[the refit experiment](../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md)
(seeds 20261121 and 20261122) ran from `4a8d258` in 6 min 26 s and repeats
attempt 1: the shipped weights again predict too low a pass chance, most on
the longest lines (13 or more moves: 0.247 against 0.367 observed on test
players), and the refit closes 0.911 of the gap against 0.836. Pooled over
both attempts, per-client log-loss falls by 0.0116 (95 % interval −0.0133
to −0.0098, test) and 0.0105 (hold-out). Each refit scores the same on the
other attempt's players (within 0.0006), but several parameters differ
widely between the two fits or sit at a bound: the simulated histories do
not pin them down. The record gains results 4 and 5, the attempt, the
checks with their commands, the running total and an updated next step.

Checked: `sha256sum -c` on the second manifest (10 files OK); every number
in results 4 and 5 against the result files; the record's links by script;
`docsite.py check`. Commit hash assigned by its landing commit.

## 2026-12-09 Record the first refit run and prepare a second data seed

Attempt 1 of
[the refit experiment](../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md)
ran from `3ed5326` in 5 min 19 s on a local CPU. On simulated players graded
by the revised rule, the shipped weights predict too low a pass chance,
from 1.4 points at 5 moves to 12.5 points at 13 or more (test players); the
refit tracks the observed rate at every length, closes 0.906 of the gap to
the perfect predictor against 0.827, and lowers per-client log-loss by
0.0115 (95 % interval −0.0140 to −0.0089; the same on hold-out players).
Intervals at a given stability barely change (`w20` 0.1198 against
0.1178). The results, tables and dataset manifest are tracked; the record
gains its results, attempt, running total, limits and next step.

To see whether this repeats, `run.sh` and `tables.py` take a data seed, and
`config-20261121.json` with its hold-out file add a second population
(seeds 20261121 and 20261122, the 2026-11-16 pair). Without a seed both
scripts behave as before; `tables.py` reproduced attempt 1's tables
unchanged.

Checked: `bash -n run.sh`; the manifest with `sha256sum -c` (10 files
OK); the record's links by script; `docsite.py check`. Commit hash assigned
by its landing commit.

## 2026-12-09 Plan the refit of the per-move weights under the revised rule

After the owner of the grading revision agreed in the team chat that the ML
owner refits the weights, set up
[the refit experiment](../ml/experiments/2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md)
by the convention for new experiments: its record (question, decision,
arms, measures, planned figures, budget, stopping, known limits),
`config.json` and `config-holdout.json` (the settings of
`ml/configs/fsrs-memory.json` and its hold-out file, a deliberate
exception to the single config file), `run.sh`, which refuses an
uncommitted tree or a commit not on `origin/main`, calls only `tempo_ml`
modules and writes `dataset_MANIFEST.txt`, and
`tables.py` for pass rate by length and intervals. One population, the
shipped A1c-pass weights against a refit with `--arm pass`, local CPU,
at most 3 hours. A probe on uncommitted code (30 players, one fit in 34 s)
sized the run and checked `tables.py`; it is not a result. Section 6.10 of
the session grading record links the experiment.

Checked: the record's links and anchors by script; `bash -n run.sh`; the
manifest step on the probe data; an independent read-only review, whose
findings were fixed; `docsite.py check`. Not run yet. Commit hash
assigned by its landing commit.

## 2026-12-09 Read only learnable lines into the simulator

Since the switch to the rebuilt catalog on 2026-12-08,
`ml/tempo_ml/catalog.py` read every row of `opening_lines`, so simulated
players could practise the 719 heading rows (`learnable = 0`, 364 of them
with 8 plies or fewer) that the app never schedules. No dataset had been
generated on the rebuilt catalog, so no result used them.
`test_backend_catalog_loads` had failed on this (`assert 1 >= 4`, a
one-ply heading), which the 2026-12-09 entry "Simulate and evaluate by the
revised rule" took for an outdated test. `load_opening_lines` now reads only
rows with `learnable = 1` when the table has that column; a catalog without
it, such as `backend/catalog_data/source_catalog.sqlite` that experiments
before 2026-12-08 read, is still read in full (2,719 lines), so their
reproduction commands are unchanged. Two tests cover both cases. The
synthetic-client record and the ML guide state it.

Checked: `python -m pytest -q` from `ml/` in `.build/app-env` (torch
2.15.0, numpy 2.5.4, py-fsrs 6.3.2): 101 passed, including
`test_backend_catalog_loads`; the rebuilt catalog loads 1,243 lines of 9
plies or more. Commit hash assigned by its landing commit.

## 2026-12-09 Date the move-recall study page's claims about the rule and the app

After the catalog rebuild (2026-12-08) and the revised grading rule
(2026-12-09), the move-recall study page still presented the rule of
2026-11-16 and older states as current. A keyword check found the
`R*(M)` row and a "still open" display sentence; an independent read-only
review of the whole page then found the rest. Changes, all on the study
page:

- "The decided rule" is defined once as the rule of 2026-11-16, which the
  study used; its limits, the slide scope, the captions of Figures 4 and 6
  and the binomial pass chance are dated to it, and the setup says "the
  catalog of that time, 2,719 lines" instead of "the current catalog".
- The `R*(M)` row reads "the app from 2026-12-07 to 2026-12-09"; "How the
  app schedules now" adds the revised limits, the one retry (a second miss
  is Again, retry chance 0.5, unmeasured), `R*(M)` of 0.96 to 0.99
  ([session grading record, section 3.8](topics/session-grading/session-grading.md#38-pass-chance-and-scheduling)),
  that stored due dates are not recomputed, and the displayed pass chance,
  which moved out of "What is still open".
- The 3-to-14-move example of the old scheduler and the by-length lead
  are in the past tense and dated to the 2026-11-16 limits.
- The last chapter says the app has shown the pass chance since
  2026-12-07 (it said "still open") and that the study did not simulate
  the revised rule's new limits and retry.
- A1 is "how the app's weights were fitted until fd3fe89 (2026-11-17)",
  not "the app's training path"; the clustering limit is dated to the
  2026-11-16 limits; the step-back review is recorded as run on 2026-11-26
  (worklog entry of that date), not as pending.

Not changed here, outside the owner's scope or left for later: the same
stale step-back line in the direction record, its "rebuild of 2026-12-07"
(the catalog record says 2026-12-08), section "11.7" cited for the retry
chance in the app-practice record and `backend/ml_engine.py`, and "the
app's current training path" in the move recall record.

Checked: `docsite.py build`, `lint --strict`, `build --check-reader`; the
changed chapters at 1600 px and 390 px. Commit hash assigned by its
landing commit.

## 2026-12-09 Fix the Learning and FSRS memory figure checks

The two generator checks left failing by the entry below pass again.

- Learning proposal: `learning_figures.py` checks the Alekhine lines 982–996
  in the catalog before the 2026-12-08 rebuild,
  `backend/catalog_data/source_catalog.sqlite`, where every asserted move
  still holds. The rebuilt catalog has no line 995 (the Hunt), and lines 985,
  986, 990 and 996 end earlier, so following it would change the tree, the
  Ilyin-Zhenevsky count and the boards. The figures are unchanged; the
  captions on the Opening tree, Batching and Studying pages and the Learning
  handoff name the catalog before the rebuild as their source. The Studying
  page's Figures 4 and 6 now cite line 993, whose moves they show, instead of
  line 982.
- FSRS memory: `figure-data.json` no longer stores the installed py-fsrs
  version, so its check does not go stale on a py-fsrs release; the script
  prints the version instead. The record says so and that the replay agreed
  within 1e-9 with py-fsrs 6.3.3 on 2026-12-09; its line numbers still refer
  to 6.3.2.

Checks on 2026-12-09: `--check` of both generators passes; docsite build,
`--check`, `--check-reader` and `lint --strict` clean.

## 2026-12-09 Rewrite the pages for Repeating without hints

The records and pages that explained the hints or the limits of 2026-11-16
as current now describe the rule of 2026-12-09: no hints, one unaided retry
per move, mistake limits 1 up to 8 moves and 2 from 9, and a pass chance
that counts a missed move only with a right retry (chance 0.5).

- Session grading: `page.tmpl` rewritten as one tab of nine chapters
  (rule, review, mistake limits, time, grades, Good with mistakes, pass
  chance, first rule, next); `page_figures.py` draws Figures 1–9 and the
  slide faces; the proposal tab and its CSS were removed with the owner's
  approval; the record's page ledger follows.
- Move recall: record section 3.3 holds a current table (learnable lines,
  `R*(M)` 0.9599 to 0.9883) beside the historical one, and sections 1, 2,
  3.2, 4, 5, 6.1 and 9 are labelled; `approaches.md` notes the revised
  `p_pass` (6-move example 0.709); `draw_figures.py` reads the current table
  and redraws its four figures; the page's chapters on why, meaning and
  target follow.
- Learning and Repeating: the chapter on the open difference now covers line
  choice only, with Figure 3 showing a wrong move now and before 2026-12-09.
  App & Practice record links section 4.1.
- Direction: page and record name line choice as the one open Repeating
  decision and the rebuilt catalog's counts; section 5 is labelled
  historical, and `build_page.py` reads its table instead of rerunning
  `evidence/pass_chance_at_due.py`, which fails on the current tree since the
  catalog rebuild of 2026-12-07.
- Repeating proposal, synthetic players (page and record), home page,
  project context and the reading index follow the rule.

`synthetic-clients/figures.py` failed on import since the simulator change
of 2026-12-09 (`DEFAULT_MAX_ATTEMPTS_PER_MOVE` was gone and
`calculate_session_grade` takes the line length); it now checks the worked
session against the retry chance and redraws Figure 4.

Checks on 2026-12-09: docsite build, `--check`, `--check-reader` and
`lint --strict` clean; `--check` of the session-grading, move-recall,
app-practice, direction, synthetic-clients, catalog, system-architecture,
weight-space and study generators pass; the backend unittest (98 tests) and
`npm test` pass. Not fixed here: `learning-redesign/learning_figures.py`
fails on a line ID the catalog rebuild removed, and
`fsrs-memory/fsrs_memory_figures.py --check` reports its data stale only
because the installed py-fsrs is 6.3.3, not the recorded 6.3.2.

With the owner's approval the same day, the finished handoff of the Session
Grading record (section 11.10) was deleted; section 11 keeps its heading and
the map of former section numbers, and Git history keeps the handoff at
`6dd53f8`.

## 2026-12-09 Review without hints in the app

Steps 4 and 5 of the
[accepted revision](topics/session-grading/session-grading.md#11-accepted-revision-repeating-without-hints-2026-12-09-not-implemented),
built from the [handoff](topics/session-grading/session-grading.md#11-accepted-revision-repeating-without-hints-2026-12-09-not-implemented).
The owner first chose its three open points in chat, each time the
recommended option: corrections on every response that ends a review, a
practice replay only from the result screen, and `review/abandon` kept for
leaving with a new `review/give-up`
([App & Practice record](topics/app-practice/app-practice.md#review-replays-and-leaving)).

`backend/practice_controller.py` now holds the review rule: `submit_move`
keeps each move's wrong attempts, never returns the expected move, and ends
the review as Again on a second miss or when the mistakes exceed the limit;
`give_up_review`, `replay_review` and `abandon_review` serve "I don't
remember", the practice replay and leaving (Again with a pending miss,
discarded otherwise). Every ending response carries `corrections`. A replay
writes its completion with no grade and changes no schedule; review history
and route turns skip such rows. `MLController.grade_review` grades without
scheduling. In the browser, `LessonPage.tsx` drops the hints and the relearn
prompt, adds the I don't remember button, the corrections and Play it again
as practice on the result card, and leaves a running review on Back and when
the page goes away; `grading.ts` explains each end reason, and the Repeating
page's introduction states the rule. The terminal demo stops at an
over-limit end. Part-way lines are not built (they need W2); sections 3 to 5
of the Session Grading record and the pages that explain the hints are not
yet rewritten. The App & Practice, Session Grading and system-architecture
records, the project context, the redesign plan's W4 row and `OPEN.md`
state it.

Checked: `python -m unittest discover -s backend/tests -t .` in
`.build/app-env` (98 tests, 12 new in `test_review_flow.py`); `npm run
typecheck`, `npm test` (20 pass) and `npm run build`; the terminal demo on
copies of the demo database graded Easy, Good, Hard and Again. In the
browser (Vite dev server on a scratch copy of the database) a double miss,
an over-limit end, I don't remember, a finished review with one miss
(Hard), a practice replay that left the history at one Again, and leaving
with a pending miss (saved Again) each showed as described. That check
found that React's development double mount left the review at once; the
fix keeps the mounted flag in a ref.

## 2026-12-09 Hand off the review flow and the Repeating screen

The owner asked whether an agent in a new chat would have the context for
steps 4 and 5, then asked to write the handoff into the record. The
Session Grading record gains
[section 11.10](topics/session-grading/session-grading.md#11-accepted-revision-repeating-without-hints-2026-12-09-not-implemented):
the deliverable and completion condition, why both steps land together,
what exists already, three choices left for the owner (the corrections
contract, what counts as a replay in the same session, the leaving
endpoint), what is out of scope, the records and pages to update, and the
conditions found on this machine. `OPEN.md` routes to it. No code changed.

Checked: docs build with `--check` and `--check-reader`, and `lint
--strict`.

## 2026-12-09 Simulate and evaluate by the revised rule

Step 3 of the [accepted revision](topics/session-grading/session-grading.md#11-accepted-revision-repeating-without-hints-2026-12-09-not-implemented),
started on the owner's "Start step 3". `ml/tempo_ml/simulator/grading.py`
holds `RETRY_CHANCE = 0.5` and the limits 1 (up to 8 moves) and 2 (from 9);
`calculate_session_grade` takes the line's `num_moves` and a `double_miss`
flag. `play_move` makes one retry, right with `RETRY_CHANCE`, instead of up
to five attempts each right with `R`; a simulated review ends at a second
miss or over the limit, and its `accuracy` is taken over the moves played
(the agent's reading; the accuracy arm's weight for such reviews is open).
The manifest keeps `max_attempts_per_move` (now 2) and adds
`retry_chance`. `pass_chance.py` multiplies its coefficients by `r₂^k`
with `MAX_LIMIT = 2`, so training's pass arm, the generator's hidden
`p_pass` and the days metric match the app's scheduler again. No data was
generated and no weights were fitted, as the owner asked. The Session
Grading, move-recall, synthetic-client and review-dataset records, the
project context, `OPEN.md` and the redesign plan state it.

The tests' pass-chance reference now plays a line move by move, checked
against enumeration of every outcome on lines of up to 9 moves; a 3^M
enumeration on 14-move lines did not finish.

Checked: `python -m pytest -q` from `ml/` gave 97 passed and 2 failed in
251 s. `test_backend_catalog_loads` fails on `HEAD` as well (it expects at
least four White moves per line; the rebuilt catalog has shorter
headings). `test_pyfsrs_trainer_writes_the_shared_trainers_keys` asserts
py-fsrs 6.3.2 and the environment has 6.3.3. Docs build with `--check` and
`--check-reader`, and `lint --strict`, pass. The backend is unchanged.
Environment: `.build/app-env` was created for the ML tests from the global
Python 3.13 (CPU torch 2.14.0, numpy 2.5.3, pandas 3.0.5, scipy 1.18.1)
with pytest 9.2.0 and py-fsrs's optimizer extra added; its py-fsrs 6.3.3
is not the 6.3.2 that `ml/pyproject.toml` pins.

## 2026-12-09 Grade and schedule in the backend by the revised rule

Step 2 of the [accepted revision](topics/session-grading/session-grading.md#11-accepted-revision-repeating-without-hints-2026-12-09-not-implemented),
started on the owner's "Start step 2". `backend/ml_engine.py`:
`mistake_limit` is 1 up to 8 moves and 2 from 9; `RETRY_CHANCE = 0.5`;
`p_pass` counts a missed move only with a right retry;
`grade_details(attempts, moves, gave_up=False)` takes the line's `M`
instead of counting played moves, grades a second wrong attempt on one
move or giving up as Again, and returns `ended` (`finished`,
`double_miss`, `gave_up` or `over_limit`). Asked which pass target to use,
the owner answered "0.9 (unchanged)", shown that this makes intervals about
4 to 18 times shorter. `POST /api/repertoire` sends `retry_chance`, and
the browser's `passChance` uses it, so the shown pass chance matches the
scheduler. The review flow, the Repeating screen (hints stay), the
simulator and `ml/tempo_ml/pass_chance.py` are unchanged; the app's
`p_pass` and the evaluation's now differ. The Session Grading,
move-recall and App & Practice records, the project context, `OPEN.md` and
the redesign plan state it. The pages that explain the grading rule and
the app's pass chance still show the earlier limits and are rewritten when
the revision is complete.

Checked: `python -m unittest discover -s backend/tests -t .` (86 tests;
the section 11.8 vectors and new tests for the line's `M`, the double miss
and giving up); `npm run typecheck` and `npm test` (19 pass); the terminal
demo on a copy of the demo database graded Easy, Good, Hard and Again as
asked; docs build with `--check` and `--check-reader`, and `lint
--strict`. No browser session was run.

## 2026-12-09 Record the grading rule for Repeating without hints

The owner settled the Repeating grading proposal of 2026-12-07 in chat and
asked to build it ahead of the team's confirmation of the Learning and
Repeating redesign ("go ahead, start with step 1"), without retraining
("don't run training experiment"). The Session Grading record gains
[section 11](topics/session-grading/session-grading.md#11-accepted-revision-repeating-without-hints-2026-12-09-not-implemented),
an accepted future specification: no hints, one unaided retry per move,
Again on a second miss or an "I don't remember" button, an immediate end
over the limit, corrections after the review, limits 1 (up to 8 moves) and
2 (9 or more), part-way lines, same-line replays as practice, a pass chance
with retry chance `r₂ = 0.5`, and 15 test vectors. Its status paragraph
points there. `TARGET_PASS` is left open: under the new pass chance a 0.9
target would shorten intervals about 4 to 18 times (design arithmetic in
section 11.7). The redesign plan's R20–R22 and W4, its status line and
`OPEN.md` point to the section. The App & Practice record's unresolved
Repeating behaviour notes that hints are answered and line selection stays
open, and the What comes next page says the same. No code changed; the
session grading page still explains the implemented rule and is rewritten
when the revision lands.

Measured: learnable lines by player moves in `backend/tempo_demo.sqlite`
(read-only query, section 11.3). Checked: the test vectors with a scratch
script of the section's procedure (not kept); docs build with `--check` and
`--check-reader`, and `lint --strict`, all passing. Not checked:
`docs/topics/direction/build_page.py` fails on `HEAD` as well, because
`evidence/pass_chance_at_due.py` asserts the line counts of the catalog
before the rebuild; its one changed sentence was edited in both
`index.md.tmpl` and `index.md`, and the generator's `--check` was not run.

## 2026-12-09 Bring the database page up to the rebuilt catalog

The owner asked to change the database pages to match the current
database. `opening-catalog.html` still described the catalog before the
rebuild as today's and the rebuild as not built. Its first group of
chapters now describes `backend/tempo_demo.sqlite`: 72 families, 1,962
lines (1,243 learnable, 719 headings), 450 routes and empty practice
tables; five tables, parents by position, the stored `learnable` flag and
identity by family and moves. Line 996 replaces the merged line 995 as the
session-side example, the Alekhine tree under line 982 is drawn from the
rebuilt catalog, and a new identity figure shows 982 keeping its ID while
the Hunt Variation became its route. The practice-rows figure keeps the
rows from before the rebuild, labelled so. The rebuild chapters now speak
of the rebuild as done.

The Catalog & Data record gains [catalog shape after the rebuild](topics/catalog-data/catalog-data.md#catalog-shape-after-the-rebuild-2026-12-08)
(a read-only query, no rerun) and, in decision 6, how the tool reuses
heading IDs; its open questions and page-source sections are updated.
`catalog_figures.py` reads both databases, checks both SHA-256 values and
the recorded numbers, and converts moves with the `chess` package, so it
now runs with the application interpreter.

Checked: `python docs/topics/catalog-data/catalog_figures.py --check`;
docs build with `--check` and `--check-reader`, and `lint --strict`, all
passing; the redrawn figures viewed in a browser at 1600 px. The docs
`check` command with the backend tests was not run; no backend code changed.

## 2026-12-08 The owner accepts the route-turn readings

The owner answered "Accept all three" on the agent's three readings of the
route-turn decision. The proposal records them as accepted (sections 5, 7
and 8) and `OPEN.md` no longer routes an open choice. No code changed.

## 2026-12-08 Play stored routes in turn in Repeating

The owner asked: "make Repeating play the stored routes". `review_orders`
in `backend/practice_controller.py` lists a line's own moves and its case-1
routes from `opening_line_routes`; a Repeating review plays order `k` modulo
their number, where `k` counts the player's completed Repeating reviews of
the line (owner's decisions of 2026-12-07 and 2026-12-08). Routes are
played only from the family's side. The session response gains `route`, and
the review-complete card names it. On the rebuilt catalog 33 learnable lines
get 36 more orders. Three readings of the decision are the agent's and wait
for the owner: routes stored on headings on a line's path count, case 1 is
checked at the position where the route joins the line, and duplicate
orders and other-side reviews play once or the line's own moves
([proposal, section 5](open/catalog-rebuild.md#5-proposed-schema-additions)).
The proposal, Catalog & Data record and page, App & Practice contract,
`OPEN.md` and the project context state it.

Checked: `python -m unittest discover -s backend/tests -t .` (80 tests, 5
new in `test_route_turns.py`); `npm run typecheck` and `npm test` (19
pass); in a browser on a copy of the demo database, a seeded Pterodactyl
Variation Accepted review opened with 1.e4 g6 2.d4 Bg7 3.Nf3, Geller's
order, finished Good and the card named Geller's System, with no failed
request during the review.

## 2026-12-08 Switch the app to the rebuilt catalog

The owner asked to switch the app to the new catalog, "backing up first",
and chose to leave Repeating's route turns for the next step. The database
before the switch (SHA-256 `5eb848f1...`) was copied outside the repository
and is kept in it as `backend/catalog_data/source_catalog.sqlite`, the
import tool's default source; the analysis and the database page's figures
read it. `backend/tempo_demo.sqlite` now holds the tool's catalog: 72
families, 1,962 lines, 1,243 learnable, 450 routes, empty practice tables
(CR15); SHA-256 `5f24494e93998ae17fccfc4977bbc238ac1842e3a6efdf133a27797cb4a530c2`.
`backend/store.py` gains the rebuilt schema (`position`, both game counts,
`learnable`, moves unique per family, `opening_line_routes`), takes
learnability from the `learnable` column, upgrades an older catalog in place
without losing data, and `add_line` links only the line it adds. The tool
writes with the store's schema, `hosting.py` copies the new columns and the
routes into a new hosted database, and the heading refusal now says the line
is a heading. The Catalog & Data record (status, decisions 6 to 9, schema,
implementation, storage), the proposal, `OPEN.md`, the project context, the
ML notes, the App & Practice error table, the analysis record's commands and
the database page state it.

Checked: `python -m unittest discover -s backend/tests -t .` (75 tests, 9
new for the switch); the analysis scripts rerun from the kept catalog write
their tracked outputs unchanged; a new hosted database gets the same 72
families, 1,962 lines and 450 routes; in a browser on a copy of the new
database, the API returns 1,962 lines with 1,243 learnable, the Caro-Kann
shows 39 lines to learn with no console error, a learnable line inside the
tree starts a lesson and a heading is refused; `npm run build`;
`catalog_figures.py --check`; `docsite.py build`, `build --check-reader` and
`lint --strict` (with `PYTHONUTF8=1`).

## 2026-12-08 Build the catalog import tool

The owner asked to build the import tool and chose, of the agent's
options, to install the `chess` package, to mark learnable lines with a
`learnable` column and to have the tool write a new catalog file without
switching the app. `backend/catalog_build.py` (539 lines against the
estimated 400), `backend/catalog_rules.py` (49 against 80) and 14 tests in
`backend/tests/test_catalog_build.py` (143 against 200) implement CR1 to
CR16; the counts files are copied into `backend/catalog_data/`. On the seed
catalog the tool gives 72 families and 1,243 learnable lines, median 6 own
moves, none under 5, against the analysis's 1,245, because it applies the
case split in its first merge; `tool_summary.json` and the analysis record
hold the comparison. `chess` joins `backend/requirements.txt`. The
proposal's section 6, its schema and decisions, the capability map, the
project context and the database page's tool chapter state it. The app
still reads `backend/tempo_demo.sqlite` unchanged.

Checked: `python -m unittest discover -s backend/tests -t .` (66 tests);
`catalog_figures.py --check`; `docsite.py build`, `build --check-reader` and
`lint --strict` (with `PYTHONUTF8=1`).

## 2026-12-08 Remove the trap protection and extend the four traps

The owner asked to lengthen the four protected traps to at least 5 own
moves by removing their protection, now that online games are counted.
`mixed_rule.py`, `extend_online.py` and `build_final.py` gained a
`notraps` variant; without it they write their earlier outputs. The four
traps pass CR12 on online games and are extended: the Jerome Gambit from 4
to 7 own moves, the Stockholm, Foltys and Halloween lines to 5. No
learnable line is under 5 own moves; 1,245 learnable lines in 72 families
and the headings do not change. The proposal's CR12, sections 3.7, 4 and 7,
the analysis record, the database page's CR12 figure, text, results and
decision board state it. Rerunning the earlier full run rewrote its outputs
unchanged except the fetch counters in one JSON file, which the record
notes.

Checked: `catalog_figures.py --check`; `docsite.py build`, `build
--check-reader` and `lint --strict` (with `PYTHONUTF8=1`).

## 2026-12-08 Show the accepted rebuild rules and their result on the database page

The owner asked to update the database page from the full run. The proposal's
section 4 now gives the full run's counts from the new `final_summary.json`
(`build_final.py`), with the masters-only result kept as section 4.1. On the
page, Figure 14 draws the accepted CR12 with its counts, a new Figure 15
draws the typical count by own moves in master and online games and the 5%
bar, the results chapter, its waterfall, table and own-moves chart, the
Caro-Kann and Scotch chapters with their rebuilt trees and the schema chapter
show the full run; the masters-only CR12 sits in a "Not chosen" fold, and
later figures are renumbered. Writing the page found an error in the
analysis record, which gave the counts at a joke share of 50% as those at
10%; the record now says so. After merging origin/main, `move-recall.md`
linked the deleted open choice on progress per side and now links decision 4,
and `worklog_links_checked_from` moves to 2026-12-08 because an entry of
2026-12-07 from origin/main links that deleted file.

Checked: `catalog_figures.py --check`; `docsite.py build`, `build --check`,
`build --check-reader` and `lint --strict` (with `PYTHONUTF8=1`); in a
browser at 1600 px and 390 px, the changed drawings neither overflow nor
cut off a label, and their labels are 11.9 px or larger at 1600 px.

## 2026-12-08 Keep the case-3b lines learnable

The owner decided to keep the 18 case-3b lines learnable although position
parents make most of them inner nodes. `build_final.py` adds them back after
the tree step: 1,245 learnable lines, median 6 own moves; headings
unchanged. Its `rebuild_final.json` is now the same on every run. The
owner then chose to make moves unique per family, `UNIQUE (family_id,
moves_uci)`, for the four cross-family pairs; the proposal's CR15, CR16,
section 5 and section 7 state it. Last, the owner chose to drop the ten
families with no line left, leaving 72; CR16 and section 7 state it, and
no design choice of the rebuild is open.

## 2026-12-08 Run the full rebuild with the accepted rules

`mixed_rule.py _split`, `extend_online.py 0.05 drop _split` and the new
`build_final.py` run the accepted rules on the case-split lines and then
recompute parents and headings with `rebuild.py` (new suffix and `split`
options; default outputs unchanged). 1,248 lines are learnable before the
tree step and 1,227 after it, with 364 new headings. The run found three
conflicts the rules do not settle: 18 case-3b lines that position parents
make unlearnable, four cross-family pairs with identical moves against
CR16, and ten families with no line left. The analysis record holds the
run and hashes; the proposal's section 8 lists the conflicts.

## 2026-12-08 Accept the remaining rebuild recommendations

The owner accepted the agent's recommendations on the open rebuild points:
the joke-word list and the generated heading names as they are, the
changes to catalog decisions 6 to 8 without a separate team confirmation,
the `online_games` column and `SHORT_OWN_MOVES` at 5. How the turn among
stored routes is kept stays open. The proposal's sections 3, 5, 7 and 8 and
the database page's decision board state it. The owner then chose "Count
reviews": the turn among stored routes comes from the player's completed
Repeating reviews of the line, with no new column. No design choice of the
rebuild is open; the full rebuild run is next.

## 2026-12-08 Accept the mixed CR12

The owner accepted the mixed CR12 as tested: a line is played enough when
it reaches 5% of the typical count for its own moves in master games or in
online games without bullet, joke names need 10%, and the same bar applies
to online extension below 5 own moves. The proposal's CR11 to CR13, the
settings (the masters-only `JOKE_MIN_GAMES`, `SHORT_KEEP_GAMES` and
`RARE_GAMES` retired), sections 5, 7 and 8, and the database page's CR12
chapter and decision board state it; the agent added an `online_games`
column to CR16 and section 5 as a proposal. The page's figures and results
are still from the masters-only rule.

## 2026-12-08 Drop short lines that cannot be extended

The owner decided to drop the 7 lines that pass the mixed CR12 on a few
master games but cannot reach 5 own moves in either database.
`extend_online.py 0.05 drop` gives 1,226 learnable lines, median 6 own
moves, with only the 4 protected traps under 5 own moves. The proposal's
section 7 and the analysis record hold the decision and the run; the
earlier variants' CSVs are unchanged.

## 2026-12-08 Rename the first Learning page and shorten chapter titles

At the owner's request the first page of the Learning group is now titled
"How does Learning mode work?" (its address stays `learning-why.html`),
[An opening is a tree](topics/learning-opening-tree/index.md) comes before
[Your repertoire](topics/learning-repertoire/index.md) in the navigation, and
the chapter titles of the tree page and the card chapter of the repertoire
page are shorter (the tree page's third chapter is "Example: Alekhine
Defense"), and the card chapter's opening sentence says what a card shows. Every
opening card gains a "Show lines" button, which opens the view of the
opening's lines (the repertoire's third chapter, renamed "Show lines").
Links, the [plan](open/learning-repeating-redesign.md) and the
[handoff](open/learning-repeating-handoff.md) use the new name.

## 2026-12-07 Ignore the local graphify output

The owner built a knowledge graph of the repository with the graphify skill
(`/graphify .`), scoped to Tempo's code and documents without `.docs-kit/`
and SVG/WebP images. Its output folder `graphify-out/` is about 9.8 MB of
generated files (graph JSON and HTML, report, extraction cache) and holds
absolute interpreter and root paths of this machine, so it is not shared
through Git.

- Added `/graphify-out/` to `.gitignore` and listed the folder with the other
  ignored output in [Project context](PROJECT_CONTEXT.md).
- Checks: `git check-ignore` matches `graphify-out/graph.json` to the new
  rule, and `git status` no longer lists the folder. The site build and
  `docsite.py lint --project . --strict` pass (run with `PYTHONUTF8=1`: on
  this Windows machine lint otherwise stops with a cp1252 decode error). No
  code changed, so the backend and `ml` tests were not run.
- Commit: assigned by this entry's landing commit.

## 2026-12-07 Extend short lines along online moves

The owner chose to extend along online moves where master games run out.
`extend_online.py` adds that fallback to CR13 on the lines the mixed CR12
extends. With the online bar scaled from the masters bar, 24 extended
lines stay under 5 own moves; with the CR12 pass bar below the floor
(variant 2), 7 do, besides the 4 protected traps. Both give 1,233
learnable lines, median 6 own moves. The proposal's CR13 and section 7
record the decision; the analysis record holds both variants.

## 2026-12-07 Try a CR12 rule mixing masters and online counts

The owner asked for a drop rule that mixes masters and online counts and
allows for longer lines being played less. A per-move share from each
family's first position was tried and rejected because it forgives depth
too much. Online counts without bullet were then fetched for all 1,384
lines and 82 family roots (`online_nobullet.py`), and `mixed_rule.py`
applies a threshold relative to the median count of lines of the same
length, passing a line on either database. At 5%, 992 lines are kept,
235 extended and 157 dropped; of the 221 kept for review today, 128 are
kept and 93 dropped. 46 of the 99 short lines it would extend instead of
drop have too few master games for CR13 to extend them. The analysis
record holds the attempts, numbers and hashes; nothing is accepted.

## 2026-12-07 Count online games for the lines kept for review

The owner asked to measure whether online counts settle the 221 lines CR12
keeps as rare among masters. The new `online.py` fetched, with the owner's
personal Lichess token, the online games reaching each line's end position
(every speed and rating group): 176 have 100 or more, 137 have 1,000 or
more and 45 fewer than 100; the median falls from 7,270 at 5 or 6 own
moves to 446 at 9 or more. `masters.py` now shares its `fetch()`; the
committed `classify.py` and `extend.py` outputs are unchanged. The analysis
record holds the method, results, limits and hashes; the proposal's
section 8 cites the result. No CR12 outcome is recomputed.

## 2026-12-07 Play stored routes in turn

The owner chose that in Repeating the app plays a line's own moves and its
case-1 routes in turn, so each stored order is played over time. The
proposal's CR8, sections 5, 7 and 8 and the database page's decision board
state it; the agent's proposal to take the turn from the count of completed
reviews is recorded as not accepted. Asked whether the lines CR12 keeps for
review were settled, the agent found no rule for them and added the
question to section 8. The Learning handoff records that the Repertoire
page still shows the dropped side choice and that the owner wants it fixed
when the work is ready to implement. Nothing is rerun or implemented.

## 2026-12-07 Make Learning's limits suggestions and its batch order depth first

The owner changed four parts of the Learning proposal on 2026-12-07; the
design is still a proposal pending team confirmation.

- Batch order: the default is now the main line, then a depth-first walk of
  the opening's tree, which needs no game counts. The popularity order with
  its 5% threshold stays as a player option. [Batching](topics/learning-redesign/index.md)
  gains a figure of the walk on the Caro-Kann (`caro-dfs`, computed by the
  figure script) next to the popularity figure.
- Limits: the 15 new moves per batch, one batch at a time per opening, three
  openings in study and doing overdue reviews first are now recommendations
  with a warning, never blocks. [When you can start more](topics/learning-more/index.md)
  is rewritten around the warnings; the repertoire mockups and the Why page
  wording follow.
- Repertoire ([Your repertoire](topics/learning-repertoire/index.md)): the
  screen suggests nothing new and shows what is learned, to review and to
  relearn; reviews start per opening; inside an opening every learned line
  shows its predicted pass chance and a Relearn button (one unrecorded
  session like session 1); a new batch is shown only after "Learn a new
  batch"; the state diagram shows a line failed twice going back to study.
  Lines are tapped on the tree itself, which opens a menu with Relearn and
  Review; the moves are never shown in the repertoire.
  At the owner's request the chapter on starting an opening and your side
  moved to [Studying a batch](topics/learning-study/index.md), and the chapter
  on the states of an opening was removed for now; where it goes (possibly
  Repeating) is to be discussed.
- [An opening is a tree](topics/learning-opening-tree/index.md): its third
  chapter is renamed and redrawn as an explanatory tree of the Alekhine in the
  style of the repertoire's tree, with a label at every split saying who
  chooses on which move; the last chapter gains the same splits from both
  sides. A block-shaped branch map tried first was not taken; the plan's R10
  says the app shows the repertoire-style tree and that large openings are
  still open.
  The word table on its first slide was removed and the card legend now
  points with grey arrows. Plan: R9, R26 and the new R27.
- Study: in the show step of session 1 the player can step back through the
  moves to look at them again, without replaying
  ([Studying a batch](topics/learning-study/index.md)).
- The [plan](open/learning-repeating-redesign.md) records these as R5, R7, R8,
  R11, R12 and the new R26, and lists which line is each opening's main line
  as open; the [handoff](open/learning-repeating-handoff.md) follows.
- How to show an opening with hundreds of lines (R10) is being designed with
  the owner: on the catalog, keeping one own move per position shrinks the
  Sicilian as Black from 293 lines to 37.

## 2026-12-07 Show each line's pass chance instead of per-move recall

After the scheduler change the app still showed per-move recall against
each line's own target, so a 3-move line could read "97%, Due now"
(its target is 96.6%). The owner asked to show the pass chance, as the
move recall record decided. `/api/repertoire` now gives each line its
`moves` `M`, `mistake_limit` `L(M)` and `pass_chance` `p_pass(R, M)` in
place of the per-line `target_recall`; the browser recomputes the pass
chance each minute from the live recall (`passChance` in
`frontend/src/lib/memory.ts`). Rings, bars, "chance to pass now", the due
texts, the weakest line and "Chance to pass before" show it against 0.9,
so every line is due when its shown chance reaches 90%. The per-move
recall stays in the API.

Records (move recall section 6.1, app-practice, FSRS memory, direction,
project context, open routes) and pages (direction, home, the move-recall
study, per-move recall, app-practice, FSRS memory) now say the display is
done; which weights ship stays open.

Checked: backend unittest (end to end: `moves`, `mistake_limit` and
`pass_chance` for White, Black and Both); frontend `npm test` 19 (pass
chance against the section 3.3 table), `npm run typecheck`, `npm run
build`; the built app at 1440 px and 390 px (a 3-move line due at 90%, no
horizontal overflow, no console errors). Commit hash assigned by its
landing commit.

## 2026-12-07 Schedule each line at its per-move target R*(M)

The app loaded per-move weights but made every line due when per-move
recall fell to 0.9, a pass chance of 0.729 for 3-move lines and 0.956 for
14-move lines. The owner proposed matching the move recall record in the
team chat on 2026-12-03 and, with no concern raised, asked for the
scheduler fix alone. `MLEngine.schedule_review` now takes the review's
player moves `M` (from the line and the side chosen for that review) and
schedules with a copy of the scheduler whose `desired_retention` is
`R*(M)`, so each line is due at a pass chance of 0.9; `p_pass` and
`per_move_target` follow `ml/tempo_ml/pass_chance.py`. `/api/repertoire`
adds each line's `target_recall` and each review's side; the browser keeps
showing per-move recall, now against the line's own target. Stored due
dates are not recomputed. The demo seed takes the shortest line whose
history still fits its calendar offset, because 3-move lines now get
shorter intervals. `backend/synthetic_reviews.csv` was not regenerated.

Left to their owners: showing the pass chance instead of recall
(frontend), progress per side ([open choice](open/progress-per-side.md)),
and which weights ship (move recall record, section 7.4).

Records and pages that described the line-level scheduler as current now
date it: the move recall, direction, FSRS memory, FSRS training and system
architecture records, project context, open routes and first-review timing;
the pages home, direction, the move-recall study, per-move recall, FSRS
memory, FSRS training, session grading and system architecture. The
direction page now sets `math = true`, so its formulas render.

Checked: backend unittest 52 tests (11 new in `test_line_scheduling.py`,
against the section 3.3 table and end to end for White, Black and Both);
frontend `npm test` 18, `npm run build`; the seeded demo adds 16 of 16
lines; the built app at 1440 px and 390 px (no horizontal overflow, no
console errors); docs generators `--check`, `docsite.py build`,
`build --check-reader` and `lint --strict` (0 warnings, 486 formulas);
changed chapters at 1600 px and 390 px (no text under 11 px, no overflow).
Commit hash assigned by its landing commit.

## 2026-12-07 Record the owner's answers on the catalog rebuild

The owner answered the open details of the catalog rebuild. Progress per
side: option B, "use family side only", so catalog decision 4 stays, the
redesign drops R24 and step 2 of R25, and W2 no longer stores a side in
`player_lines`. The rebuild's requirements are accepted except CR12, which
must also check general online games, not only masters games; the source
of those counts, how they combine and the thresholds are open, and every
CR12 count is masters-only until rerun. Stored lines longer than 10 own
moves keep their length; headings are recomputed after CR12 to CR14; the
source of lines is the app's current catalog. The proposal's sections 3, 5
to 8, catalog decision 4, the redesign plan, `OPEN.md` and the database
page's requirement badges and decision board state the answers. The
answered open choice `docs/open/progress-per-side.md` is deleted with the
owner's approval; Git keeps it at the parent of this entry's commit.
Nothing is rerun or implemented.

## 2026-12-04 Regroup the sidebar and rewrite nine pages for reading

The owner asked to split "Explanation and setup" and to make nine pages
easier to read. The sidebar now has The app, Memory and scheduling, and
Simulator and training; "From one move to a line" is renamed "Per-move
recall and line pass chance" and "What the simulator records" "Simulated
review dataset". The nine pages (FSRS memory, per-move recall, grading
today's rule, synthetic players, review dataset, fitting, and the three
studies) get short sidebar chapter labels, opening examples, folds for
secondary tables, defined terms and shorter claim-first sentences; every
number, formula, link and anchor is kept, and study pages keep their
research question as a heading. Krunal's proposal tab, the Learning,
Lessons, Supporting and Direction groups are unchanged.

Two audits checked every edit against the kit's writing rules and the
records; all failures were fixed. They also corrected wording the records
contradict: the A1 script, not py-fsrs, stamps sessions at midnight; "no
difference was shown" between per-move targets; metrics and loss share the
eligibility rule, not the rows; the first Good review sets S = 2; hidden
truth also trains the diagnostic arm (anatomy figure text changed); the
76.9%/58.2% pass rates are test reviews. The "21 weights per player" face
label rises from 13 to 14 so it renders above 11 px.

Open for record owners: fsrs-training.md says the FSRS optimizers do not
replay learning steps, but py-fsrs 6.3.2 does; "four places" against three
in fsrs-memory.md; "about half" of the true time in the 2026-11-13 study
is 74-81% by its medians; 3 of the 24 move-recall fits ran on CPU, not the
A100; PROJECT_CONTEXT says Repeating shows no arrows, which changed in
42a6810.

Checked: page generators `--check`; `docsite.py build`, `build
--check-reader` and `lint --strict` (0 warnings, 473 formulas); browser
checks at 1600 px (no text under 11 px) and 390 px (no overflow).

## 2026-12-04 Record clustering in both directions and the days with the app's decay

The owner asked to check the per-move recall record against the app. The new
evidence script `clustering_and_app_decay.py` (design arithmetic, no
simulation) shows two things. Under one beta-binomial model of clustered
mistakes the binomial pass chance is too high for lines that allow a mistake
and too low for lines of up to 3 moves (at R = 0.9, 14 moves: 0.956 against
0.910; 3 moves: 0.729 against 0.741); the record had said only "too high".
With the decay of the weights the app loads (w20 = 0.119761) and S = 10, a
line is due after 2.4 to 19.6 days depending on its length; the per-move
target R*(M) is unchanged. `move-recall.md` sections 3.3 and 4,
`approaches.md` and `fsrs-memory.md` (R is the recall of one move with the
app's weights; the app applies 0.9 to R directly) state this.

Checked: the script reproduces every value it adds to the record.

## 2026-12-03 Rerun the master-games steps with the case split

The owner asked to rerun the master-games steps with the 28 lines that the
case split of CR6 keeps. The new `split_cards.py` adds them to the lines
left after trim and merge, first merging them among themselves as CR5 to
CR7 say; `classify.py` and `extend.py` gain an optional input file and
output suffix and run on the result with `_split`. Four of the 28 merge
into others of the 28, so 24 are restored: 1,408 lines after trim and
merge, not the 1,412 the entry below gave, which did not merge the 28
among themselves; the analysis record marks that figure as corrected. The
master-games steps keep 21 of the 24, extend 2 and drop 1, which gives
1,234 learnable lines instead of 1,211; no earlier line changes its
decision and the median stays 7 own moves. The run fetched 42 positions
from the Lichess masters explorer into `masters.json`. `case()` moves from
`transpositions.py` to `board.py` so that both scripts use it;
`transpositions.json` is unchanged. The analysis record, the proposal's CR6
and section 4, and the page's merge and results chapters state the
result.

Checked: with no arguments, `classify.py` and `extend.py` write their
earlier outputs byte for byte; the split outputs are identical under
`PYTHONHASHSEED` 1, 2 and 3; `catalog_figures.py --check`; `docsite.py
build --project .`, `build --check-reader` and `lint --project . --strict`
pass (with `PYTHONUTF8=1`).

## 2026-12-03 Measure the move-order split after trimming

The owner asked for the case-3b split after trimming. `transpositions.py`
gains `after_trim`: for each of the 505 lines that `rebuild.py` merges, it
classifies every route along a kept line (`cards.json`) to the merged
line's trimmed end. 403 merge through the same moves, 27 through case 1, 27
through case 2, 20 through case 3a and 28 only through case 3b; with the
CR6 split those 28 stay, so 1,412 lines are left after trim and merge
instead of 1,384. The Caro-Kann and Scotch are unchanged. The second-order
effect and the master-games steps are not rerun. The analysis record holds
the method, limits and run; the proposal's CR6 and the page's merge chapter
state the result.

Checked: `transpositions.py` identical under `PYTHONHASHSEED` 1, 2 and 3,
with its earlier keys unchanged; `catalog_figures.py --check`;
`docsite.py build --project .`, `build --check-reader` and `lint --project
. --strict` pass (with `PYTHONUTF8=1`).

## 2026-12-03 Write the catalog rebuild rules as requirements

The owner asked for the rebuild's rules to be written as requirements in the
proposal, and for the database page to state them with examples so that a
reader understands how the rebuilt catalog shapes its lines without reading
anything else. Section 3 of `docs/open/catalog-rebuild.md` now states
CR1 to CR16: legal input, per family, same output every run, trim, merge
(by the same moves, by another move order with the case split, the longer
line survives, routes kept), parents by position, headings, master games,
keep, extend or drop in order, the hybrid extension, merging after
extension, identity after the rebuild and the output. Each has a check with
a line from the seed catalog and its reason; 3.7 names the nine settings.
Section anchors 3.1 to 3.6 are unchanged; sections 4 to 8 and the open
choice on progress per side cite the requirement numbers. No rule changed
and none is newly accepted; the requirements mark which parts the owner
decided.

The catalog page gains a chapter with the build order (Figure 11, so later
figures are renumbered), the terms, CR1 to CR3 and the settings. The trim
and merge, parents, master-games and tool chapters state their requirements
in full with examples, the CR6 cases in a table with an example per case,
and CR12's outcomes in a table with an example per outcome, instead of
linking to the proposal. `catalog_figures.py` labels its drawings and the
results table with the requirement numbers.

Checked: `catalog_figures.py --check`; `docsite.py build --project .`,
`build --check-reader` and `lint --project . --strict` pass (with
`PYTHONUTF8=1`); the changed chapters reviewed in a browser at 1600 px and
390 px, with no overflow and no text under 11 px at 390 px.

## 2026-12-03 Split the transposed lines by whose moves differ

The owner asked how the 228 lines whose end position another line reaches by
a different move order split by whose moves differ, and decided to keep the
alternative move sequences: "I also would like to keep the alternative move
sequences though". The new `transpositions.py` in the rebuild analysis reads
the seed catalog untrimmed and finds 52 lines in case 1 (the player's moves
the same), 46 in case 2 (the opponent's the same), 43 in 3a (both differ,
the player parts the routes) and 87 in 3b (both differ, the opponent parts
them); of the 79 learnable, 15, 17, 17 and 30. The analysis record holds the
method, limits and run.

The rebuild proposal records the owner's decision in section 7 and adds the
agent's proposals: rule 3.2 merges cases 1, 2 and 3a and keeps 3b as two
lines, and `opening_line_routes` replaces `opening_line_names` so a merged
line keeps its whole move list. Both are open in section 8. The catalog page
explains the split with a table of the four cases in its merge chapter,
draws `opening_line_routes` in Figures 1 and 21 (`catalog_figures.py`), says
which table the owner agreed to and which the agent now proposes, and gains
two rows on its decision board.

Checked: `transpositions.py` gave identical output under `PYTHONHASHSEED`
1, 2 and 3; `catalog_figures.py --check` matches; `docsite.py build --project
.`, `build --check-reader` and `lint --project . --strict` pass (with
`PYTHONUTF8=1`). The changed chapters were reviewed in a browser at 1440 px
and 390 px; at 390 px the case table scrolls sideways in its box.

## 2026-12-03 Record the conflict over progress per side

The owner asked to record a conflict found while reading the proposed
database changes: "record the conflict, we still need to discuss it".
Catalog decision 4 keeps one review schedule per (player, line) and rejects
a side in the key; the Learning and Repeating redesign (R24, R25, W2) wants
a separate repertoire and schedule per side; the catalog rebuild keeps the
practice tables' schema and trims lines from the family's side, which
removes lines the other side needs. The new open choice
`docs/open/progress-per-side.md` holds the conflict, three options with the
agent's recommendation and the strongest case against each, and what waits
on the answer. Decision 4, the redesign plan's "Not agreed yet" and the
rebuild's open questions point to it, and `docs/open/OPEN.md` routes it.
The catalog page's decision board gains one "Open" row for it. No rule or
decision changed.

Checked: `docsite.py build --project .` and `lint --project . --strict`
pass, run with `PYTHONUTF8=1` (without it the kit's lint fails to read a
UTF-8 file under the Windows code page) and with the new file marked for
Git so the site lists it.

## 2026-12-02 The unit marks are pushed; their open item is deleted

The commits from `6f29a03` on are on the remote since this day, merged with
six commits of the remote `main` in `5a1b689`; the documentation workflow
published the site. That was the last point of the open item
`docs/open/units-in-capitals.md`, whose own text said to delete it then. The
owner approved the deletion ("Yes, delete it"); the file and its line in
open work are gone, and Git keeps the file at `5a1b689`. What it said beyond
the push is in the entries below: the owner's decision on units and the names
that stay in capitals in the entry of 2026-12-01, the 30 marked cells in the
entry of this day.

Two entries below link the deleted file. Entries are append-only, so
`worklog_links_checked_from` in `docs/site/site.toml` moves from 2026-11-18
to 2026-12-03, as the kit's rule for such links says: lint checks the links
of entries from that day on. The entries of 18 November to 2 December are no
longer checked for dead links.

Checked: `docsite.py check --project .` on the commit.

## 2026-12-02 Mark the units kit 6.4.0 left in capitals

Kit 6.5.0 keeps `<span class="keep-case">` on a file the site lists
automatically, so the 30 header cells that waited for it are marked, as the
owner decided on 2026-12-01: 12 cells "< 7 d", "7–30 d" and "≥ 30 d" in
`ml/experiments/2026-11-14-fsrs-memory/results/tables.md`, and 18 cells
"Median error (d)", "Median abs. error (d)", "Mean error (d)",
"Median true (d)", "Median predicted (d)" and "Beyond 180 d" in
`ml/experiments/2026-11-13-fsrs-synthetic-v2/results/benchmark-data.md`.
The mark is written into their generators, `tables.py` and
`benchmark_data.py`; rerun with the application environment, each writes
its file byte for byte as committed. No visible wording changed.

Checked on the built pages at 1600 px: the header cells keep their
`uppercase` transform and the 30 marked units render in small letters, as
"7–30 d" and "MEDIAN ERROR (d)". A scan of the built pages finds no unit of
time set in capitals outside a mark. It still finds "pp" in seven headers on
`results/tables.md`, the FSRS memory study record and the multiplicative
memory study page, and "GB" in one deploy heading; the scan of 2026-12-01 did
not count them, and they are left to the owner.

[Units in capitals](open/units-in-capitals.md) now holds only the push of
the local commits; [open work](open/OPEN.md) routes there.

## 2026-12-02 Upgrade the kit to 6.5.0

At the owner's request: moved the `.docs-kit` pin from `0898fce` (`v6.4.0`)
to `f2666a3` (`v6.5.0`, on the kit's remote main), following the kit's
migration guide, `.docs-kit/docs/topics/releases/migration.md`. 6.5.0 keeps
`class="keep-case"` on a `span` and `<figure>` with its caption in a record
the site lists automatically, lets lint read headings with the build's
reader, tolerates tracked file names that are not UTF-8, and adds rules for
result figures and the figure plan. `requirements.txt` is unchanged.

- "New in 6.5.0" has one project-specific step, for pages with an element
  `width-sampling-comparison`. `git grep -l 'width-sampling-comparison'`
  finds no file here, so no step applies.
- Lint now reads headings with the build's reader; it reports no link
  fragment, so no link changed.
- Of the twelve kit sections the lessons record and page cite, only
  `rules/experiments/workflow.md` and `rules/site/authoring.md` changed
  files between the tags, outside the cited sections **Show the total** and
  **Generated figures**, which are word for word the same. The links move
  from `blob/v6.4.0/` to `blob/v6.5.0/`.
- Conformance check: the starter router did not change between the tags;
  strict lint passes with the new pin; the project context names the new pin
  and keeps 6.4.0 in its history.
- The units that 6.4.0 left in capitals on two listed result files are
  marked in a separate commit; see the next entry.

Built-page comparison with the baseline of 6.4.0: of the built HTML files,
the only changes besides the kit version and the versioned script and style
names are the lessons page and record and the project context page.

Checks on 2026-12-02: `docsite.py build --project .` and
`docsite.py lint --project . --strict` pass, 0 warnings and 448 formulas
compiling.

## 2026-12-02 Your repertoire: mockups of the proposed screens

A teammate's professor asked for app screens on
[Your repertoire](topics/learning-repertoire/index.md) that follow the Learning
proposal, made visual and easy for a newcomer. The page was a draft for review;
it now has five chapters, each with a mockup or diagram. The design is still a
proposal and the screens are labelled as mockups with sample content.

- Chapters: the Repertoire screen (a "today" row and one card per opening and
  side), the parts of one card, one opening as a tree coloured by batch with
  one line's memory, starting an opening in three steps (opening, side, first
  batch), and the states of an opening.
- **For the team to confirm:** the states chapter shows three states, In
  study, In Repeating and Reviews overdue. The earlier draft had a fourth,
  "Next batch ready"; the cards now show the prepared batch as a dashed block
  of the batch bar instead, since every opening in Repeating has one.
- The words table gained "batch" and "review"; the side choice and the catalog
  paragraph moved into the chapter on starting an opening; the `#side` anchor
  is kept for the pages that link to it.
- `learning_figures.py` gained the `rep-*` figures; boards on them are drawn
  from the player's side. The existing figure functions are unchanged. The tree
  and the states diagram switch to lists below 720 px.
- Checks: the generator check, `build --draft`, `lint --strict --draft` (0
  warnings) and `--check-reader` pass; the five chapters were looked at in a
  browser at 1440 px and 390 px. Not committed.

## 2026-12-02 Why Learning: a loop chapter and a day-by-day student example

A teammate asked for a chapter between the second and third with a simple
diagram of Learning, and for the student-and-exam comparison as a concrete,
visual example instead of a table. The handoff had marked
[Why Learning works the way it does](topics/learning-why/index.md) final, so
these changes wait for the owner's review. The design is unchanged and still a
proposal.

- New chapter "Learning grows your opening one batch at a time" (Figure 3):
  the loop every batch goes round, pick, study on three days, Repeating, next
  batch, around an opening whose batches are in Repeating, in study, prepared
  and later.
- The student chapter (now Figure 4) follows Sara, with a biology exam at the
  end of term, and you, with the Caro-Kann, on the days of Figure 1; the
  six-row table and its styles are removed. The journey is now Figure 5.
- The batch definition says that only your own moves count towards the 15.
- `learning_figures.py` gained `learning_loop` and `student_timeline`; the
  existing figure functions are unchanged. Both figures switch to a list below
  720 px.
- Checks: the generator check, `build --draft`, `lint --strict --draft` (0
  warnings) and `--check-reader` pass; the two chapters were looked at in a
  browser at 1440 px and 390 px. Not committed.
- Left for the owner: Figure 1's alternative text says 40 days while its
  caption and axis say 50 and 45; `memory_chart` was not changed.

## 2026-12-02 Expand the Learning proposal into a group of pages

The owner asked on 2026-12-01 for more depth: a group of pages for Learning
and one for Repeating, each starting with a page on why the mode works the way
it does, written for a newcomer, with app mockups and no comparison with the
current modes. Learning comes first. The design is unchanged and still a
proposal pending team confirmation.

- Added six proposal pages:
  [Why Learning works the way it does](topics/learning-why/index.md),
  [Your repertoire](topics/learning-repertoire/index.md),
  [An opening is a tree](topics/learning-opening-tree/index.md),
  [How popularity is measured](topics/learning-popularity/index.md),
  [Studying a batch](topics/learning-study/index.md) and
  [When you can start more](topics/learning-more/index.md).
- The former Learning page keeps its slug `learning-redesign.html` and is now
  [Batching](topics/learning-redesign/index.md), with a mockup of the batch
  panel; its study, side and start rules moved to the new pages.
- Added the figure generator `learning_figures.py`, which draws the boards and
  graphs from catalog lines 982 to 996 and is part of the generator check.
- Navigation has a "Learning (proposal)" group; home and the Repeating page
  link to the new pages; the [plan](open/learning-repeating-redesign.md) names
  the group. The Repeating group is the next step.
- After review with the owner, the first page was reworked into four slides
  with a memory chart, a main-line tree from 365chess counts and a pictured
  five-step journey; the owner marked it final. Batching gained a figure
  counting new moves, and Studying a batch a session calendar and a help
  chart.
- Added a [documentation handoff](open/learning-repeating-handoff.md) so a
  teammate's agent can continue with the Repeating group.

## 2026-12-02 Record the opening catalog rebuild proposal

The owner asked on 2026-11-30 to "rethink the openings database", with fewer
short openings and no redundancy. An analysis of the seed catalog
(read-only) found that 953 of 1,889 learnable lines end on the opponent's
move, 511 add no own move after they split from a neighbour, 478 give the
player 4 moves or fewer, and 228 lines end on a position another line
reaches by a different move order. The agent proposed trimming, merging,
parents by position, new headings, keep/extend/drop decisions from Lichess
masters counts with a joke-line list and four protected traps, and a hybrid
extension rule. The owner's decisions of 2026-12-01 and 2026-12-02 are in the
[proposal](open/catalog-rebuild.md#7-decisions); on the seed catalog the rules
leave 1,211 learnable lines. Nothing in the app changed; the owner asked for
the reusable import tool not to be built yet.

- Added: the [proposal record](open/catalog-rebuild.md), its route in
  [Open work](open/OPEN.md), a pointer from the
  [catalog record's open questions](topics/catalog-data/catalog-data.md#open-questions),
  the import tool as a `missing` row in the
  [capability map](CAPABILITY_MAP.md#capabilities), and the
  [rebuild analysis](topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md):
  scripts, cached masters counts (2,425 positions) and outputs.
- At the owner's request the page `opening-catalog.html` was rewritten as
  "The database and the catalog rebuild": the whole database explained for a
  newcomer, then the proposal, labelled as not implemented, in 15 chapters.
  Its generator `catalog_figures.py` now also reads the analysis outputs and
  fails when a number it reads is missing from the page. The page has no
  slide faces; asked, the owner answered "no slide faces" (2026-12-02). The nav label, the docs index row and the home page card
  follow the new title; the
  [catalog record's page sources](topics/catalog-data/catalog-data.md#catalog-and-data-overview-sources)
  describe the page.
- The scratch runs reported in chat broke ties between move orders by
  Python's set ordering, so their counts after trim and merge varied between
  runs; the kept scripts break ties alphabetically and gave identical outputs
  under three hash seeds. The rebuild analysis records both.

Checked: the four analysis commands rerun from the repository root with
Python 3.14.0 on the seed of SHA-256 `5eb848f1…eaa0`; 3 positions were
fetched on 2026-12-02, the rest came from the cache. Commit: assigned by its
landing commit.

## 2026-12-01 Refine the Learning and Repeating proposals

At Bogdan's request, still pending team confirmation:

- [Learning proposal](topics/learning-redesign/index.md): starting with the
  main line is a suggestion, and batch 1 can be changed like any other. The
  cap is one value, 15 new moves, instead of 12–15. Chapter 2, "What is a
  batch?", defines a batch and opens an interactive graph of the Alekhine
  Defense: it starts on the suggested first batch, and hovering a line shows
  the batch it belongs to, with your other options dotted and later batches
  greyed out; each group is taken to fill one batch to keep the example
  simple. "How we suggest batches" follows it, with the 5% threshold in its
  steps and a Caro-Kann graph coloured by batch whose shares are invented and
  labelled so. Study sessions 2 and 3 are on day 1 or 2 and day 2 or 3; the
  comparison says "User choice"; the delivery steps for the side choice stay
  only in the plan; the open items name the game counts behind popularity and
  explain the review load of the cap.
- [Repeating proposal](topics/repeating-redesign/index.md): the planner still
  picks the due lines and the app shows them by opening; the comparison has
  two columns, proposed and today; a line failed twice gets one study session
  like the first day of a batch.
- The graph's script is `docs/site/components/batch-explorer.js`, registered
  with `extra_components` in `docs/site/site.toml`.
- [Implementation plan](open/learning-repeating-redesign.md): R5 cap 15, R8
  suggested batch 1, R9 batch 1 adjustable, R19 planner order, R23 restudy
  like session 1.

Checked: `build --draft`, `lint --draft --strict` and `build --check-reader`
clean before the commit; changed chapters and every hover case of the graph
checked in a browser at 1440 px, with no script errors.

## 2026-12-01 Rework the Learning proposal page

At Bogdan's request, on the [Learning proposal](topics/learning-redesign/index.md):
the opening graph is now one dot per named catalog line, as the catalog's
family tree draws it, with a label under each line naming the move it
branches on and who chooses there, instead of one node per move, which he
found too full. The second chapter is renamed "Building the opening, starting
with the main line" and stresses that later batches grow out from the main
line. The fourth chapter, "How we suggest batches", gives three short steps
and a Caro-Kann example with shares from the 365chess.com database, read on
2026-12-01, cited in the figure. The comparison chapter, "Why we are
choosing batches by popularity", drops the player's own games and a coach's
order. Requirements R8 and R10 of the
[implementation plan](open/learning-repeating-redesign.md) follow; the plan
is still waiting for team confirmation.

Checked: `build --draft` and `lint --draft --strict` clean before the commit;
the changed chapters captured at 1440 px and 390 px.

## 2026-12-01 The units left in capitals are an open item

The owner asked for the push, the kit release and the roll-out to be kept as
open items. [Units in capitals](open/units-in-capitals.md) holds the 30 header
cells that wait for a kit release and the push of the ten already marked;
[open work](open/OPEN.md) routes there. No page changed.

## 2026-12-01 Keep the letters of units in headers set in capitals

The owner decided that a unit inside a header the theme sets in capitals keeps
its letters, as the kit's rule in `.docs-kit/rules/writing/pages.md`
(**Build-sheet pages**) asks: the unit alone goes in
`<span class="keep-case">`. This settles the point the kit 6.4.0 upgrade left
open. Before, "Move times (ms)" read as "MOVE TIMES (MS)" and "7–30 d" as
"7–30 D". No visible wording changed.

- Session grading: the header row of the grading table, "Move times (ms)" and
  "T̄ (ms)", in the page template `docs/topics/session-grading/page.tmpl` (and
  the page it generates) and in the record `session-grading.md`.
- FSRS memory study: the header "< 7 d", "7–30 d", "≥ 30 d" of the days table
  in `docs/topics/study-fsrs-memory/build_page.py` (and the page it generates),
  and in the experiment record `2026-11-14-fsrs-memory.md`.

Not marked: the result files `2026-11-14-fsrs-memory/results/tables.md` (12
header cells with "d") and `2026-11-13-fsrs-synthetic-v2/results/benchmark-data.md`
(18). The site lists them automatically, and the kit admits no `class`
attribute in the raw HTML of such a file (`ADMITTED_HTML` in
`.docs-kit/tooling/source_pages.py`), so a `keep-case` span there renders
without its class and the unit stays in capitals. These headers wait for the
owner's choice.

Checked: a scan of all 67 built pages for text set in capitals found 40
header cells with a unit in small letters before the change and 30 after, all
in those two result files; `docsite.py check --project .` passes 5 steps.
Left as they are: names in capitals, such as commit hashes in worklog
headings, table names such as `opening_families`, "ReLU", and "v1" or "v2".

## 2026-11-30 Propose Learning in batches and Repeating by line

Bogdan and an agent discussed a redesign of Learning and Repeating; he chose
its status in his words: "Proposal pending team confirmation". Nothing in the
app or in the records that describe it changes.

- Two proposal pages, each declaring `page_only = "proposal under discussion"`:
  [Learning](topics/learning-redesign/index.md) (batches prepared by
  popularity, four rules, batch order by reach, three study sessions within
  four days, side choice) and [Repeating](topics/repeating-redesign/index.md)
  (review by line, no hints until the review ends, restudy after two failed
  reviews).
- At his request they replace "Learning and Repeating" in navigation; that
  page is hidden with `hidden = true`, still built and linked from other
  pages, so the change can be reverted. The home page links the proposals.
- [Implementation plan](open/learning-repeating-redesign.md), marked waiting
  for team confirmation, with requirements R1–R25 and workstreams W1–W7, and
  its route in [Open work](open/OPEN.md).

Checked: `build --draft` and `lint --draft --strict` clean before the commit,
then `build` and `lint --strict` on the commit. Pages captured with a browser
at 1440 px and 390 px; two narrow-width overflows in the move tree's legend
and locked node, and a hidden Proposal column on a phone, were fixed. No
popularity data exists yet, so the pages show no worked numbers. Not done:
the kit's delegated page author; the agent wrote the pages itself.


## 2026-11-30 Render the site once in the Pages workflow

The owner asked for it ("fix ci renders") after the upgrade to kit 6.4.0
reported that the [Pages workflow](../.github/workflows/pages.yml) rendered
the site twice: its build step, and strict lint, which rendered every page
again to prove the build current. The build step now runs
`docsite.py build --project . --notes` and the lint step
`lint --project . --strict --built`, the two commands `docsite.py check`
runs since 6.4.0. No step between them changes a source, which is the
condition the kit's validation rule names for `--built`. The uploaded
artifact is `.build/docs` as before.

Checked: `docsite.py check --project .` passes 5 steps locally with the same
two commands. Not measured: the workflow's time before and after; the first
run on `main` after this commit is its check.

## 2026-11-30 Upgrade the kit to 6.4.0

At the owner's request: moved the `.docs-kit` pin from `d943a36` (`v6.3.1`)
to `0898fce` (`v6.4.0`, on the kit's remote main), following the kit's
migration guide, `.docs-kit/docs/topics/releases/migration.md`. 6.4.0 lets
`docsite.py check` render the site once: its build runs with `--notes`, and
its lint and trial publish run with the new `--built`, which reads that build
and refuses a site built with the new `--draft`. The shared theme keeps the
letters of code, formulas and text marked `class="keep-case"` inside
headings and labels set in capitals. Six rule sentences changed.
`requirements.txt` is unchanged.

- "New in 6.4.0" asks nothing of a project. `docs/site/site.toml` declares no
  `build --check` among its `[[checks]]`; the two it declares, the page
  generators and the backend tests, are unchanged. No step applies.
- The kit's rule files changed between the tags in `rules/records.md`,
  `rules/site/publication.md`, `rules/site/validation.md` and
  `rules/writing/` (explanations, figures, math, pages). Of the twelve kit
  sections the lessons record and page cite, only
  `rules/records.md#numbers-and-staleness` changed: it gained one sentence
  about ratios. Its three quoted phrases are still there word for word, as
  are the quotes of the other eleven sections, so the links move from
  `blob/v6.3.1/` to `blob/v6.4.0/`.
- Conformance check: the starter router did not change between the tags;
  strict lint passes with the new pin; the project context names the new pin
  and keeps 6.3.1 in its history.
- A look at the capitals: some table headers and headings, set in capitals
  by the theme, hold a plain unit or name whose small letters carry meaning,
  such as "(ms)" and "d" for days. Marking them `keep-case` is left to the
  owner; no page changed in this upgrade.

Built-page comparison with the baseline of 6.3.1: of 67 built HTML files, the
only change besides the kit version and the versioned script and style names
is the project context page.

Checks on 2026-11-30: `docsite.py check` passes (build, `lint --strict` with
0 warnings and 448 formulas compiling, trial publish, page generators, 41
backend tests), run in this checkout and again in a fresh clone of the final
commit.

## 2026-11-29 Upgrade the kit to 6.3.1

At the owner's request: moved the `.docs-kit` pin from `17393e9` (`v6.2.0`)
to `d943a36` (`v6.3.1`, on the kit's remote main), following the kit's
migration guide, `.docs-kit/docs/topics/releases/migration.md`. 6.3.0
remembers the reader's Also show switches and the Slides switch once for the
site, under the local-storage keys `reader-also-show:<site name>` and
`reader-slides:<site name>`, where each page had `foldlayers:<path>` and
`readerslides:<path>`; it lets a topic page name chapter groups with a line
`<!-- group: Name -->`, keeps `data-reader-group` on a section, and adds the
frontmatter keys `reader_title` and `reader_unit`. 6.3.1 keeps a page's own
`<details class="topic-overview">` before its first chapter as the reader's
About box. `requirements.txt` is unchanged.

- "New in 6.3.0" asks nothing of a project. `git grep` outside `.docs-kit`
  finds no `chapter-reader`, `topic-overview`, `data-reader-group`,
  `data-reader-title`, `data-reader-unit`, `reader_title`, `reader_unit`,
  `<!-- group:`, `foldlayers`, `readerslides`, `reader-also-show` or
  `reader-slides`. The project's one browser check,
  `docs/site/checks/browser_checks.cjs`, reads no local-storage key; the
  `localStorage` matches are the app's own storage in `frontend/`,
  `prototype/` and the pages that describe it. No step applies.
- The kit's rule files changed between the tags only in
  `rules/site/authoring.md` (section "Authoring paths": group marker, the two
  frontmatter keys, leaving a page's own reader) and `rules/site/reader.md`
  (Also show and Slides for the whole site, `reader_unit`). The lessons record
  and page cite `rules/site/authoring.md#generated-figures`, which did not
  change; every cited heading and quote is as it was, so their links move from
  `blob/v6.2.0/` to `blob/v6.3.1/`. `lint --since 9c72a71` names only the
  lessons page, for those links.
- Conformance check: the starter router did not change between the tags;
  strict lint passes with the new pin; the project context names the new pin
  and keeps 6.2.0 in its history.

Built-page comparison with the baseline of 6.2.0: of 50 built pages, the only
HTML change besides the kit version and the versioned script and style names
is the project context page.

Checks on 2026-11-29 (Playwright, 1600x1000, against a loopback server):
on How FSRS models memory, Math under Also show was off; switched on, its
fold opened and local storage held `reader-also-show:Tempo` = `["math"]`.
On From one move to a line, opened next, Math was on and its fold open. At
1600 px and 390 px From one move to a line has no horizontal overflow
(`scrollWidth` equals `clientWidth`) and no broken image. Build and
`lint --strict` pass (0 warnings, 448 formulas compile), and
`docsite.py check` passes, run again on the final commit.

## 2026-11-29 Upgrade the kit to 6.2.0

At the owner's request: moved the `.docs-kit` pin from `5c5a911` (`v6.1.1`)
to `17393e9` (`v6.2.0`), following the kit's migration guide,
`.docs-kit/docs/topics/releases/migration.md`. 6.2.0 corrects the zoom view
(every picture and drawing a reader can enlarge is now a stop for the Tab
key, Enter or Space opens it, Esc returns focus to it) and changes what the
figure helper `figure` writes: the box around a drawing is a plain
`<div class="figure-scroll">`. `requirements.txt` is unchanged.

- Step "Regenerate figures written with the kit's helper". Point 1: the two
  generators that import the helper are
  `docs/topics/fsrs-memory/fsrs_memory_figures.py` and
  `docs/topics/move-recall/draw_figures.py`; both `--check` pass with the
  pages unchanged, because yesterday's workaround already wrote the plain
  box. The workaround, a regular expression after the call in `chart()`, is
  deleted: the helper writes the plain box itself, and the nine built
  figure boxes of the FSRS memory page are byte for byte the same. Point 2:
  no project style sheet gives a drawing a minimum width or a
  `.figure-scroll` an `overflow-x`; the one remaining rule,
  `.network-plate .figure-scroll`, only paints the plate. The focus rule
  `.sa-scroll:focus-visible` in `system-architecture.css` matched a box that
  lost its `tabindex` on 2026-11-28, so it is deleted. Point 3: four
  hand-written boxes were left around the drawings of From one move to a
  line (`docs/topics/move-recall/index.md`, its Figures 1 to 4); they lost `role="region"`, `aria-label`, `tabindex="0"` and
  `data-reader-horizontal` after `scrollWidth` equalled `clientWidth` in
  each at 390 px (291) and at 1920 px (1,383). The tables' scroll boxes keep
  theirs. Done when: `git grep -n 'figure-scroll" r[o]le' -- docs` finds
  nothing.
- Correction to the entry of 2026-11-28 "Drop the scroll regions around
  drawings that no longer scroll", which says "the four chart wrappers of the
  move-recall page" stay. Measured on 2026-11-29: the topic `move-recall`
  has four such wrappers, in the page source, not written by the helper
  (the open-work record said so); the study page `study-move-recall` has six
  chart wrappers (`smr-scroll`) that do scroll at 390 px, owned by
  [the open-work record](open/study-move-recall-charts.md) and left as they are.
  The four of `move-recall` are cleaned now, as said above.
- "Look at three things" and "New in 6.2.0": the sidebar foot shows
  the kit version and the build time; `html/build-info.js` is written; no
  check of the project lists the files of the built site or names a menu
  element. Every drawing the reader can enlarge is a Tab stop; no check of
  the project counts stops or roles.
- The kit's rule files changed between the tags in `rules/engineering/code.md`
  (size of an option), `rules/engineering/delivery.md` (new section "What an
  approval covers") and `rules/site/authoring.md` (zoom view text). Every
  heading and quote the lessons record and page cite is as it was, so their
  links move from `blob/v6.1.1/` to `blob/v6.2.0/`.
- The project context names the new pin and keeps 6.1.1 in its history.

Built-page comparison with the baseline of 6.1.1: of 50 built pages, the only
HTML changes besides the kit version and the versioned script and style
names are From one move to a line (the four boxes above), and the lessons page and record (kit links).
`system-architecture.css` changed by the deleted rule.

Checks on the How FSRS models memory page at 1920x1080 and 390x844 (Playwright):
the box has no role and no tabindex and does not scroll (`scrollWidth` 1,381
and 289 against `clientWidth` the same); the drawing has `tabindex="0"` and
`data-zoom-key`; Enter on it opens `.lb-overlay`, Esc closes it and focus is
back on the drawing; after a click on the drawing and Esc, ArrowRight still
turns the chapter. The project's browser check (`browser_checks.cjs`) passes on the FSRS
memory and From one move to a line pages. Build and `lint --strict` pass (0
warnings, 448 formulas compile), both generators pass `--check`, and
`docsite.py check` passes all five steps (backend tests 41 OK), run again
on the final commit.

## 2026-11-28 Drop the scroll regions around drawings that no longer scroll

Since the drawings fit their column, 26 wrappers around drawings no
longer scrolled at 390 px or at 1920 px (`scrollWidth` equal to
`clientWidth`) but still announced a focusable region to scroll
horizontally. Each lost `role="region"`, `tabindex="0"`,
`data-reader-horizontal`, its `aria-label` and any `overflow-x:auto`
style; every drawing keeps its own `aria-label` or `<title>`/`<desc>` and
its caption. Eight are in Grading a review (`page.tmpl`), seven in How the
app is built (`index.md.tmpl`), one in Learning and Repeating (Figure 2,
`index.md`), one in Fitting FSRS weights (Figure 4, `index.md.tmpl`) and
nine in How FSRS models memory. The kit's `figure()` helper writes the
wrapper of those nine, so `fsrs_memory_figures.py` replaces it with a plain
`<div class="figure-scroll">` after the call; the three generated pages are
regenerated. Table wrappers keep theirs, and the four chart wrappers of the
move-recall page still carry `role="region"` and `tabindex="0"` (they fit
too) until the owner decides on that topic.

## 2026-11-28 Fit drawings to their column instead of panning them

The owner's decision on the drawings that kept a minimum width inside a
sideways-scrolling box (kept for the owner in the 6.1.0 entry): "the img
shouldnt go out on the side of the slide, it sohuld fit the slide and if u
wanna see it better on small screens u zom in", and for this round: "do the
cleanups". The kit's figure rule since 6.1.0
(`.docs-kit/rules/writing/figures.md`, "Figures and comparisons") says the
same: a drawing fits its column and nothing makes the reader pan it; its
labels are at least 11 px in a window of 1280 px or wider; in a narrower
column it shrinks and the reader opens it full-screen and zooms.

Removed every rule that gave a drawing a minimum width wider than its
column or scrolled one sideways; tables keep their scroll boxes and minimum
widths:

- How FSRS models memory: `.figure-scroll` lost `overflow-x:auto` and `svg.fm-chart`
  lost `min-width:720px` in `fsrs-memory.css` (nine figures).
- Fitting FSRS weights: `.ft-wide {min-width:660px}` and the minimum width
  of `.ft-fig` (600 px; its 760 px maximum stays) in `fsrs-training.css`;
  `build_page.py` no longer wraps a chapter figure in a scroll region, and
  the page is regenerated (six figures, plus Figure 4 in the template).
- Learning and Repeating: `.lr-scroll {overflow-x:auto}` and
  `.lr-scroll > .lr-wide {min-width:900px}` in
  `learning-and-repeating.css` (Figure 2, `#move-check`).
- Fitting on FSRS memory: `build_page.py` no longer wraps a figure in a
  scroll region with `min-width` 900 or 1066 px; the page is regenerated
  (six figures).
- Grading a review: `page_figures.py` no longer gives its five figures
  `min-width:716px`, and the three drawings written in `page.tmpl` lost the
  same; the page is regenerated.
- How the app is built: `.sa-scroll` lost `overflow-x:auto` and
  `overscroll-behavior-x:contain`, and the 780 and 900 px minimum widths of
  its drawings and picture went, in `system-architecture.css`.

Kept, for the owner to decide: the six figures of the Line-level or
per-move recall page are charts built of HTML boxes, not drawings, and keep
`.smr-scroll > .smr {min-width:620px}` in a sideways-scrolling box. Without
it they shrank at 390 px, but their HTML labels overlapped (the axis ends
of Figure 1, the band names of Figure 4), and the zoom view opens only a
drawing or a picture. Figure 4 holds one drawing inside such a chart; it is
the one drawing that still scrolls, at 390 and 768 px and in the Two
chapters view at 1600 px. Fitting them needs those charts redrawn.

Hand-written wrappers keep their `role="region"`, `tabindex` and
`aria-label`, some of which still say the box scrolls; they are page text
and left for a later page edit. The standalone
`system-architecture/system-architecture.html`, which `build_page.py` reads
only for its drawing, keeps its own `min-width: 900px`; no page loads its
style.

The browser check `docs/site/checks/browser_checks.cjs` follows the rule:
below a 1280 px window its text-size check leaves out the labels of
drawings in the content, which now shrink with the column. HTML text is
still checked at 390 px.

Fit, measured on all 15 reader pages at 390, 768 and 1600 px in the One
and Two chapters views (every `main svg[viewBox]` and `main img` of the
shown chapters wider than its box or panned by a scroll box): before
39, 39, 33, 39, 0 and 39 drawings (390 One, 390 Two, 768 One, 768 Two,
1600 One, 1600 Two; 189 in all); after 1, 1, 1, 1, 0 and 1, all of them
Figure 4 of the Line-level or per-move recall page above. No page
overflows sideways at any width, before or after. In the Two chapters view at 1600 px the column is
about 560 px, so the How FSRS models memory figures were panned there too. In the One
chapter view at 1600 px the smallest label of the three drawings looked at
is 16.8 px (How FSRS models memory, Figure 1), 18.6 px (Fitting FSRS weights, Figure 4)
and 14.8 px (Learning and Repeating, Figure 2). A click opens each in the
zoom view at 390 px.

Checks: build and `lint --strict` pass (0 warnings, 448 formulas on 11
pages compile); the three changed generators pass `--check`; and
`docsite.py check` passes all five steps (build, strict lint, trial
publish, page generators, backend tests 41 OK). Before its change the
browser check failed on the How FSRS models memory page only at 390 px, with drawing
labels of 4.3 px; after it, the check passes on the How FSRS models memory, Fitting FSRS weights,
Learning and Repeating, Fitting on FSRS memory, Grading a review and How
the app is built pages. The
captures are in the untracked `.build/upgrade-6.1.1/`. The commit hash of
this entry is assigned by its landing commit.

## 2026-11-28 Upgrade the kit to 6.1.1

At the owner's request: moved the `.docs-kit` pin from `293b9f8` (`v6.1.0`)
to `5c5a911` (`v6.1.1`), following the kit's migration guide,
`.docs-kit/docs/topics/releases/migration.md`. 6.1.1 is a patch with no
migration step: the zoom view now enlarges a drawing by its own size, so
lines set to keep their width keep it. `requirements.txt` is unchanged.

- No kit rule file changed between `v6.1.0` and `v6.1.1`, so the lessons
  record and page move their links from `blob/v6.1.0/` to `blob/v6.1.1/`
  and every cited heading and quote stays as it was.
- The project context names the new pin and keeps 6.1.0 in its history.

Checks: see the entry above, which lands the drawing cleanup on this pin and
runs the checks on the final commit.

## 2026-11-28 Upgrade the kit to 6.1.0

At the owner's request: moved the `.docs-kit` pin from `5afd204` (`v6.0.0`)
to `293b9f8` (`v6.1.0`, on the kit's `origin/main`), following the kit's
migration guide, `.docs-kit/docs/topics/releases/migration.md`.
`requirements.txt` is unchanged.

- The one step for a project from 6.0.0, "Add the offer of the owner's
  global instructions", needs nothing: `AGENTS.md` already has the section
  "Offer the kit owner's global instructions", word for word as in the
  starter router, and it names
  `.docs-kit/docs/topics/global-agent-instructions/global-agent-instructions.md`.
- The Open work entry is the menu's first line on every page, with 15
  lines; the site is not locked, so nothing changes for it.
- Every page with a drawing or picture in its content now loads
  `lightbox.js` and opens it full-screen on a click: 15 built pages, the
  page of the weight-space record included. A click on the first drawing of
  the FSRS memory page opened the zoom view.
- The math renderer now loads only on the 11 pages with a formula. None of
  the 15 pages with the chapter reader loads `fold-controls.js`; four of
  them load `assets/fold-controls.css`. The built fonts folder no longer holds the
  IBM Plex Sans files for the weights 500 and 600; no project stylesheet
  named them. No project style or check relied on the dimmed neighbours of
  the shown chapter.
- `slideFaces` no longer reports small drawing labels below 1280 px. The
  project's browser check never expected that problem, so it needs no
  change.
- Kept, for the owner to decide: some drawings still get a minimum width
  inside a sideways-scrolling box so their labels stay at 11 px in a phone
  column. The kit's figure rule now asks that a drawing fit its column and
  that the reader enlarge it instead. They are the nine `network-plate`
  figures of the FSRS memory page (`min-width: 720px`), the six `ft-fig`
  drawings of the FSRS training page (`min-width: 600px`) and the
  `move-check` figure of the Learning and Repeating page
  (`min-width: 900px`). No kit check fails on them.
- The lessons record and page cite kit rules at the pinned version, so their
  links move from `blob/v6.0.0/` to `blob/v6.1.0/`. Of the cited rule files
  only `rules/site/authoring.md` changed, outside the cited section
  "Generated figures"; every cited heading and quote exists at `v6.1.0`.
- The project context names the new pin and keeps 6.0.0 in its history.

Checks: build and `lint --strict` pass (0 warnings, 448 formulas on 11
pages compile), and `docsite.py check` passes all five steps (build, strict
lint, trial publish, page generators, backend tests 41 OK). The browser
check `docs/site/checks/browser_checks.cjs` passes on the lessons, FSRS
memory, FSRS training and Learning and Repeating pages: at 1600 and 390 px
every chapter shows one slide face (9, 8, 8 and 5 chapters), no text is
below 11 px, no drawing label is below 11 px, and nothing overflows
sideways. A capture script checked the home page and the FSRS memory page
at 1600 by 1000 and 390 by 844 px: no horizontal overflow, no script
error, and the sidebar's last line reads "Built with the documentation kit
6.1.0". The captures are in the untracked `.build/upgrade-6.1/`. The
commit hash of this entry is assigned by its landing commit.

## 2026-11-28 Upgrade the kit to 6.0.0

At the owner's request: moved the `.docs-kit` pin from `eb9086d` (`v5.10.0`)
to `5afd204` (`v6.0.0`, on the kit's `origin/main`), following the kit's
migration guide, `.docs-kit/docs/topics/releases/migration.md`.
`requirements.txt` is unchanged.

- The one step for 6.0.0: the kit's copy of its owner's global agent
  instructions moved to
  `.docs-kit/docs/topics/global-agent-instructions/global-agent-instructions.md`.
  The section "Offer the kit owner's global instructions" in `AGENTS.md` now
  names that path, with the text the guide gives; it matches the starter
  router. No other project file named or linked the old path.
- The lessons record and page cite kit rules at the pinned version, so their
  links move from `blob/v5.10.0/` to `blob/v6.0.0/`. No file under `rules/`
  changed between the two versions, and every cited heading exists at
  `v6.0.0`.
- The project context names the new pin and keeps 5.10.0 in its history.

Checks: build and `lint --strict` pass (0 warnings), and `docsite.py check`
passes all five steps (build, strict lint, trial publish, page generators,
backend tests 41 OK). The browser check `docs/site/checks/browser_checks.cjs`
on the lessons page passes again: at 1600 and 390 px all nine chapters show
one slide face each and every face is captured, with no text below 11 px,
no horizontal overflow and no broken image. At 5.10.0 the same check had 18
failures, one per face capture, because the reader kept growing the
document once the capture removed a face's height limits; 6.0.0 corrects
that in the reader. A capture script checked the home page, the Learning and
Repeating page and the sidebar at 1600 by 1000 and 390 by 844 px: no
horizontal overflow, no text below 11 px, the kit line reads 6.0.0,
"Open work" (15) is the menu's first entry, and the Studies group closes and
opens again. The captures are in the untracked `.build/upgrade-6.0/`. The
commit hash of this entry is assigned by its landing commit.

## 2026-11-28 Upgrade the kit to 5.10.0

At the owner's request: moved the `.docs-kit` pin from `679c4bf` (`v5.8.0`)
to `eb9086d` (`v5.10.0`, on the kit's `origin/main`) in `3a1dba9`, following
the kit's single migration guide, `.docs-kit/docs/topics/releases/migration.md`.
`requirements.txt` is unchanged.

- Router: `AGENTS.md` gains the row for discussing a feature, an experiment
  or a change of direction before work starts, before the row for assigning
  work, and its upgrade row now names the one migration guide instead of the
  removed per-version guides. Its rows now match the starter router's rows.
- Links to removed guides: no current project file links a per-version
  migration guide, so lint gives no such note. Older worklog entries keep
  their links as written.
- Sidebar: every page now ends its menu with the repository link and the kit
  line ("Built with the documentation kit 5.10.0" and the build time), every
  menu group can be closed and opened again, and the menu starts with
  "Open work" and the number of lines in `docs/open/OPEN.md` (15). The site
  is public and not locked, so the entry shows by default; the open-work list
  was already published as a Reference page, so the entry exposes nothing new.
- Folds: the one `dead-end` fold, "The compared rules in numbers" on the
  session grading page, is now labelled "Not chosen"; it stays as it is.
- New lint notes: the home page's Figure 1 was never cited, so the text that
  introduces the practice loop now links it. The other notes are the
  worklog's historical links (11) and the generated
  `benchmark-data.md` link to the experiment's former `SUMMARY.md` (1),
  which point to project files moved or removed earlier, not to kit files,
  and the slide-face notes the lessons and
  multiplicative-memory pages already accept.
- The lessons record and page cite kit rules at the pinned version, so their
  links move from `blob/v5.8.0/` to `blob/v5.10.0/`. Every cited heading
  still exists at `v5.10.0`; the cited guides changed only by added
  sentences, and the quoted sentences are unchanged.

Checks: after the move, build and `lint --strict` pass (0 warnings),
`--check-reader` passes (15 reader pages), and `docsite.py check` passes all
five steps (build, strict lint, trial publish, page generators, backend tests
41 OK). A capture script checked the home page, the Learning and Repeating
page and the sidebar at 1600 by 1000 and 390 by 844 px: no horizontal
overflow, no text below 11 px, the kit line reads 5.10.0, "Open work" is the
menu's first entry, and the Studies group closes and opens again on a click.
The captures are in the untracked `.build/upgrade-5.10/`.

The project's browser check `docs/site/checks/browser_checks.cjs` on the
lessons page does not pass at 5.10.0. At 1600 and 390 px all nine chapters
show one slide face each, no text is below 11 px, and there is no horizontal
overflow and no broken image, but the capture of every slide face fails (18
failures): the kit's `captureElement` times out in `scrollIntoViewIfNeeded`
because the face never stops moving. Measured on the `drift` chapter at
1600 px after the helper removes the height limits of the face's ancestors:
at 5.10.0 the document grows by about 1,550 px every frame (2,678, then
5,343, 6,894 and 8,445 px), while a build of the same project sources at
5.8.0 stays at 2,347 px with the face at rest. This is a defect between the
kit's reader and its capture helper, not in Tempo's sources, and is reported
to the owner of the kit; the required checks above do not run this check.
The commit hash of this entry is assigned by its landing commit.

## 2026-11-27 Allow early first reviews

A selected line can receive its first graded review before its scheduled time. The review saves the grade, initializes memory and schedules the next review. Unhinted practice remains ungraded. Locally, 41 backend tests, 18 frontend tests and the frontend build passed. Hosted deployment remains to be verified.

## 2026-11-27 Upgrade the kit to 5.8.0

At the owner's request: moved the `.docs-kit` pin from `b176311` (`v5.6.1`)
to `679c4bf` (`v5.8.0`, on the kit's `origin/main`). 5.7.0 needs no
migration step; `requirements.txt` is unchanged.

- 5.8.0 opening decision: no topic page has text before its first chapter,
  so strict lint gives no "word(s) stand before the first chapter" warning
  and no page needs `opening = "keep"` or a restructure. The release notes
  predicted this for Tempo.
- 5.7.0 changes checked against the project: no `[theme_colors]` table, so
  the site and generated figures keep the kit's colours; the page generators
  still pass `--check` under the tighter figure palette check; the browser
  check `docs/site/checks/browser_checks.cjs` and the pages use none of the
  removed reader hooks and no fold title that starts with "(open) ".
- The lessons record and page cite kit rules at the pinned version, so their
  links move from `blob/v5.6.1/` to `blob/v5.8.0/`. Of the cited guides only
  `rules/site/authoring.md` changed; its **Generated figures** section still
  holds the quoted sentence, and the other cited files are unchanged.

Checks: before the move, build and `lint --strict` pass (0 warnings). After
it, `docsite.py check` passes all five steps (build, strict lint, trial
publish, page generators, backend tests 41 OK) and `--check-reader` passes
(15 reader pages). The browser check passes on the lessons page at 1600
and 390 px: nine chapters with one slide face each, no small text, no
horizontal overflow and no broken image. In the captures the new icon row,
the floating stepper ("1 of 9") and the Full chapter row show at 1600 px.
At 390 px "Continue reading" sits just above the stepper, as the kit's
reader styles intend, and covers the last lines of a chapter's opening view
until the reader scrolls. The commit hash is assigned by this entry's
landing commit.

## 2026-11-26 Lead the lessons page with four lessons; mark the refactor done

Merged `page/lessons-2` (`150967b`). At the owner's request the lessons page
opens with a new chapter "Four lessons" (`four-lessons`): an experiment
must end, with its code, results, weights and decisions moved to their
permanent homes; find reusable components before writing code; change the
code and its record together, one home per fact; and agents are not
perfect, so the person who accepts the work checks it (read what a report
verified, inferred and left unchecked, recompute a number, look at the
captures, read the diff). Each lesson cites its evidence chapter and the
kit rule behind it. Chapter `the-fix` now shows the refactor as done, with
its commits, the tree as built and the equivalence results; the open
cluster and dataset items stay linked to open work. The record gains the
four lessons (section 11), dated "since 2026-11-26" notes where a counted
fact became historical, and a correction of the coordinator's notes: the
anchor that broke the "Grading a review" merge was the review dataset
record's renamed section 3.2, not session grading 4.1. The reading index
and the `lessons-record` description no longer call the refactor proposed.

Checks after the merge: build, `--check`, `--check-reader` (15 reader
pages), `lint --strict` (0 warnings), `docsite.py check` (5 steps),
backend (41 OK), `ml` (91 passed), frontend (18 passed), browser face and
text-size checks on the lessons page; all nine faces looked at in captures
at 1600 and 390 px. The commit hash is assigned by this entry's landing
commit.

## 2026-11-26 Refactor the experiments: one record per study, shared code once

The owner approved the scope on the lessons page and asked to do it in the
same push as the site refactor. Two authors worked in parallel; both parts
merged into `site-refactor`.

Part A, records (`11e06f3`, `7605e78`, merged in its own commit):

- Each experiment's `SUMMARY.md` is renamed to `<folder-name>.md` and is now
  the one record of its study; facts that existed only in the three
  `docs/topics/study-*/study-*.md` records moved into a section "Page
  figures and number sources", citing sections, table rows and result keys
  instead of line numbers. The three study records are deleted (tracked and
  recoverable at `ee92f03`); every number in them was checked against the
  experiment records. The published URLs stay: the `study-*-record`
  source pages now point at the experiment records, and each study page
  declares `page_only` naming its record.
- References to `SUMMARY.md` dropped from 95 lines in 24 files to deliberate
  mentions (worklog, frozen run output, dated history).
  `worklog_links_checked_from` moves to 2026-11-18 because the 2026-11-17
  entry links the old name; `record_roots_exclude` names one generated run
  output file of 2026-11-13 that links `../SUMMARY.md`.
- Correction notes, results untouched: 2026-11-14 names its pin `ea3d01d`
  and explains the reversed sign legend of `tables.py` line 27; 2026-11-13
  explains that its "Reproduce" commands need the layout at `825e9d8` and
  data from `09f8a22` with `code.diff`; 2026-11-16 states what is known of
  attempts 5 to 7.

Part B, shared code (`d615ed6`, `22ecadc`):

- `tempo_ml.fsrs.train --trainer pyfsrs` fits with py-fsrs's `Optimizer`
  through the trainer's own load, split, score and write path;
  `fsrs[optimizer]` moved into the `train` extra.
- `tempo_ml/evaluate/score.py` (dataset and split loader, weights loader,
  defaults, constant and perfect-predictor baselines, gap closed) and
  `tempo_ml/evaluate/compare.py` (one paired bootstrap, estimator named:
  mean of per-client log-loss differences b - a, negative favours b), each
  with a CLI and tests; 18 new tests, 91 in all.
- `docs/development/ml.md` documents the commands, the new-experiment
  convention (record `<date>-<name>.md`, own `config.json`, run script that
  calls only `tempo_ml`, committed pin, no `code.diff`, running totals,
  reproduction commands) and dataset manifests in `sha256sum` format checked
  with `sha256sum -c`. The capability map moves the three built needs to
  Capabilities and records the owner's decisions on the other rows.
- Equivalence: on a tiny generated dataset `--trainer pyfsrs` and the
  2026-11-16 `train_pyfsrs.py` gave identical parameters and metrics;
  `gap_closed` reproduces the 16 gap-closed values stored in the 2026-11-16
  `scores.json` (rechecked by the coordinator for A1 and A1c). The bootstrap
  could not be checked against recorded intervals: no per-client losses
  were retained.

The project context's repository map now names the renamed record.

Checks after both merges: build, `--check`, `--check-reader` (15 reader
pages), `lint --strict` (0 errors, 0 warnings), `docsite.py check` (build,
lint, trial publish, eleven page generators, backend tests), `ml` pytest
91 passed, backend 41 OK, frontend 18 passed, and the browser face and
text-size checks on the three study pages, Fitting FSRS weights, What comes
next and the lessons page at 1600 and 390 px. The commit hash is assigned
by this entry's landing commit.

## 2026-11-26 Add the "What went wrong" lessons page

At the owner's request, a red page for contributors: what went wrong in
the first three experiments and in the records, why each failure cost
cleanup, and the rule that prevents it. Merged `page/lessons` (`6e588be`):
page and record in `docs/topics/lessons/` (`lessons-record.html`), a new
navigation group "Lessons" after the studies, coloured red through
`[group_colors]`, which also pins the Supporting and Direction tones so
they do not shift. Eight chapters with slide faces: at a glance, the same
code written again, runs on uncommitted code, one number in many places,
records that drifted from the code, bookkeeping missing or wrong, the
proposed refactor scope (marked proposed, awaiting the owner, with the
before and after tree) and a checklist for the next experiment and record
edit. The page author's recount corrected several review figures (record
section 10) and found five stale line citations in
`study-multiplicative-memory.md`, which the proposed refactor removes.

Shared updates in this commit: `AGENTS.md` routes experiment and record
work to the lessons record; the reading index and the project context list
the page; `docs/development/ml.md` records the owner's decision of
2026-11-26 that experiments stay under `ml/experiments/`, and the lessons
record now cites it there.

Coordinator review: `train_pyfsrs.py` copies differ in 72 lines; the
reversed legend is at `ml/experiments/2026-11-14-fsrs-memory/tables.py`
line 27; all eight faces looked at in captures at 1600 and 390 px. Checks
after the merge: build, `--check`, `--check-reader` (15 reader pages),
`lint --strict` (0 warnings), `docsite.py check` (5 steps), backend
(41 OK), `ml` (73 passed), frontend (18 passed), browser face and
text-size checks. The commit hash is assigned by this entry's landing
commit.

## 2026-11-26 Step back across the three experiments

At the owner's request, a fresh agent ran the kit's step-back review
(read only) over the capability map, the three experiment folders under
`ml/experiments/`, `ml/tempo_ml/`, the configs, tests and the worklog. The
review was listed as open in the 2026-11-17 entry. Strictly, the
2026-11-16 experiment is not complete while its dataset question is open,
so the review ran on request rather than on the count.

Findings, now rows of the capability map's "Seen but not built" table with
every decision open:

- Solved more than once: the py-fsrs `Optimizer` fit (two diverging
  copies, a third removed earlier), scoring saved weights against baselines
  (four scorers) and the paired bootstrap (two different estimators under
  one name). Partly solved and rebuilt each time: dataset manifests (three
  formats) and reproduction from a source pin (by hand three times).
- By hand: uncommitted package changes carried as `code.diff` (866 and
  2,160 lines), re-checks after landing, settings spread across a shared
  config, CLI flags and a derived seed, cluster setup and copy-back, and the
  same headline numbers retyped into four to six places. The person's
  minutes were never recorded.
- Totals: compute is small (minutes up to 0.8 A100-hours); every failure was
  environment setup or an optimizer iteration limit; running totals are
  missing for the first two experiments (before kit 5.0) and stop at attempt
  4 of 7 in the third.
- Defects found: `ml/experiments/2026-11-14-fsrs-memory/tables.py` line 27
  prints its sign legend reversed relative to the computed values in
  `results/tables.md`; the 2026-11-13 record's "Reproduce" commands use
  arguments and configs that no longer exist and name no pin.

No file outside the capability map and this worklog changed. The owner
decides the refactor of the experiments from these findings.

## 2026-11-26 Upgrade the kit to 5.6.1 and adopt its optional checks

At the owner's request: moved the `.docs-kit` pin from `e0433b4` (`v5.5.1`)
to `b176311` (`v5.6.1`, on the kit's `origin/main`). The 5.5.2, 5.6.0 and
5.6.1 release notes require no migration step; `requirements.txt` is
unchanged. 5.6.0's new rules (page types, colour and term lists, one
chapter at a time) apply when the project next touches those parts.

- Reference list, decided by the owner: `reference_roots = ["docs",
  "ml/experiments"]`, so the root `README.md`, `AGENTS.md`, `CLAUDE.md` and
  the deploy notes are no longer listed; 19 sources are listed, 8 of them
  experiment records. `record_roots = ["ml/experiments"]` makes lint read
  those records; it found nothing to fix.
- Optional kit choices adopted: `[[checks]]` for the eleven page generators
  and the backend tests (`$TEMPO_APP_PYTHON`, else `.build/app-env`), the
  pre-push gate, the `AGENTS.md` section offering the kit owner's global
  instructions, and the browser check
  `docs/site/checks/browser_checks.cjs` (`assertSlideFaces`,
  `assertTextSize`), run by hand; `tooling_roots` now names
  `docs/site/checks/` and the capability map has its row.
- Conformance finding fixed: `deploy/README.md` moved to
  `docs/development/deploy.md`; the comments in `Dockerfile`,
  `deploy/start.sh` and `deploy/litestream.yml`, the project context and
  the architecture page and record point there. The `OPEN.md` route for the
  5.5.1 choices is removed; the project context keeps the old anchor
  `#kit-551-optional-choices` for the 2026-11-25 entry.

Checks: `docsite.py check` passes all five steps (build, strict lint, trial
publish, page generators, backend tests; about 7 s); `--check`,
`--check-reader` (14 pages); `ml` pytest 73 passed; frontend `npm test`
18 passed; the browser check on the regenerated architecture page passes
at 1600 and 390 px. The commit hash is assigned by this entry's landing
commit.

## 2026-11-26 Rebuild the home page as the site overview

Merged `page/home` (`3013fa1`). The home page now states what TEMPO is and
today's honest state, draws the practice loop as one figure (learn, review,
grade, FSRS update, next due line, with the offline fit on simulated
players feeding the weights), summarises where things stand from the
direction page, and routes readers through the fourteen pages in reading
order with each page's takeaway taken from its own lead or face title. The
study cards give each study's one-line answer with its synthetic scope.
The page owns no facts (`page_only`); every number on it is on a linked
page and in that page's record. The kit's automatic site-map marker is
removed in favour of the page's own cards: its thumbnails rendered text at
3.6 to 5.3 px. The kit's optional `home.css` is replaced by
`docs/topics/home/home-page.css`.

Coordinator review: full-page captures at 1600 and 390 px looked at. Checks
after the merge: build, `--check`, `--check-reader` (14 reader pages),
`lint --strict` (0 errors, 0 warnings), backend (41 OK), `ml` (73 passed),
frontend (18 passed), browser text-size and layout checks at both widths.
The commit hash is assigned by this entry's landing commit.

## 2026-11-26 Update the shared records for the refactored site

After all fourteen pages merged, the shared records that page authors were
not allowed to edit now describe the new site:

- `docs/index.md`: the reading order lists the fourteen pages in their four
  groups with each page's canonical record; the merges-and-splits section
  says where the earlier grade rule, the study results, FSRS memory and the
  open directions now live; the move recall entry no longer says "no page
  yet".
- `docs/PROJECT_CONTEXT.md`: the repository map names the new topic folders,
  the documentation setup lists the eleven page generators and their
  `--check` command, and the hosting section counts the new navigation.
- `docs/topics/direction/direction.md` section 6: rechecked; three of the
  four record conflicts found on 2026-11-25 are fixed in their owning
  records, and the open `recall-target-mismatch` route remains for the
  owner.

Checks: all eleven generator `--check` runs pass; documentation build and
`lint --strict` (0 errors, 0 warnings). The commit hash is assigned by this
entry's landing commit.

## 2026-11-26 Add the "What comes next" direction page

Merged `page/direction` (`1656e94`, `9920c3c`). New page and record
(`docs/topics/direction/`), last in the navigation under "Direction". Six
chapters with slide faces: where Tempo stands, what blocks each direction,
making the app match the decided model, decisions for the owner, evidence
still missing, and proposals. The record owns no status or decision; each
direction links its owning record, and the records give no priorities or
dates. `evidence/pass_chance_at_due.py` computes the pass chance when a
line falls due under today's scheduler: 722 of the 1,889 learnable lines
(38.2%) have a length whose pass chance is below 0.9 at that point (1,010
of 2,719 lines with headings included). The page is generated by
`build_page.py` (`--check`).

Integration fixes at the merge, in `direction.md` and `index.md.tmpl` (page
regenerated): the link to the weight-space note now uses its new path
`../weight-space-programming/weight-space-programming.md`, and the anchor
into the session grading record is now `#41-hints-after-mistakes`, the
section's new name.

Coordinator review: the learnable-line counts were recounted from
`backend/tempo_demo.sqlite` (110, 337, 257 and 18 leaves at 3, 6, 7 and 12
moves); the pass chances (0.729 to 0.966) recompute with
`tempo_ml.pass_chance.p_pass`. The "recommended" option on the `decide`
face is the App & Practice record's recommendation (line 316), shown with
no option chosen. All six faces looked at in captures at 1600 and 390 px.
Checks after the merge: build, `--check`, `--check-reader` (14 reader
pages), `build_page.py --check`, backend (41 OK), `ml` (73 passed),
frontend (18 passed), browser face and text-size checks, and
`lint --strict` with 0 errors and 0 warnings: every page link now
resolves. The commit hash is assigned by this entry's landing commit.

## 2026-11-26 Make "Weight-space programming" an explanation page

Merged `page/weight-space-programming` (`45b0312`). The concept note moved
from `docs/open/weight-space-programming.md` to
`docs/topics/weight-space-programming/weight-space-programming.md` (record,
published as `weight-space-programming-record.html`); `OPEN.md` routes to
the new path. The new page has five chapters with slide faces: the idea,
the one-neuron worked example, the workflow, writing against fitting, and
the evidence so far. Figures come from `figures.py` (`--check`). It stays a
concept proposal with no Tempo implementation or experiment; the source
check of 2026-11-25 quotes the two external reports without their numbers.

`worklog_links_checked_from` moves from 2026-11-16 to 2026-11-17, so the
2026-11-16 worklog entry keeps its original link to the note's old path.
The owner was offered a hidden placeholder page instead; no reply was
given, and this reversible setting was chosen as recommended.

At the merge, `docs/figures/manifest.json` conflicted on the
weight-space figure entry; the branch's generated entry is kept.

Coordinator review: the worked example recomputes (max(0, 1 * x - 2) is 0,
0 and 3 at inputs 1, 2 and 5). All five faces looked at in captures at
1600 and 390 px. Checks after the merge: build, `--check`,
`--check-reader`, `figures.py --check`, backend (41 OK), `ml` (73 passed),
frontend (18 passed), browser face and text-size checks. `lint --strict`
errors left: links to `direction.html`, not merged yet. The commit hash is
assigned by this entry's landing commit.

## 2026-11-26 Add the study page "Line-level or per-move recall"

Merged `page/study-move-recall` (`f924741`). New study page and record
(`docs/topics/study-move-recall/`) for `ml/experiments/2026-11-16-move-recall`,
third in "Studies". Eight chapters with slide faces: the question and
answer, what PLAN.md fixed before the run, the five arms, the verdicts on
Q1 to Q3, pass rate by line length, timing, what shipped (the A1c-pass fit
of seed 20261111 in `backend/fitted_global.csv`, used by a line-level
scheduler) and limits. Charts are HTML and CSS with their values in the
page source.

At the merge, the navigation, `[publication]` list and `[[source_pages]]`
tables conflicted with the earlier studies; all entries are kept in site
order.

Coordinator review: the verdicts (Q1 -0.0121 [-0.0143, -0.0099]
established; Q2 -0.0002 and -0.0000 no difference shown; Q3 -0.0003
inconclusive) and the days errors (8.47, 11.48, 5.53, 5.75) match lines 5
to 54 of `results/tables.md`. All eight faces looked at in captures at
1600 and 390 px. Checks after the merge: build, `--check`,
`--check-reader`, backend (41 OK), `ml` (73 passed), frontend (18 passed),
browser face and text-size checks. `lint --strict` errors left: links to
`direction.html`, not merged yet. The commit hash is assigned by this
entry's landing commit.

## 2026-11-26 Add the study page "Fitting on FSRS memory"

Merged `page/study-fsrs-memory` (`9f09cfa`, `2a38487`). New study page and
record (`docs/topics/study-fsrs-memory/`) for
`ml/experiments/2026-11-14-fsrs-memory`, second in "Studies". Nine chapters
with slide faces: the question and answer, the setup, the overestimate the
fit corrects, the true-chance target, the clock convention, days error by
true interval, what the fits learned, the earlier attempts and the limits.
Generated by `build_page.py` (`--check`) with `figures.py`; the record
ledger cites file and line for every number. The page follows the
computation's sign for paired gains, whose legend in `results/tables.md`
is reversed, and says so.

At the merge, the navigation and `[publication]` list conflicted with the
first study's entries; both are kept in site order.

Coordinator review: test log-loss 0.8307 (defaults), 0.7135 (A1), 0.6084
(A1c), 0.6091 (B1) and the perfect predictor's 0.5735 match the study's
`SUMMARY.md` and `results/tables.md`; the gap closed recomputes to 46% for
A1 and 86% for A1c and B1. All nine faces looked at in captures at 1600
and 390 px. Accepted minor overlaps: the dashed constant line crosses the
bar values on the `question` face at 390 px, the dashed path crosses
"44,484 reviews" on the `setup` face at 1600 px, and two labels touch at
the bottom left of the `weights` face at 1600 px. Checks after the merge:
build, `--check`, `--check-reader`, `build_page.py --check`, backend
(41 OK), `ml` (73 passed), frontend (18 passed), browser face and
text-size checks. `lint --strict` errors left: links to
`study-move-recall.html` and `direction.html`, not merged yet. The commit
hash is assigned by this entry's landing commit.

## 2026-11-26 Add the study page "Fitting on multiplicative memory"

Merged `page/study-multiplicative-memory` (`e5d9945`, `18a92d2`). New study
page and record (`docs/topics/study-multiplicative-memory/`) for
`ml/experiments/2026-11-13-fsrs-synthetic-v2`, first entry of the new
"Studies" group. Eight chapters with slide faces: the question and answer,
the players' hidden memory, the two arms and the split, prediction against
the hidden chance, the remaining gap per player type, days error by true
interval, limits (B2 stopped at the 300-iteration limit) and what came
next. Drawings are hand-written HTML and CSS; the record maps every number
to its file and line.

At the merge, the `[publication]` page list conflicted with the pages
merged before it and now lists both in site order. One layout fix by the
coordinator: on the `memory` face at 1600 px the six recall circles ran
into the right panel's heading; the circles are now 5.6cqi instead of
6.6cqi and the face was checked again.

Coordinator review: the test and hold-out tables on the page match lines
98 to 112 of the study's `SUMMARY.md` (log-loss 0.723 / 0.562 / 0.560,
calibration 19.2 / 2.6 / 2.1 pp, error against truth 27.7 / 14.1 /
13.8 pp). All eight faces looked at in captures at 1600 and 390 px.
Checks after the merge: build, `--check`, `--check-reader`, backend
(41 OK), `ml` (73 passed), frontend (18 passed), browser face and
text-size checks. `lint --strict` errors left: links to
`study-fsrs-memory.html`, `study-move-recall.html` and `direction.html`,
not merged yet. The commit hash is assigned by this entry's landing commit.

## 2026-11-26 Merge the rewritten "Fitting FSRS weights" page

Merged `page/fsrs-training` (`cae7222`, `165aa9a`). The page is now the
method page, with eight chapters and slide faces: offline fitting against
runtime scheduling, the held-out split, state replay, the loss (new), the
probability metrics, the days metric (new), clock conventions (new), and
reproducing a dated study. The study results moved to the three study
pages; the old anchors `multiplicative-results` and `fsrs-memory-results`
now sit on cards linking them. Generated by `build_page.py` (`--check`) from
`index.md.tmpl`. Record corrections: `backend/fitted_global.csv` holds the
per-move A1c-pass fit since `fd3fe89`; only the web app reads it by
default; the 2026-11-13 days are to a clean session, not a 90% pass chance.

Coordinator review: illustration numbers checked against the retained
results: 2026-11-14 test log-loss 0.6661, 0.8307, 0.6084 and A1 0.7135
(exact clock) or 0.6127 (calendar clock) in `results/tables.md`, and the
86% gap from (0.8307 - 0.6084) / (0.8307 - 0.5735); 2026-11-13 A2 days
error -0.14 d over 26,763 sessions and -47.0 d on 2,603 long intervals in
its `SUMMARY.md`. All eight faces looked at in captures at 1600 and 390 px.
Checks after the merge: build, `--check`, `--check-reader`,
`build_page.py --check`, backend (41 OK), `ml` (73 passed), frontend
(18 passed), browser face and text-size checks. `lint --strict` errors
left: links to the three study pages, not merged yet. The commit hash is
assigned by this entry's landing commit.

## 2026-11-26 Merge the rewritten "Synthetic players" page

Merged `page/synthetic-clients` (`84f8ac6`, `b7e41c4`). Eight chapters with
slide faces: what a simulated player is, one forgetting curve for every
move, move time, one review drawn move by move (new), FSRS hidden memory,
the historical multiplicative memory (new, split from hidden memory), the
benchmark profiles and the collection policy. `figures.py` (`--check`)
imports the simulator, asserts every stated value and writes 48 SVGs
(chapter, face and narrow layouts, each in the dark and light themes of kit
5.2.0) with their manifest entries. Record corrections: section 9 named
configurations that `54446db` removed; it now lists the two FSRS-memory
configurations.

Merge resolution: `docs/figures/manifest.json` conflicted with the chess
piece entries from the Learning and Repeating merge; both sets of entries
are kept (62 entries), and the board and architecture generators' checks
still pass.

Coordinator review: recall at 8S for decay C 0.65, 0.50 and 0.35 (0.565,
0.590, 0.626) and the FSRS-memory update from S = 4 days for each grade
(1.0, 10.17, 14.26, 23.22 days; difficulty 8.34, 6.67, 4.99, 3.31)
recomputed with the simulator's functions. All eight faces looked at in
captures at 1600 and 390 px; two minor label crowdings were accepted (the
x3.13 label on the multiplicative face and the arrow label on the move-time
face). Checks after the merge: build, `--check`, `--check-reader`,
`figures.py --check`, backend (41 OK), `ml` (73 passed), frontend
(18 passed), browser face and text-size checks. `lint --strict` errors
left: links to the three study pages, not merged yet. The commit hash is
assigned by this entry's landing commit.

## 2026-11-26 Add the "How FSRS models memory" page

Merged `page/fsrs-memory` (`0fc8a61`). New explanation page and record
(`docs/topics/fsrs-memory/`, published record `fsrs-memory-record.html`),
placed after "The opening catalog". Eight chapters with slide faces: the
forgetting curve, the first graded review, stability growth, difficulty,
the review date with rounding and fuzz, one line over six reviews,
fractional versus whole elapsed days, and the 21 weights between their
bounds. Every curve is computed by `fsrs_memory_figures.py` (`--check`)
from `ml/tempo_ml/fsrs/model.py` with `backend/fitted_global.csv`; the
six-review sequence agrees with the py-fsrs 6.3.2 scheduler within 1e-9.
The weights are labelled as fitted on synthetic players only.

Coordinator review: recall at S, 2S, 5S and 10S recomputed from the FSRS-6
formula with the shipped decay w20 = 0.119761 (90.0, 85.2, 77.9, 72.2%);
starting stabilities equal w0 to w3 of the weights file (0.21, 1.29, 2.01,
9.68 d). All eight faces looked at in captures at 1600 and 390 px. Checks
after the merge: build, `--check`, `--check-reader` (9 reader pages),
`fsrs_memory_figures.py --check`, backend (41 OK), `ml` (73 passed),
frontend (18 passed), browser face and text-size checks. `lint --strict`
error left: the move-recall page's link to `study-move-recall.html`, not
merged yet. The commit hash is assigned by this entry's landing commit.

## 2026-11-26 Merge the rewritten "How the app is built" page

Merged `page/system-architecture` (`0e17d17`, `73ddbd3`). Six chapters with
slide faces: where state lives, one review as four kinds of request, the
transaction boundary, the FSRS runtime and its weights, accounts (new) and
hosting (new). The page, the standalone component-map HTML and the figure
file are generated by `docs/topics/system-architecture/build_page.py`
(`--check`, which also checks the manifest sha256). Record corrections:
the app passes empty learning and relearning steps
(`backend/ml_engine.py:89,98`) and leaves py-fsrs's default fuzzing on;
`grade_details` implements the decided grading rule; hosting uses
Litestream since `b76e12d`. The project context's hosting sentence is
updated in this commit to match: there is no persistent volume.

Coordinator review: `backend/fitted_global.csv` equals the A1c-pass
parameters of seed 20261111 value for value; scrypt `n` 16,384, `r` 8,
`p` 1, 16-byte salt, 30-day sessions, 8 to 200 character passwords and
Gunicorn with one worker and four threads checked against `backend/auth.py`
and `deploy/start.sh`. All six faces looked at in captures at 1600 and
390 px. Checks after the merge: build, `--check`, `--check-reader`,
`build_page.py --check`, backend (41 OK), `ml` (73 passed), frontend
(18 passed), browser face and text-size checks. `lint --strict` errors
left: links to `fsrs-memory.html` and `study-move-recall.html`, not merged
yet. No deployment was checked. The commit hash is assigned by this entry's
landing commit.

## 2026-11-26 Merge the rewritten "Learning and Repeating" page

Merged `page/learning-and-repeating` (`0ac006f`, `f61aaab`). Five chapters
with slide faces: the two modes on one board, how a move is checked, the
open difference between the settled Repeating rule and the current app, one
session from start to saved schedule, and resuming a lesson. Boards are
drawn by `docs/topics/app-practice/board_figures.py` (`--check`) with the
app's CC0 "Chunky" pieces as `docs/figures/chess-piece-*.svg`. Record
corrections against the code at `54c6d0c`: four review hints and an end at
the fifth mistake (`LessonPage.tsx`, `REVIEW_HINT_LIMIT = 4`), illegal moves
ignored in the browser, the 450 ms Learning reply delay removed, and a new
section on what one session saves. The open difference is shown with no
option chosen.

Coordinator review: hint limit and catalog line 2446
(`e2e4 e7e5 g1f3 b8c6 f1c4 g8f6 d2d3 f8c5`) checked against the source and
seed; boards checked against those moves; all five faces looked at in
captures at 1600 and 390 px. Checks after the merge: build, `--check`,
`--check-reader`, `board_figures.py --check`, backend (41 OK), `ml`
(73 passed), frontend (18 passed), browser face and text-size checks.
`lint --strict` errors left: links to `fsrs-memory.html` and
`study-move-recall.html`, not merged yet. The commit hash is assigned by
this entry's landing commit.

## 2026-11-26 Merge the rewritten "The opening catalog" page

Merged `page/opening-catalog` (`b898b46`, `ce6d23e`). Six chapters with
slide faces: provenance, the line tree (Alekhine Defense), the catalog's
shape (new), family and session sides (new), the four tables with the seed's
rows for line 982, and line identity through an update. Figures come from
`docs/topics/catalog-data/catalog_figures.py` (`--check`), which reads the
seed read-only and asserts every stated count. The record gains a dated
section "Catalog shape and figures (2026-11-25)" and records the account
tables (`users`, `auth_sessions`, `password_resets`) in the same database.

Coordinator review: recounted from `backend/tempo_demo.sqlite`: 82
families; top five 293, 234, 216, 179 and 160 lines (1,082); median 10;
17 one-line families; 43 White families with 1,279 lines and 39 Black with
1,440; 1,889 leaves and 945 roots; 21 practice events for line 982. All
six faces looked at in captures at 1600 and 390 px. Checks after the merge:
build, `--check`, `--check-reader`, `catalog_figures.py --check`, backend
(41 OK), `ml` (73 passed), frontend (18 passed), browser face and
text-size checks. `lint --strict` errors left: the move-recall page's links
to pages not merged yet. The commit hash is assigned by this entry's
landing commit.

## 2026-11-26 Merge the rewritten "Grading a review" page

Merged `page/session-grading` (`a0dc611`, `f64e563`). Eight chapters with
slide faces, including the new `earlier-rule` chapter moved from the review
data page. The page is generated from `page.tmpl` by `page_figures.py`
(`--check`). Record synced: since `42a6810` the screen shows the move after
each of the first four mistakes and ends the review at the fifth; the
statement that four mistakes are Again on every line is labelled as
inferred from the browser code (record 4.1), not observed in a session.

Integration fix at the merge: the record linked the review dataset record's
section 3.2 by its old anchor; that section was renamed by the review data
merge (`5d47b12`), so the link now uses
`#32-the-earlier-rule-grades-of-datasets-generated-before-2026-11-16`.

Coordinator review: Again chances at per-move recall 0.9 for every line
length were recomputed with the binomial formula and match record 8.2
(27% for 3-move lines; 3% to 15% for the others under the decided limits;
27% to 77% if any mistake gave Again). All eight faces looked at in captures
at 1600 and 390 px. Checks after the merge: build, `--check`,
`--check-reader`, `page_figures.py --check`, backend (41 OK), `ml`
(73 passed), frontend (18 passed), browser face and text-size checks. The
review data page's `#earlier-rule` link now resolves. `lint --strict`
errors left: the move-recall page's links to `fsrs-memory.html` and
`study-move-recall.html`, not merged yet. The commit hash is assigned by
this entry's landing commit.

## 2026-11-26 Merge the rewritten "From one move to a line" page

Merged `page/move-recall` (`27cb846`, `165e544`). Four chapters with slide
faces: pass chance from per-move recall and line length, the per-move
target R*(M) for every catalog length (new chapter `target`), why the
earlier line-level arms had to absorb length, and the training targets of
one review. Figures come from `docs/topics/move-recall/draw_figures.py`
(`--check`), which writes fragments under `docs/site/fragments/move-recall/`.
The record now states the current pairing (section 6.1): since `fd3fe89`
the app loads the per-move A1c-pass fit of seed 20261111 into a py-fsrs
scheduler that makes every line due at per-move recall 0.9, an unresolved
difference from the decided R*(M).

Coordinator review: pass chances at R = 0.9 and R*(M) for all 13 lengths
were recomputed with `tempo_ml.pass_chance.p_pass` and match; catalog
counts by player moves (164 three-move lines, 2,719 in all) were recounted
from `backend/tempo_demo.sqlite`. These counts include the 830 heading
lines that cannot be learned; the page labels them as catalog lines.
Faces looked at in captures at 1600 and 390 px. Checks after the merge:
build, `--check`, `--check-reader`, `draw_figures.py --check`, backend
(41 OK), `ml` (73 passed), frontend (18 passed) and the browser face and
text-size checks. `lint --strict` errors until siblings merge: links to
`fsrs-memory.html`, `study-move-recall.html` and the anchor
`session-grading.html#earlier-rule`. The commit hash is assigned by this
entry's landing commit.

## 2026-11-26 Merge the rewritten "What the simulator records" page

Merged `page/review-dataset` (`27a0013`, `68b668d`). The page now has four
chapters, each opening with a slide face: one review split into its
observable `sessions.csv` row and its hidden `ground_truth.csv` row, the
generator's observable and hidden lanes, the grading inputs no generated
file keeps, and the human calibration plan. The earlier grade rule's
explanation moves to the Session grading page (`#earlier-rule`); the record
keeps its evidence. Record corrections: the decided rule is implemented
since `52e9535`; datasets of 2026-11-13 and 2026-11-14 used the earlier
rule, the nine of 2026-11-16 the decided one; `reps` replaced the
familiarity columns in `54446db`.

Coordinator review: the worked example was recomputed with the package's
functions and the seed database (R 0.956149, pass chance 0.982403,
stability 8.0 to 12.715509, grade 2, line 2565 with five player moves);
all faces were looked at in captures at 1600 and 390 px. Checks after the
merge: build, `--check`, `--check-reader`, backend unittest (41 OK), `ml`
pytest (73 passed), frontend `npm test` (18 passed), and the kit's
slide-face and text-size browser checks at both widths. `lint --strict`
reports one error until Session grading merges: the anchor
`session-grading.html#earlier-rule`. The commit hash is assigned by this
entry's landing commit.

## 2026-11-25 Restructure the site navigation for the page refactor

The owner agreed on 2026-11-25 to a 15-page structure: a home overview,
nine explanation and setup pages, three study pages, a supporting page
and a direction page, with slide faces on every chapter. This commit
prepares the existing pages for it; page content is unchanged.

- `docs/site/site.toml` groups the existing pages under "Explanation and
  setup" in prerequisite order with new labels, adds Weight-space
  programming to the navigation under "Supporting", and adds a
  `[publication]` page list.
- Each of the ten topic records is registered as a `[[source_pages]]`
  page (for example `session-grading-record.html`), and every page link
  to its former automatic name (`docs.topics.….md.html`) now uses the
  registered name. Worklog entries keep their original links.
- The App & Practice page moves from `whole-flow.html` to
  `learning-and-repeating.html`, with no redirect; links in pages, the
  home page and the reading index follow.

Checks: documentation build and `lint --strict` (0 warnings; 192 formulas
on 7 pages, as the two registered records with formulas now render them).
The commit hash is assigned by this entry's landing commit.

## 2026-11-25 Upgrade the documentation kit from 5.0.0 to 5.5.1

Moved the `.docs-kit` pin from `25c058d` (`v5.0.0`) to `e0433b4`
(`v5.5.1`, on the kit's `origin/main`), following the 5.1.0, 5.2.0 and
5.5.0 migration guides in that order. `requirements.txt` is unchanged.

- 5.1.0: `reference_exclude` was not set. `reference_roots` now names
  `docs`, `ml`, `deploy`, `README.md`, `AGENTS.md` and `CLAUDE.md`, so the
  Reference section lists the same 12 sources outside `docs/` as before;
  the listed set was compared against the 5.0.0 build manifest and is
  identical. The owner has not yet approved this list.
- 5.2.0: lint reports no untracked tooling. No project script generates
  figure files: `tempo-system-architecture.svg` is extracted from inline
  SVG and `weight-space-programming.svg` is hand-drawn, so neither gets a
  light file.
- 5.5.0: strict lint reports no repeated id. The small-label review by eye
  is part of the site review that follows this upgrade.
- Optional steps (pre-push gate, global-instructions router section,
  `record_roots`, `assertTextSize`) are not adopted; the
  [project context](PROJECT_CONTEXT.md#kit-551-optional-choices) lists them
  for the owner.

Conformance check against 5.5.1: pin on a remote branch and strict lint
pass; the router rows match the starter's; canonical homes exist;
`tooling_roots = []` and no missed tooling was found; `OPEN.md` holds
routes only; `lint --since d728b37` flags no page. Finding, older than the
upgrade: `deploy/README.md` is a `README.md` below the root. The rendered
site review is not part of this entry.

Checks, identical before and after the move (Python 3.12.3, Node 22.23.3
for the frontend): documentation build, `--check`, `--check-reader`
(8 reader pages) and `lint --strict` (0 warnings, 125 formulas);
`docsite.py check` passed after the move; backend unittest 41 OK; `ml`
pytest 73 passed; frontend `npm test` 18 passed and `npm run build`
passed. No check failed before the upgrade. The commit hash is assigned by
this entry's landing commit.

## 2026-11-17 Sync the project context with the commits through db7c4ea

The project context's implementation snapshot now records the four app
changes since `346b642`: lengths and progress counted in the player's own
moves (`6e7ecc1`), current recall from fractional elapsed days, recomputed
each minute (`8a218b7`), the Repeating page describing the four hints
(`7b4643f`), and the Repertoire tab grouped by opening family (`db7c4ea`).
Each of those commits already updated its owning records and has its own
worklog entry; no other commits landed. No code changed. Checks:
documentation build, freshness check and strict lint. The commit hash is
assigned by this entry's landing commit.

## 2026-11-17 Show opening families in the Repertoire tab

At the user's request the Repertoire tab lists opening families instead of
individual lines. `RepertoirePage` now shows a grid of the families the
player has started, in the Learning page's card style (`OpeningPreview` is
exported from `LearnPage` for it), with lines learned out of the family's
learnable lines, the weakest current recall, and due, in-progress or
next-test chips; tabs, search and side chips filter families, and families
with due lines come first. A new route `#/repertoire/<family>` opens a family
page laid out like the Learning family page: learned lines first with recall
and due status, then lessons in progress, then the family's other lines; the
selected item's panel keeps the earlier repertoire detail (status, actions,
board, moves, dates, memory strength, review history), or offers Continue or
Start learning. The App & Practice record and page follow; the page also
loses two sentences made stale by the first review timing and live recall
changes. Checks: type check, `npm test` 18 of 18 and build. In the browser, on
a copy of the demo database with a test player (two reviewed Alekhine Defense
lines, one of them due, a Barnes Opening line before its first test and an
Alekhine lesson in progress): the grid showed both families with the
expected counts, recall and chips; the family page showed the three groups in
order and the most urgent line's detail; at 1440 by 900 the two-column layout
held, and at 375 by 812 the page stacked with no sideways scroll; no console
errors. The user then tested the app by hand and confirmed it works. The
commit hash is assigned by this entry's landing commit.

## 2026-11-17 Describe the four review hints on the Repeating page

The Repeating page's introduction still described the hint behavior from
before `42a6810` ("The first mistake shows the move once; a second one lets
you re-learn the line or carry on"). It now says the right move is shown
after a mistake, up to four times, and that a fifth mistake ends the review
and leads back to Learning. The App & Practice record's Repeating bullet had
the same outdated description and now matches `LessonPage`
(`REVIEW_HINT_LIMIT = 4`). Checks: type check and build; the page text was
read in the browser. The commit hash is assigned by this entry's landing
commit.

## 2026-11-17 Show current recall instead of a whole-day value

The user saw 100% recall on every line in Repeating. Py-FSRS 6.3.3's
`get_card_retrievability` counts elapsed whole days (`timedelta.days`), so
recall stayed exactly 100% for the first 24 hours after each review, and the
browser kept the value from its last request. `MLEngine.memory` now uses the
FSRS-6 forgetting curve with fractional elapsed days (`recall_after`; equal to
Py-FSRS at whole days); `/api/repertoire` also returns the curve's `decay`;
and the browser recomputes each line's recall from its stability and
`last_reviewed_at` (`recallNow`) on its one-minute clock. Scheduling is
unchanged. The App & Practice record and page and the System Architecture
record follow. Checks: backend 41 of 41 (5 new in
`backend/tests/test_recall.py`: below 100% within the first day, 90% after
stability days, equal to Py-FSRS at whole days), frontend 18 of 18 (one new),
type check and build. In the browser, on a copy of the demo database, a test
player's line reviewed 2 days earlier showed "90% recall now" and one
reviewed 6 hours earlier "98% recall now" (whole days would show 100%), with
no console errors; the browser's own player ID was restored afterwards. The
commit hash is assigned by this entry's landing commit.

## 2026-11-17 Count moves instead of half-moves in the app

At the user's request, every screen that showed half-moves now shows the
player's own moves from the side they play: a 7-half-move line is 4 moves as
White and 3 as Black. New `playerMovesIn` and `progressMoves` in
`frontend/src/lib/catalog.ts` (with `playerMoveCount` built on them) count
them; the lesson badge and progress bar, the opening page's line list,
selected line and Continue button, the dashboard's unfinished lessons and the
repertoire's lesson card, lesson detail and line footer use them. The API and
saved progress keep half-move indices. The App & Practice record states the
rule. Checks: `npm test` 17 of 17 (one new test), type check and build. In the
browser, on a copy of the demo database, the opening pages showed "4 moves"
for the 7-half-move Barnes Opening line (White) and "3 moves" for the
7-half-move Alekhine Myers Gambit line (Black); with a saved lesson at
half-move 4 the dashboard showed "2 of 4 moves" and the opening page
"Continue (2/4)"; no console errors. The Browser pane was hidden, so the
lesson badge and the repertoire's lesson card were not seen on screen in that
run; the user then tested the app by hand on another copy and confirmed it
works. The
backend requirements were installed into the local Python to start the Flask
server. The commit hash is assigned by this entry's landing commit.

## 2026-11-17 Sync the project context with the commits through 8161d57

`5be8698` (Render hosting), `9e01e62` (password reset by email) and their
merge `484e97d` landed without worklog entries, and the project context did
not mention them. The implementation snapshot now records the password reset
(single-use links, 30 minutes, sessions revoked, Gmail HTTPS API only when
configured) and the hosting setup (Flask app, `Dockerfile` with Gunicorn,
`backend/hosting.py` seeding a catalog-only database on the persistent volume,
Secure cookies). The repository map gains `Dockerfile`, `hosting.py` and
`reset_email.py`; the backend build section gains the Flask note, serving the
built frontend from port 8000, the reset email settings and the advice to
pass a database copy. Facts come from the commit messages and the changed
source; no deployment was checked, and the commit itself says the image has
not yet been built on Render. Checks: backend suite 36 of 36 (none starts the
Flask server); Flask is not installed in this machine's Python, so the local
server was not started after the rebase; documentation build, freshness check
and strict lint. No code changed. The commit hash is assigned by this entry's
landing commit.

## 2026-11-17 Fix the terminal demo's grade timings for the session grading rule

The terminal demo failed with its default settings ("Expected grade Good,
got Easy"), as it had since the session grading rule landed (`52e9535`): its
fixed review times (0.7/2.0/0.7/0.3 s for Again/Hard/Good/Easy) and single
wrong move matched the earlier rule. `backend/demo.py` now derives the times
from the grading constants in `ml_engine.py` (Easy 0.75 s, Good 2.5 s, Hard
9 s, Again 2.5 s) and, for Again, makes `mistake_limit(player moves) + 1`
first-attempt mistakes on different moves, so the result holds for every
side. It also prints the grading breakdown. The web app's grading is
unchanged; it never used these times. The System Architecture record's
presentation demo section follows, including the move to the next day added
by `5264e64`. Checks: the demo, run against a copy of the demo database,
gives the requested grade for all four grades on all three sides (12 runs);
the default run gives Good (0 mistakes, limit 2, 11 moves, mean 2500 ms,
normal); the backend suite passes 36 of 36; documentation build, freshness
check and strict lint. `backend\run-demo.cmd` itself was not run because it
writes to the tracked `backend/tempo_demo.sqlite`. The commit hash is
assigned by this entry's landing commit.

## 2026-11-17 Schedule a learned line's first review on the player's next day

At the user's request, the app part of the
[first review timing record](open/first-review-timing.md#implemented-in-the-app)
is implemented; the user chose the next local day starting at 04:00 and
deferred the simulator and training changes. Reason: a review straight after
a guided lesson tests short-term memory, and its grade set the line's
starting FSRS memory (an Easy gave a 10-day first interval with the current
weights). Backend: `first_review_due` and `player_zone` in `ml_engine.py`,
the time zone carried from `/api/learning` through the Learning session to
`initialize_progress`, a refused chosen-line review before an untested
line's first due time, `tzdata` declared, and the terminal demo moving its
clock to the first due time. Frontend: the browser sends its time zone, the
lesson-complete screen names the first review time and offers "Practise
without hints", per-line review of an untested line opens that practice, and
the repertoire chip says "First test tomorrow". The App & Practice, System
Architecture and session grading records, the App & Practice and System
Architecture pages (one sentence each), the project context and `OPEN.md`
follow; the reader check also passes. Checks: backend 36 of 36 (14 new), frontend 16 of 16 and the build
on Node.js 26.13.1, and a browser run on a copy of the demo database (details
in the record); the user then tested the app by hand on another copy and
confirmed it works. The terminal demo passes with `--grade Easy` but still fails
its grade check with its default `Good`, as it already did at `66176b0`,
because its response times predate the grading rule. The simulator, training
data and weights are unchanged, so they still assume a graded Learning
session followed by a same-day test. The System Architecture record's
grading paragraph still describes the earlier grading rule and was not
corrected here. The commit hash is assigned by this entry's landing commit.

## 2026-11-17 Record the per-move runtime weights in the project context

`fd3fe89` made `backend/fitted_global.csv` the per-move A1c-pass fit of seed
20261111 from the move-recall experiment (verified identical to its
`fsrs6_general_parameters.json`) and landed without a worklog entry. The
project context still said the experiment's weights were not the runtime
weights. It now says the demos load them while the scheduler stays
line-level, which the move recall record's invariant says should not be
combined, and that which weights ship is still a team decision. No code
changed. Checks: documentation build, freshness check and strict lint. The
commit hash is assigned by this entry's landing commit.

## 2026-11-17 Propose a next-day first review with same-day practice off the schedule

At the user's request, after a discussion of FSRS learning steps, the
[first review timing proposal](open/first-review-timing.md) records an
unaccepted design: a learned line's first Repeating review is due the next
day and sets its starting memory, while same-day unguided practice stays off
the schedule. It records the verified current behavior at `cf7b7be` (no
learning steps, Learning sends nothing to FSRS, the line is due at once and
its first review initializes stability), the first-interval arithmetic from
the per-move runtime weights shipped in `fd3fe89` (1, 1, 2 and 10 days for
Again to Easy; 8 days for Easy under the earlier line-level weights), the rejected
alternatives and the open questions. The user ruled out letting Learning set
the starting memory and asked for the simulator and training changes to be
deferred. `OPEN.md` routes to the proposal; the App & Practice flow and
session grading section 6.2 point to it. No code changed. Checks:
documentation build, freshness check and strict lint. The commit hash is
assigned by this entry's landing commit.

## 2026-11-17 Sync the project context with the commits through 42a6810

The project context's implementation snapshot still said the app had no
accounts, described the one-time review hint from before `42a6810`, and
routed to the move recall record as "not implemented yet". The snapshot now
records the optional accounts and Google sign-in (`4754804`, `7ef4fe7`),
grading by the session grading rule (`52e9535`), per-move recall training
(`54446db`) with the app's per-length scheduling still open, and the
Repeating behavior since `42a6810`: an arrow hint after each mistake, up to
four, then the review ends as Again; illegal moves are ignored; selected-line
review remains. Both conflicts with the settled Repeating behavior stay
unapproved. The repository map and build section gain `backend/auth.py`, the
backend test command and the Google client ID option. `42a6810` landed
without a worklog entry; this entry records its behavior from the commit and
its `LessonPage` diff only. The App & Practice record still describes the
demo identity only and was not changed. Checks: the backend suite
(`python -m unittest discover -s backend/tests -t .`) passes 22 of 22; the
documentation build, freshness check and strict lint (with `PYTHONUTF8=1`)
pass, the lint reporting only older worklog link notes; the frontend was not
run and no browser check was made. The commit hash is
assigned by this entry's landing commit.

## 2026-11-17 Record the move-recall retraining: per-move recall beats line-level recall

Experiment [`ml/experiments/2026-11-16-move-recall`](../ml/experiments/2026-11-16-move-recall/SUMMARY.md),
run on 2026-11-16 on one A100 of the TU Clausthal cluster (Slurm job 39789,
47 min of the agreed 3 A100-hours) with CPU jobs 39793, 39797 and 39800.
Five arms on three simulated populations under the decided grading rule
and FSRS hidden memory, plus three arms on the first 60 days. Test
log-loss: defaults 0.2123, A1 0.2033, A1c 0.2029, A1c-pass 0.1902, A1c-acc
0.1900, A1c-R 0.1898, perfect predictor 0.1848; per-move arms close 80–81%
of the gap to the perfect predictor, line-level arms 33–34%. By the plan's
bar per-move beats line-level (−0.0121, 95% [−0.0143, −0.0099]); the two
per-move targets do not differ; A1 against A1c is inconclusive. Attempts:
A1 failed twice on cluster setup (package path, missing `tqdm`) and
succeeded on the third; all 21 shared-trainer fits converged. Scores were
recomputed locally (largest difference 6e-17) and all nine datasets
regenerate byte for byte, also after merging `7ef4fe7`. `compare.py`
version 2 adds the perfect predictor and pass rate by line length; the
cluster's version-1 output is kept. `fsrs[optimizer]` is declared in the
`test` extra. The move recall, approaches and FSRS training records and
`OPEN.md` follow (grading line narrowed to its open items; a route for the
app's per-length scheduling added). Open: whether the 17 MB of datasets
stay outside Git, cleanup of the cluster copy, and the kit's step-back
review after this third finished experiment. Documentation build,
freshness, reader check and strict lint pass. Commit hash assigned by its
landing commit.

## 2026-11-17 Implement the decided grading rule and per-move training in the ML package

Implements section 5.2 of the [session grading record](topics/session-grading/session-grading.md)
and the ML rows of the [move recall record](topics/move-recall/move-recall.md#6-implementation-targets),
on top of the simulator grading of `52e9535` (`calculate_session_grade`,
`mistake_limit`, lapse only on Again), which it keeps unchanged;
`pass_chance.mistake_limit` wraps that rule for arrays. Only Again also
drives relearning status and the `reps` penalty. FSRS memory is the only hidden memory: `memory/multiplicative.py`, its two
configs and the `memory` config key are removed (retrievable at `b854419`);
per-line state moves to `memory/state.py`. `ground_truth.csv` writes
`p_pass` instead of `p_clean`. New `tempo_ml/pass_chance.py` holds
`mistake_limit`, `p_pass` and `per_move_target`. Training: `--arm line |
pass | accuracy | true-recall` replaces `--target`; the loss and its exact
gradient come from a torch replay (`fsrs/torch_model.py`) on the GPU when
available, with L-BFGS-B to `maxiter=2000`, `ftol=1e-12`, `gtol=1e-7`;
`load_cards` uses the app clock (whole elapsed days) by default and reads
line lengths and accuracy. Evaluation: link-aware scoring and true days to
a 0.9 pass chance. Torch is declared in the `train` and `test` extras.
The synthetic-player, review-dataset, session-grading, training and ML
development records, the capability map and three topic pages follow.

Checks: 73 ML tests pass (Python 3.13.3, numpy 2.5.4, pandas 3.1.1,
scipy 1.18.1, torch 2.15.0), including the 14 grading vectors of session
grading section 3.7, the pass chance against enumeration of all outcomes,
the torch loss against an independent numpy loss (relative 1e-10) with
gradients against finite differences for all four arms, and recovery of the
true decay by both per-move arms on FSRS-drawn data. Documentation build,
freshness check and strict lint pass. Commit hash assigned by its landing

## 2026-11-17 Mark the session grading rule as implemented in its record and page

The [session grading record](topics/session-grading/session-grading.md) and its page still said the rule was not implemented, although `52e9535` had implemented it in the app and the simulator. Commit `d99bb49` updated both: the status now says the rule runs in the app and the simulator while every recorded dataset and trained weight, including `backend/fitted_global.csv`, was graded with the earlier rule; sections 5.1 and 5.3 are marked done, 5.2 partly done (the docstring, not the `p_pass` truth column) and 5.4 not started; the earlier rule (section 7.1) is labelled historical; open items 6.1 and 6.2 note the code's interim behaviour without treating it as a decision. The project context's route to the record no longer says "not implemented yet".

Checks on `7ef4fe7` (`main`): `backend/tests/test_session_grading.py` passes 8 of 8 and `frontend/tests/grading.test.mjs` 3 of 3; the 14 test vectors of record section 3.7 give the listed grades against the simulator's `calculate_session_grade`. The full ML suite was not run because pytest was not installed. `docsite.py lint --strict`, run with `PYTHONUTF8=1` because it otherwise fails to decode a file on Windows, reports only that `.build/docs/html` is stale and older link notes in this worklog. The site was not rebuilt. This entry's commit hash is assigned by its landing commit.

## 2026-11-16 Profile settings, Back after sign-in, and full-width pages

Settings now opens with a Profile section: a guest sees Sign in and Create account; a signed-in player can edit their name and email, change their password (an account made with Google sets its first one), sign out, and delete the account after confirming with the password (or by typing DELETE when there is none). Deleting removes the account, its repertoire, its practice history and its sessions. The backend adds `POST /api/auth/profile`, `/api/auth/password` and `/api/auth/delete`, each refused without a session. Settings moved into the main menu with a gear icon; the foot of the sidebar shows only a profile icon that opens Settings at Profile in edit mode. Signing in, signing out and deleting replace the current history entry, and a signed-in player sent to Sign in or Create account goes to the dashboard, so Back no longer returns to those pages. Pages use the full width up to 1,680 px and centre beyond it, and the variation list no longer reserves 280 px of height, so a single variation is followed directly by its note.

Checks: 14 account tests in `backend/tests/test_accounts.py` pass, with the frontend tests, type check and build. In the browser at 1,650 by 950 and at phone width: Back after sign-up returned to the previous page, the profile icon opened Profile in edit mode, a name edit saved, mismatched new passwords were refused and a password change worked, delete refused a wrong password and then removed the account, and no page scrolled sideways.

## 2026-11-16 Add accounts: create account, sign in and Google sign-in

Added player accounts. `backend/auth.py` stores users (`users`) and sign-in sessions (`auth_sessions`, created at start-up next to the practice tables). Passwords are stored only as salted scrypt hashes and session tokens only as SHA-256 hashes; the browser holds the token in an HttpOnly, SameSite=Lax cookie for 30 days. `web.py` adds `GET /api/auth/me` and `POST /api/auth/register`, `/login`, `/google` and `/logout`. A signed-in player always practises as their account, whatever `player_id` the page sends; a signed-out request that uses a registered account's ID is refused with 401. A new account always starts empty: progress made as a guest stays with the guest, whose ID the browser keeps aside while signed in and restores on sign-out. Guests can still use the app without an account.

Google sign-in uses Google's own button and checks the returned ID token with Google's tokeninfo endpoint (audience, issuer, verified email, expiry). It is off until the backend gets an OAuth client ID through `--google-client-id` or `TEMPO_GOOGLE_CLIENT_ID`; until then the button explains that it is not set up. A Google sign-in links to an existing account with the same verified email. Password reset by email is not built.

The frontend adds `#/login` and `#/signup` (`AuthPage.tsx`): one centred card in the current theme's colours, with no background image. Create account asks for the password twice. The sidebar shows the account or a Sign in button, and Settings shows the same box on phones.

Checks: 11 new backend tests in `backend/tests/test_accounts.py` (19 backend tests pass with the grading tests); frontend tests, type check and build pass. In the browser on a clean database: a guest created an account (mismatched passwords were refused); signing out returned to Sign in, a wrong password was refused, signing in again worked, the account's data was refused to a signed-out request, the Google button explained it is not set up, and the phone layout had no horizontal overflow. The commit hash is assigned by this entry's landing commit.

## 2026-11-16 Implement the session grading rule in the app

Implemented section 5.3 of the [session grading record](topics/session-grading/session-grading.md) on `feature/frontend-learning`: a Repeating review is graded from its mistakes and the browser-measured time of its timed moves, with no baseline. `LessonPage.tsx` starts a clock when the player's position is ready and sends each attempt's time with the move (`response_time_ms`). `practice_controller.py` stores that time, or the server's own interval for older clients, and rejects values outside 0 to 3,600,000 ms. `ml_engine.py` grades the first attempt of each move with the record's mistake limits, time bands and 20 s cap, and returns the breakdown with the completed review. Abandoning a review to relearn it is still graded Again, now forced rather than derived. The relearn prompts are unchanged: a choice after 2 wrong attempts, relearning only after 4.

Checks: the record's 14 test vectors and the timing edge cases pass in `backend/tests/test_session_grading.py` (8 tests); the frontend passes 15 tests, the type check and the build; scripted checks cover the abandon path and client times on a copy of the demo database. In the browser, on a copy of the presentation database, a review played at human pace was graded Good with its explanation shown, and two and four wrong attempts gave the choice and relearn-only prompts. Open question: relearning a line that another line extends fails, because the catalog only lets longer lines be learned; the review itself is saved as Again. The simulator follows the same rule (section 5.1): `ml/tempo_ml/simulator/grading.py` grades from each move's first attempt with the same limits, bands and cap, a review is a lapse only when it is graded Again, and `ml/tests/test_simulator.py` checks the 14 vectors (46 ML tests pass). The FSRS label docstring now says a pass means "not Again". Not done: the truth columns, regenerated datasets and retrained weights (sections 5.2 and 5.4), and the memory update for passed reviews with mistakes (section 6.1). If a completed review arrives without a grading breakdown, the result screen now states the grade instead of the relearn sentence. The commit hash is assigned by this entry's landing commit.

## 2026-11-16 Explain the per-move training targets on a Move recall page

At the ML owner's request, [training approaches](topics/move-recall/approaches.md)
gains section 7, where the pass chance enters each per-move arm (training,
scheduling, evaluation) with one worked pass chance (`p_pass(0.9, 6) =
0.886`), and section 8, the comparison with the 2026-11-13 arms A2 and B2
and the target one 6-move review with one mistake gives each arm. A new
Move recall page explains the move recall record and these sections; the
reading index, navigation and project context list it. No code, data,
weights or app behavior changed. Commit hash assigned by its landing
commit.

## 2026-11-16 Record the move recall decisions in their own topic

Decided on 2026-11-16 by the ML owner and recorded as a new topic at their
request: the [move recall record](topics/move-recall/move-recall.md) and
[training approaches](topics/move-recall/approaches.md). FSRS memory is the
only hidden memory model (multiplicative memory to be removed); FSRS recall
means one player move; a line is due when its pass chance under the
session grading rule, `p_pass(R, M)`, falls to 0.9, i.e. at a fixed
per-move target `R*(M)`; four arms are to be retrained on the cluster: A1
and A1c on line-level pass/fail, A1c-acc on accuracy and A1c-pass on
pass/fail through `p_pass`; true days follow the 0.9 pass chance. The
record answers the unresolved choice of the move/line recall proposal. Its
numbers are design arithmetic under independent moves (C = 0.5, S = 10
days), reproduced by a retained script (Python 3.13.3, numpy 2.5.4, scipy
1.18.1): one FSRS curve fitted to new-rule pass chances of 3, 6, 10 and 14
moves misses by up to 0.136, FSRS recall followed by `p_pass` by 0; one
review's mistake count carries 1.03–48 times the information of its pass
bit. No code, data, weights or app behavior changed. Commit hash assigned
by its landing commit.

## 2026-11-16 Decide the session grading rule in its own topic

Decided in the 2026-11-16 grading discussion and recorded as a new topic at
the project's request: the [session grading record](topics/session-grading/session-grading.md)
specifies the rule, its rationale, test vectors, implementation targets,
open items and validation plan. Rule: mistakes are moves wrong on the first
attempt; the mistake limit is 0 for lines of 3 moves, 1 for 4–7, 2 for
8–12 and 3 for 13 or more; above the limit is Again, at the limit Hard,
below it Good (Easy only without mistakes). Time is the mean of
browser-measured times of first-try correct moves without the line's first
move, each capped at 20000 ms, without a baseline; bands Fast < 1500 ms,
Normal to 3500 ms, Slow to 8000 ms, Very slow above. Without mistakes, Slow
stays Good and Very slow gives Hard; with mistakes below the limit, Slow or
Very slow gives Hard. The time values are starting values from published
orders of magnitude, not calibrated. The app's relearn prompts stay. The
record's evidence measures catalog line lengths (2,719 lines, 3–18 player
moves, 49.2% at 5 or fewer) with a retained script and gives binomial
design arithmetic comparing four mistake rules and two Good rules. Review
dataset section 3 now points to the new record and keeps the export's
grading inputs, the earlier rule and the pre-decision evidence (its 800 /
2100 ms candidate marked superseded); System architecture, Synthetic
players' ownership table, Open work, the reading index and project context
follow; a new Session grading page joins the navigation. No code, app or
data changed; the simulator and the app keep the earlier rule until the
record's implementation targets land. Documentation build, freshness check,
reader check and strict lint pass with kit 5.0.0 (Python 3.13.5, run with
`PYTHONUTF8=1` on Windows; 99 formulas compile); both changed pages were
reviewed in the browser at desktop and phone widths. Print, no-JavaScript,
reduced-motion and keyboard checks were not run. The commit hash is
assigned by this entry's landing commit.

## 2026-11-16 Grade from accuracy and total time

Decided at the project's request: the grading function takes two inputs,
the session's accuracy (share of moves right on the first attempt) and its
total time as mean time per move; one wrong move no longer gives Again by
itself, and the player finishes the line as before. Updated section 3 of
the [review dataset record](topics/review-dataset/record.md): both
decisions with rationale, the open choices (accuracy boundary for Again,
whether mistakes cap the grade, time boundaries, counting mistakes versus
accuracy), a non-decided starting structure, the deliberate implementation
lag, and consequences for training's pass label, the hidden truth and both
memory models. Section 3.5 adds accuracy evidence from the 2026-11-13 run's
123,891 Repeating sessions: 38.4% had a mistake, and one mistake leaves a
median accuracy from 0.67 on 2–3 move lines to 0.91 on 10 or more. The
Review data and grading chapter is restructured from it; the Open route
and the System architecture note follow. No code, app or data changed.
Documentation build, freshness check and strict lint pass with kit 5.0.0.
The commit hash is assigned by this entry's landing commit.

## 2026-11-16 Worked example of the two hidden memory models

Requested to explain the multiplicative versus FSRS hidden memory difference
with an example. Added a worked example to section 7 of the
[synthetic-client record](topics/synthetic-clients/record.md): one review of
a 6-move line (C = 0.5, S = 4 days) under both rules, for Good, Hard and
Easy, a high-difficulty line, a late review, a mistake and a strong line,
plus the first-exposure states. Numbers come from the package's own update
functions with FSRS-6 default weights, computed on 2026-11-16; they are not a
simulation result. The Synthetic players page gains the subsection
"Example: the same review under both rules". No code, data or result
changed. Documentation build, freshness check and strict lint pass with kit
5.0.0. The commit hash is assigned by this entry's landing commit.

## 2026-11-16 Grade by mean time per move; intervals open

Decided at the project's request: a clean session is graded by its mean time
per move alone. The earlier baseline subtraction and its hesitation
thresholds are removed from the specification, because the app cannot know
a real player's baseline. Rewrote section 3 of the
[review dataset record](topics/review-dataset/record.md) with the decision,
rationale, the open Easy/Good/Hard intervals and the deliberate
implementation lag (simulator and app keep the earlier rule until the
intervals are set). Section 3.5 records a synthetic check on the 76,287
clean sessions of the 2026-11-13 run: keeping the earlier boundaries on the
mean time per move gives 5.8% Easy instead of 31.5%; a candidate 800 / 2100
ms keeps the mix close (35.3% Easy) and changes 6.5% of clean grades. The
Review data and grading chapter is restructured from it; System
architecture notes that the app keeps its boundaries for now; an Open route
tracks the intervals. No code, app or data changed. Documentation build,
freshness check and strict lint pass with kit 5.0.0. The commit hash is
assigned by this entry's landing commit.

## 2026-11-16 Show the trait values the synthetic clients use

Requested to show baseline_ms and the concrete parameter values the
simulated players use. Extended section 3.3 of the
[review dataset record](topics/review-dataset/record.md) with each trait's
meaning, profile means, configured spread, allowed range, and the minimum
and maximum over the 300 clients of the 2026-11-13 run's `clients.csv`
(measured 2026-11-16 from the local generated file, hashes in that
experiment's dataset manifest): one α at the 0.1 limit, two β at 0. It
states that the baseline cancels in a synthetic clean grade and that the web
app grades with a zero baseline. The Review data and grading page gains the
subsection "What the simulated players actually use". No code, data or
result changed. Documentation build, freshness check and strict lint pass
with kit 5.0.0. The commit hash is assigned by this entry's landing commit.

## 2026-11-16 Explain how hesitation sets the clean-session grade

Requested to show how simulated hesitation times influence the grade. Added
section 3.3 to the [review dataset record](topics/review-dataset/record.md):
in a clean session the baseline cancels, so the graded delay is the mean
per-move hesitation 1000·H·exp(β(1−R))/(1 + α·reps); lower recall pushes
toward Hard, practice toward Easy. It adds expected delays and grades for
the three benchmark profiles at R = 1, 0.9 and 0.7 and reps 0 and 5 (formula
arithmetic at mean traits, not measurements). The Review data and grading
page's grading chapter gains a subsection and Figure 3 from it; the
calibration figure became Figure 4. No code, data or result changed.
Documentation build, freshness check and strict lint pass with kit 5.0.0.
The commit hash is assigned by this entry's landing commit.

## 2026-11-16 Explain how the two hidden memory models differ

Requested to make the multiplicative versus FSRS hidden memory difference
understandable on the site. Added "How the two updates differ" to section 7
of the [synthetic-client record](topics/synthetic-clients/record.md): what
both share, a question-by-question comparison of the stability updates read
from `memory/multiplicative.py` and `fsrs/model.py`, the multiplicative growth
factor at R = 0.9 and 0.5 (formula arithmetic), and the two studies' test
pass rates (58.2% and 38.4%) with the different catalog groupings; the cause
of the gap was not measured. Rewrote the page's hidden-memory chapter from
it and added its numbers to the record's numeric-source table. No code,
data or result changed. Documentation build, freshness check and strict
lint pass with kit 5.0.0 (lint notes about worklog links predate this
change). The commit hash is assigned by this entry's landing commit.

## 2026-11-16 Explain weight-space programming as a separate proposal

The user requested a concept-only proposal and publication. Added
[the explanation](open/weight-space-programming.md), its original mechanism
figure and an Open route. It distinguishes direct neural parameter editing
from trained parameter generation and Tempo's explicit FSRS equations. The
note cites the original report, HyperNetworks and a subsequent known-rule
study; their experiments were inspected, not reproduced. A toy ReLU example
illustrates direct weight writing without making a model-quality claim.
No implementation, model selection, training or performance experiment is
adopted. The commit identity is assigned by this entry's landing commit.

A separate Sol High review checked the terminology and cited primary sources
and found no consequential issue. The original toy-neuron assertions and SVG
XML parse passed. The first strict lint correctly rejected an unregistered
figure; automatic Reference rendering also treated SVG as text. Added its
source/input manifest entry and registered this record as a source page, then
rebuilt successfully. The public route is `html/weight-space-programming.html`.

Desktop and 390 x 844 rendering were inspected by eye; the figure's desktop
size was capped after review, with no page-wide overflow at either width.
The phone table scrolls locally. Final build/freshness, strict lint, reader
preservation, 47 existing formulas and whitespace are the publication checks.
No ML/app tests, training, paper reproduction, print/reduced-motion rerun or
shared-engine regression run is claimed for this record-only change.

## 2026-11-15 Publish the neural proposal and possible recall bug

The user explicitly requested committing and pushing the two Open notes and
their routes. This landing includes the neural FSRS proposal, its mechanism
diagram, the suspected move/line recall mismatch and the earlier draft/review
chronology below. The proposal remains unaccepted for implementation; the
bug remains unconfirmed. No source behavior, weights, dataset or experiment
result changes. The commit identity is assigned by this entry's landing commit.

Reused the unchanged proposal's independent review, desktop/phone inspection
and sparse-history probe. Final publication checks cover a fresh build,
strict lint, six-page reader preservation, all 47 existing formulas and
whitespace. Historical worklog link/title notes remain informational. No
training, app tests or shared-engine regression rerun is claimed. The earlier
entries describe the local draft state before this publication request.

## 2026-11-15 Track the possible move/line recall mismatch

At the user's request, added an Open route and
[suspected-bug record](open/recall-target-mismatch.md). It distinguishes
verified per-move generation and whole-line fitting from an unconfirmed
contract defect, records the possible intentional approximation, and names
the minimal investigation and decision needed before changing behavior.
The optimizer-start issue is left unchanged. This local documentation update
does not adopt the neural proposal or run/fix either approach.

## 2026-11-15 Save neural FSRS proposal and assess the existing approach

At the user's request, saved the unaccepted
[neural parameter-estimation proposal](open/neural-fsrs-weights.md) under Open,
with its mechanism diagram and an OPEN.md route. It separates research from
deployment, defines prefix-only inputs and matched baseline chronology, and
records unresolved execution budgets and success criteria. No training or
runtime change was authorized or made. This is a local review draft; it has
not been committed or pushed.

Reviewed the current trainer, replay/evaluation helpers and retained results
at `62ff67b`; an independent read-only review inspected simulator, experiment
and runtime differences. The proposal records strengths, target/clock
mismatches, a known better starting vector and remaining scheduling evidence.
Historical numbers were inspected rather than reproduced.

Probed sparse-history personalization → an empty result has no expected
columns and subsequent access raises AttributeError; extracted current
helpers used the actual NumPy model and pandas, without entering the
optimizer. Execution took 2.2 seconds; investigation time was not recorded.
The proposal retains the reproduction and environment. No full CLI, ML test
suite, generation, fitting or benchmark was run; SciPy/pytest/py-fsrs were
unavailable in the inspected bundled environment.

Documentation build/freshness, six-page reader preservation and strict lint
passed; all 47 existing formulas compiled. The kit still lists informational
notes for CLAUDE.md's title and retired links in historical worklog entries.
The new proposal's local generated links and anchors were checked separately.
Its Reference rendering was inspected at desktop width and 390 x 844, with
no page-wide overflow; the comparison table scrolls locally on phone. Shared
engine tests, print and reduced-motion checks were not rerun for this plain
record addition. The proposal is available in the local preview only.

## 2026-11-15 Consolidate topic ownership and audit code coverage

The user explicitly requested the actual record merges/splits, an audit of
code for missing documentation, a proper HTML explanation for every real
topic, complete applicable checks and publication. The prior menu pass had
established file rendering, not complete subject coverage. This landing
implements the accepted six-topic structure in the source records too.
The commit identity is assigned by this entry's landing commit.

### Scope and actual consolidation

Base: clean `main` at `788e06039dd2869b23261dd80ea8fc49367ab33c`.
The bounded work covered current source/configuration, related tests by
inspection, retained driver interfaces and existing evidence. It changed
documentation and links only; no runtime behavior, input data or numerical
result was authorized to change. Work stopped after every current code area
had an owning explanation, review findings were addressed, all six topic
pages were synchronized and applicable documentation checks completed.

- Frontend and whole-flow records are merged into
  [App & Practice](topics/app-practice/app-practice.md). The old two topic
  folders are gone. The merged topic owns screens, board input, identity,
  saved lessons, HTTP contract, display semantics and the player journey.
- Catalog decisions and the database schema are merged into
  [Catalog & Data](topics/catalog-data/catalog-data.md). The opening-library
  material is [historical provenance](topics/catalog-data/provenance.md)
  inside that topic. Unique field mappings, types/required values, rationale,
  queries, identities and old migration evidence are retained. The duplicated
  standalone schema HTML is retired, with its exact Git source cited there.
- [System Architecture](topics/system-architecture/system-architecture.md)
  owns runtime coordination, session/transaction boundaries, selection,
  grading, weights and the terminal demo, linking the app journey.
- Simulator policy and hidden memory implementations move from Training into
  [Synthetic Players](topics/synthetic-clients/record.md); [Review Dataset](topics/review-dataset/record.md)
  owns telemetry, sidecars, grading and future calibration. [Training](topics/fsrs-training/fsrs-training.md)
  owns replay, fitting, metrics, artifacts and scoped historical results.
- The completed retraining plan is retired. Its accepted comparison/metric
  criteria and unique motivation probe are absorbed into Training, with an
  exact pre-change Git link for the superseded protocol/task text.
- Product acceptance moves to [the open backlog](open/product-backlog.md);
  package setup moves from the nested README to [ML development](development/ml.md).
  The repository root retains the only project-authored README.

The six authored topic URLs remain stable (`whole-flow`,
`system-architecture`, `opening-catalog`, `synthetic-clients`,
`review-dataset`, `fsrs-training`). Their canonical source/Reference paths
follow the consolidated owners. The [reading index](index.md#reading-order)
and project context route those owners. No generic documentation/audit topic
or archive collection was created.

### Code-to-documentation audit and findings

The source inventory covered eight backend source/launcher files, all 23
frontend source/style/asset files plus configuration/entrypoint and three
helper test files, all 17 ML package files, four generation configurations,
four ML test files and six retained experiment Python drivers. The historical
HTML prototype was classified as a non-current design source. Root also
inspected CI/site configuration, the figure recipe and SQLite store/schema.
Topic-local coverage tables map modules/symbols to the filled explanations;
tests inspected are distinguished from checks actually executed.

New coverage includes HTTP validation/errors, coordinate move input,
resume/identity/cache isolation, clock and snapshot displays, commit/response
failure boundaries, store locking/upserts/constraints, generation policy and
random streams, hidden models, output identity/alignment/rounding, replay
masks/targets, optimizer/personalization and metric/artifact contracts.

Independent reviews compared source and predecessor records. Corrections:

- Restored catalog DDL type/nullability details in a 27-column matrix;
  limited line-ID preservation claims to the implemented operations.
- Corrected an inherited classifier deletion pin: `ea3d01d` removes it;
  `825e9d8` is the retained pre-removal source.
- Documented same-page lesson-return desynchronization as a source-derived
  inference: App retains the initial response while LessonPage advances local
  state, so a shell/hash return can show a stale position and later receive a
  stale-index/closed-session response. No app failure was executed here.
- Corrected the decay-clipping explanation: exported w20 can be clipped,
  but current hidden start/update do not read it and use trait-derived R.
  The limit concerns exported/fitted representability, not a changed hidden
  simulation. No incidence was measured.
- Documented the fresh generation-directory precondition. The generator can
  retain/hash stale CSVs, including old hidden weights. This follows source
  control flow; no historical dataset contamination is established.
- Retained study drivers expose a reversed paired-gain legend (positive
  actually favors the first-named model), an exact-clock loss mask retained
  during calendar replay, and a formatter that embeds historical constants
  and rounds despite its broader automatic/unrounded claim. Current Training
  explains these discrepancies without recomputing recorded scores.

Existing no-hints/planner-only requirements remain settled; implemented
review hints/direct selection remain unresolved deviations. Missing human
calibration, app-to-training export, current catalog importer and operational
recovery policies remain explicit limitations, routed to their owners. This
pass does not turn them into accepted requirements or implemented features.

### Verification and evidence scope

Documentation used the existing project Python 3.12.14 environment,
Mistune 3.3.4, Pygments 2.21.0 and Node 24.13.0/KaTeX 0.16.11. Full build,
freshness, strict lint, reader preservation and scoped content checks are
recorded for this source state. New topic inputs required intent-to-add
registration before the kit could build them; the first integrated build
also correctly rejected eight retired generated Reference files. Those
exact old build outputs were removed, then the complete site was rebuilt.
No shared-kit source or pin was changed.

There are six real topic folders plus Home, each with its authored entry;
all have canonical records except the reader-free Home. The tracked Markdown
coverage inventory is 28 files: seven authored entries and 21 Reference
sources, with no unmatched file. The corresponding public bundle has 28 HTML
routes. A local HTTP sweep returned 200 for all 28; the old Guide and
four sampled retired Reference routes returned 404.

A new read-only SQLite check confirmed all four field/index layouts,
82 families, 2,719 lines, 1,889 leaves and no foreign-key violations; seed
SHA-256 before/after remains
`5eb848f110d5f3634344b854038a4482a16c7d2ecc7da782b01c2b326188eaa0`.
The owning data record contains the command and limits. No Store startup,
write connection, migration, training, benchmark or app session ran.

The architecture figure recipe's current input path was updated after the
merge; the SVG remains byte-identical at
`f057fd808e6f4fc5d2c084bbca814701c819814e63395039d144966faeaf97da`.
The source HTML remains a required drawing input. `backend/store.py` changed
only its documentation-path comment; an AST comparison with the base is
identical. Frontend/ML code, weights, seed and numerical experiment outputs
are unchanged. Two historical SUMMARY files have exactly three href repairs
(plan to pinned Git source, catalog to current owner); measured prose and
results are preserved.

Worklog entries remain append-only. `worklog_links_checked_from` is set to
2026-11-16 so same-day historical entries can retain their original paths
through this consolidation. This entry's current links were checked separately;
that cutoff does not exempt current records/pages from strict lint.

Root inspected all six rendered pages in wide (1440 x 1000), phone
(390 x 844) and equal-column reading. Initial geometry checks found no
page-wide overflow, broken images or SVG labels below 11 px. The by-eye pass
found several narrow tables and clipped flow labels; ten table regions were
made locally scrollable/focusable and labels shortened, then the affected
rendering was checked again. All original source words, public anchors,
tables, media and SVG geometry remain covered by reader parity. The site
uses ordinary figures, with sequential captions and source/prose links.

Temporary copies with every script element removed exercised static reading
at both widths for all six topics: all chapter sections remained visible,
with no document overflow. These copies used identical CSS/media paths;
this was a derived no-script fixture, not a browser preference toggle.
Keyboard menu/focus, table scrolling, reader/history navigation and actual
Reference citations were checked in the normal site. Print/reduced-motion
rules were inspected in the unchanged shared CSS; native print output and
reduced-motion emulation were unavailable through this browser API and are
not claimed as executed checks. The previously recorded Windows shared-kit
suite failures remain historical limitations; no successful fresh engine
suite or application test run is claimed.

The earlier preview listener had ended. The owned generated-output server
was restarted hidden on loopback port 18321 and retained for the user;
port 8321 was not touched. A stale error-page tab required a fresh tab in the
same approved browser after the server was confirmed reachable. No browser
security settings or transport were changed.

## 2026-11-15 Curate topics and enable Reference

The user requested removal of the starter Guide, kit 5's Reference section,
a full merge/split/order pass, HTML counterparts for the topics, a local
preview and publication. They explicitly chose curated topic pages in the
main menu, with plans and experiment detail in Reference.

The [reading index](index.md#reading-order) records the six-topic order:
App & practice, System architecture, Catalog & data, Synthetic players,
Review data & grading, then FSRS training. The browser overview joins the
player journey; library provenance, catalog rules and schema share one
human overview while keeping separate canonical records. Producer model,
telemetry/grading and fitting remain distinct. Human calibration remains a
future chapter; backlog, setup, plans and results remain supporting records.
The Guide page and record were removed. No replacement documentation topic
was created. Historical worklog links to retired sections now point at their
committed versions; their historical statements are preserved.

Six curated pages plus Home are built, alongside 24 automatic Reference
pages. A tracked-Markdown inventory found 31 existing files: seven authored
entry pages and 24 Reference sources, with no missing HTML counterparts.
The 11 topic records are files, not 11 required main-menu topics. Existing
source and experiment paths, public section anchors and legacy generated
heading aliases were retained. Current overview links lead to rendered
Reference pages. The reading index links to the published overview routes
so it works as a source record as well as a Reference page.

App and ML contributors independently inspected the other side's content
against records and source at `dab04ac`. Missing legacy heading aliases and
one baseline-provenance omission were corrected before landing. Canonical
records received figure and number provenance before the new overview
material. The catalog tree uses verified seed rows, not an invented example.
Current app deviations and synthetic-only limitations remain explicit;
this presentation change grants no new product or experiment acceptance.

Executed documentation checks in the existing Python 3.12.14 project
environment, with Node 24.13.0 for KaTeX:

- Full build, non-mutating freshness and strict lint passed. All 47 formulas
  on three pages compile. Lint reports zero warnings; the existing automatic
  `CLAUDE.md` page has an informational filename-title fallback note.
- Reader parity passed on all six reader pages, preserving words, code,
  links, media, public anchors, folds, tables and SVG geometry.
- All 31 public HTML routes returned HTTP 200 from the owned local preview
  server; the retired Guide route returned 404.
- All six overviews were inspected in wide (1440 x 1000), phone (390 x 844)
  and equal-column reader layouts. Browser measurements found no document
  overflow or broken images. Architecture/schema drawings use labelled
  local scrolling to retain legible labels. Narrow training tables now
  scroll locally with focusable labelled regions. Keyboard scrolling was
  exercised, and Escape closed the phone menu and returned focus to its
  opener. A training citation opened its actual Reference page and fragment.
- The by-eye pass found cramped technical table names and clipped flow
  labels; those were corrected. Intermediate table wrappers swallowed
  adjacent Markdown, and a Windows default-encoding read damaged punctuation;
  both were caught in rendering and corrected using explicit UTF-8 and blank
  block boundaries. Formula, link and rendering checks were repeated after
  those corrections.
- The new diagrams replace the architecture/flow text-tile slide faces;
  their prior open design choice is resolved by this ordinary-figure layout.

No app, training or benchmark run was required or executed. App source,
seed data, weights, experiment artifacts and the kit pin are unchanged.
The shared engine was not edited; its previously recorded Windows suite
failures remain historical limitations, not a fresh successful suite run.
No-JavaScript, reduced-motion and print output were not re-exercised in the
browser for this content pass. Exhaustive keyboard/touch coverage is not
claimed. The local server on loopback port 18321 is retained for the user's
preview; port 8321 belongs to another project and was left alone.

## 2026-11-15 Relocate the kit audit

At the user's request, removed `docs/topics/documentation/documentation.md`
after distributing its useful material to existing owners. Setup and
publication policy live in `docs/PROJECT_CONTEXT.md`; catalog verification
in the opening-catalog evidence; ML evidence and cleanup choices in FSRS
training; legacy HTML and slide choices in their subject records. Current
index/page/open-work links were updated. The prior audit entry's link alone
now targets its committed Git version; its historical wording and results
were preserved. No new topic or replacement audit document was created.

The following preserves the completed kit 5 audit evidence from `5e709b8`.
These are historical results, not claims that the relocation reran app or
experiment tests. The checks for this relocation are recorded before landing.

### Prior audit scope

The completed kit adoption and documentation audit started from local merge `5d6b81c` on 2026-11-15:
all project docs, six existing topic pages, site configuration, app source
and current ML code. Historical experiment records/results and old worklog
entries retain their original source scope.

Work is limited to docs and their configuration. It does not change app
behavior, catalog, inputs or weights. Checks cover documentation build, lint,
reader regression and rendered review; no training or benchmark is rerun.
A contradiction requiring a product decision is recorded, not resolved by
inventing approval. Temporary failed checks are distinguished from results.

### Prior kit and environment

| Item | Identity |
|---|---|
| Previous kit | 3.2.1, `f34cf63e769fa49a16e42f9768aa239e94dadac5` |
| Adopted kit | 5.0.0, `25c058d094160faa517ec16f72ab44ed984c87ad` |
| Migration | 4.0 content steps, then 5.0; one pin movement |
| Environment | `.build/docs-env`, created using desktop-bundled Python; project-local dependencies |
| Packages | `mistune==3.3.4`, `Pygments==2.21.0` |
| Python | 3.12.14; the plain `python` alias on this host did not work, so the project environment was created from the bundled interpreter |
| Build output | `.build/docs/`, ignored |
| Commands | [Project context](PROJECT_CONTEXT.md#documentation-website) |

The initial 3.2.1 build passed. Strict lint found 29 pre-existing `OPEN.md`
bullets without owning-document links. The first 5.0 build passed; its strict
lint also found numbers only on the Guide slide face. These baseline
findings do not establish an app regression.

### Prior audit corrections

- Current app records distinguish implemented browser/API behavior from
  proposed hosted deployment and future personalized planning.
- Storage/API descriptions separate browser identity/progress from SQLite
  history and identify the absence of account authentication.
- The settled no-hints/planner-selected Repeating contract remains; current
  deviations are recorded for a decision in the frontend topic.
- ML docs distinguish current `ml/tempo_ml/` commands from retired simulators
  and historical results. Source pins and measured limitations remain.
- Product acceptance has a subject record; `OPEN.md` holds routes instead
  of detailed, partly stale checklists.
- The router includes the new capability-map route. No dedicated reusable
  supporting-tooling tree is declared; domain app/ML source and experiment
  scripts keep their existing owners.
- Manifest-hashed SVG figures use LF checkout through `.gitattributes`, so
  Windows line-ending conversion does not silently change their byte identity.

### Prior conformance and verification

Executed after integration: full site build, freshness check, strict lint,
and `build --check-reader` pass; the latter preserves words, links, media,
anchors and SVG geometry for all five reader pages. The home page uses no
chapter reader. All 47 formulas on three pages compile with KaTeX 0.16.11.
Source inspection is not app runtime or visual validation.

A disposable fresh local clone of the committed candidate also passed the
full build, freshness, strict lint, five-page reader check and all 47 formula
compilations. Its submodule was initialized at the exact adopted pin; only
tracked project sources were available. The figure SHA-256 still matched
after Windows checkout. This reused the documented pinned documentation
environment; it is not a clean-machine dependency-install qualification.

Shared-engine checks were also executed with the generated starter fixture:
347 Python tests ran in 177.083 seconds, with 9 failures, 4 errors and 28
skips. The suite is not clean on this Windows host. Reported cases include
POSIX `/tmp` working directories, slash-format expectations, CRLF byte
comparisons, path ordering and Windows path normalization in pin/local-file
checks. The pin helper compares Git's slash-form path with a native Path;
the consumer's actual pin was therefore additionally checked with
`git -C .docs-kit branch -r --contains HEAD`, which lists `origin/main`.
No shared-kit source or test expectations were changed to hide these failures.

The failing modules/cases were `test_kit_pin` (two unpublished-pin checks),
`test_portability` (three unrelated-working-directory errors and two shared
asset byte comparisons), `test_markers` (registry path extraction),
`test_reference_listing` (route ordering), `test_site_contract` (declared
local artifact path), `test_source_links` and two `test_source_pages` cases
(slash-form link diagnostics). No rerun with altered thresholds or patched
upstream code was used. Missing optional page-lock dependencies account for
some skips; the suite's exact skip reasons remain its own test output.

The Node reader-navigation/fold/key/dialog/history/column tests and
panel-switcher logic tests pass. Math-renderer and source-file-link Node
tests pass after supplying the generated starter output at their expected
fixture path; their first invocation lacked that fixture. These fake-DOM
checks are not browser pixel inspection. Page-lock behavior was not adopted
or qualified. The passing Tempo checks do not imply the entire upstream
cross-platform suite passes.

| Conformance item | Disposition |
|---|---|
| Pin | v5.0.0 release reachable on kit remote |
| Build/lint/freshness/reader | Pass in working checkout and fresh tracked clone; 47 formulas compile; shared-suite Windows failures reported separately |
| Router | New capability-map route added; existing routes retained |
| Shared rules | Shared guides remain in kit; records contain project facts |
| Canonical homes | Context/index/topics/worklog/open routes present |
| Tooling | `tooling_roots = []`; capability map states current scope |
| Topic structure | Six existing sources; no new public topic page |
| Records/pages | Content reconciled; face design decision below |
| Open work | One-line linked routes |
| Compatibility | Existing topic routes and standalone HTML retained |
| Changed guides | Existing Guide/Home updated for kit and project |
| Rendered review | Six pages at wide/phone widths; all eight faces in-page and deck; paired diagrams checked; limits below |

### Prior rendered review

The page author reviewed the six published pages at 1440 by 1000 and 390 by
844, and the coordinator inspected the captures by eye. No document-level
horizontal overflow or broken images were observed. Latency/calibration
figures were also checked in two equal 495-pixel columns: their steps stack,
and long formulas scroll inside their own region. Phone chapter navigation
opens, Escape closes it and returns focus, Tab exposes a visible layout-control
outline, and deck Left/Right navigation works. These are focused checks, not
exhaustive accessibility or touch qualification.

Two observed rendering faults were fixed: shared CSS had overridden the
architecture SVG's region colors, and kit image inlining dropped the image's
minimum width. Original selector specificity and an opaque dark canvas now
preserve contrast; an inner labelled scroll region keeps the 970 by 422
drawing at 900 pixels wide on a phone. Its 12-pixel source labels therefore
render at approximately 11.13 pixels (design scale arithmetic). The source
HTML, definition and manifest recipe remain together, and extraction was
verified byte-identical to the SVG and its recorded SHA-256. LF checkout keeps
that identity stable across hosts.

All eight faces were inspected in their page and extracted deck at both
widths. No text cut off or parts outside the face were observed. Wide deck
faces are 1440 by 810; phone faces stack. Each still needs an owner decision
about design under the new real-visual rule:

| Face | First focus and empty-band observation | Design finding |
|---|---|---|
| `guide#pipeline` | Title, then highlighted ownership tile; broad bands above/below tiles | Tiles name owners but omit the chapter's flow arrows |
| `guide#slides` | Title, then bright 1/0 counts; broad bands around factor list | Text factors/counts repeat the chapter rather than show its mechanism |
| `system-architecture#components` | Host takeaway title, then application-host tile; broad bands around row | Deployment boxes lack the real component drawing shown below |
| `system-architecture#practice` | Shared-history title, then Learning/Repeating pair; broad bands | Labels do not show the actual state/grade transition |
| `system-architecture#live-demo` | Outcome title, then Run tile; broad bands | Run/read/inspect list is textual rather than a visual result |
| `whole-flow#catalog` | Catalog title, then catalog count tile; broad bands | Counts and labels do not show catalog structure |
| `whole-flow#learning-to-schedule` | Practice-flow title, then Learn tile; broad bands | Three labels repeat the prose without its transitions |
| `whole-flow#present-and-inspect` | Saved-review title, then PowerShell tile; broad bands | Text-only task list does not show the saved record |

The compact phone faces remain legible. The faces were not redesigned,
removed or newly created. Review-only generated decks/captures are scratch;
the observations above are the durable result.

Not executed: rendered no-JavaScript fallback, browser reduced-motion mode,
print output, exhaustive keyboard/touch checks, the shared automated browser
helper, or app runtime tests. Node tests cover some reader print/motion logic
in an imitation DOM; that does not qualify the browser output. The retained
standalone database-schema HTML received a content/source synchronization,
not a separate rendered qualification.

### Relocation checks

This cleanup passed the full documentation build, strict lint/link/anchor
checks, freshness check and five-page reader parity check; all 47 formulas
compile. The retired topic directory is absent and current internal links
no longer name it. Only the historical entry's pinned Git link remains.
Application code, catalog, weights and page layout were unchanged. App/ML
runtime tests, shared-kit regression tests and a new browser layout review
were not rerun for this content relocation; the prior results above retain
their original scope.

### Current owners of remaining choices

- [Publication and formula enforcement](PROJECT_CONTEXT.md#documentation-publication-choices).
- [ML evidence gaps](topics/fsrs-training/fsrs-training.md#historical-evidence-gaps) and [record cleanup](topics/fsrs-training/fsrs-training.md#retained-retraining-plan-and-ml-setup-guide).
- [Standalone schema HTML](topics/database-schema/database-schema.md#standalone-schema-html) and [architecture HTML](topics/system-architecture/system-architecture.md#standalone-architecture-html).
- [Guide faces](https://github.com/davszi/Tempo/blob/dab04ac60686267372bd087d9a6e591fda71b5a1/docs/topics/guide/guide.md#slide-design-review), [architecture faces](https://github.com/davszi/Tempo/blob/dab04ac60686267372bd087d9a6e591fda71b5a1/docs/topics/system-architecture/system-architecture.md#slide-design-review) and [flow faces](https://github.com/davszi/Tempo/blob/dab04ac60686267372bd087d9a6e591fda71b5a1/docs/topics/whole-flow/whole-flow.md#slide-design-review).

The commit hash is assigned by this entry's landing commit.

## 2026-11-15 — Adopt kit 5.0 and reconcile Tempo documentation

Upgraded `.docs-kit` from 3.2.1 (`f34cf63`) to 5.0.0 (`25c058d`) through the
4.0/5.0 migration steps. Preserved the six-page publication scope with
`reference_listing = false`; added the capability-map route and inventory.
Reconciled frontend/API/storage, schema, catalog, architecture, end-to-end,
synthetic-client, review-dataset and ML records with source, then synchronized
the existing pages and figure sources. Corrected catalog counts, retired
paths, timing units, historical/current claims and unsupported calibration
language. Moved the six product requests to an owning record; `OPEN.md` is
now routes only. Kept settled Repeating decisions intact and recorded the
implemented hint/selected-line deviations for the owner rather than approving
them. No app behavior, SQLite data, weights or historical experiment results
changed. Reason: the user requested kit 5.0 and an audit of all documentation.

Validation: Tempo build, freshness, strict lint and five-page reader parity
pass; all 47 formulas compile. Read-only SQLite checks confirm 2,719 lines,
82 families and 1,889 learnable variations. Independent review findings were
corrected. The shared kit's Python suite ran 347 tests with nine failures,
four errors and 28 skips on Windows; Node reader, panel, math and source-link
checks pass. Exact scope, rendered-review findings, reproduction identities
and remaining owner choices are in the
[documentation adoption record](https://github.com/davszi/Tempo/blob/5e709b82e12a9a4889187735fd90ddfa0840765d/docs/topics/documentation/documentation.md).
Existing slide faces and unapproved file retirements remain explicit follow-up,
not a claim of complete kit-design conformance. No push or publication was
performed. The commit hash is assigned by this entry's landing commit.

## Merge frontend learning into main

On 2026-11-15, merged `feature/frontend-learning` at `c12eb50` into `main` at `ea3d01d`, retaining the frontend and backend integration from the feature branch and the current ML package, FSRS-memory simulator and experiment records from main. Resolved the sole conflict in this worklog by preserving both branches' entries. Reason: land the frontend branch at the user's request. Validation on Node.js 24.13.0: `npm ci` completed with zero reported vulnerabilities; `npm test` passed all 12 tests; `npm run build` passed TypeScript checking and production bundling. Source comparison confirmed backend, frontend and prototype files match the feature branch and ML files match main. Backend, ML and documentation checks were not run because this host has no working Python installation; the prior Pages run already failed at strict lint. No browser review was performed for this merge. The commit hash is assigned by this entry's landing commit.

## Add FSRS-6 hidden memory to the package simulator and remove ml_1000bots

Added a second hidden memory model to `ml/tempo_ml/simulator/`: `memory/fsrs.py` gives each client its own 21 FSRS-6 weights (defaults with log-normal noise, sd 0.15, on w0–w16; w20 = the client's C) and updates stability and difficulty with the graded FSRS-6 rules, with the same 1-day lapse floor as the multiplicative model. It is selected with `"memory": "fsrs"` (`configs/fsrs-memory*.json`); the default stays `multiplicative`. `clients.py` gains a branch used only by graded memory models, `LineMemory` an optional `difficulty`, `practice.py` the `memory` and `fsrs_weight_noise` fields (the weights come from their own random stream), and `generate.py` writes `memory_weights.csv` for FSRS memory; `fsrs/train.py`'s `fit` accepts optional `ftol` and `gtol`. Ran arms A1 (py-fsrs), A1c and B1 of the [retraining plan](topics/fsrs-training/retraining-plan.md) on it with the A2/B2 configuration, split, trainer settings and metrics: on 60 test clients (38.4% pass) the defaults score log-loss 0.8307, A1c 0.6084 and B1 0.6091 (86% of the gap to a perfect predictor, 0.5735); B1 is 0.0008 worse than A1c; A1 scores 0.7135 on exact time and 0.6127 on calendar days, its training clock, against 0.6117 for A1c. Removed `ml/ml_1000bots/` (simulator, opening library build, `tempo_v1`, first training run; retrievable at `825e9d8`) at the user's request: the package now covers its FSRS-memory arms, and two simulators no longer need maintaining. Its unlanded exploratory work (A1/A1c/B1 on 1,000 clients, a loss benchmark, a schedule comparison, a cross-test and a re-implementation of the A2/B2 policy) was not committed; the experiment record summarises the parts that led to this run. Updated the FSRS training record, the retraining plan status, `PROJECT_CONTEXT.md`, `docs/index.md`, `ml/README.md`, the opening library and catalog records and product to-do 6 for the removal. Reason: compare the two memory models with everything else identical, in one code base. Checks: 45 tests pass (3 new: FSRS memory matches `tempo_ml.fsrs.model`, weight sampling, lapse floor); with `configs/multiplicative-memory*.json` the generator writes the same eight CSVs, byte for byte, before and after the change; a clean checkout of `825e9d8` plus exactly these changes regenerated both datasets byte for byte and reproduced all three weight files and every score exactly; Documentation build passes; lint reports the 29 existing "bullet without an owning-doc link" errors in `OPEN.md` (30 before; one of these bullets gained a link). Record: [2026-11-14-fsrs-memory](../ml/experiments/2026-11-14-fsrs-memory/SUMMARY.md). The commit hash is assigned by this entry's landing commit.

## Retrain the 300-client FSRS-6 variant on the cleaned catalog

Ran the `ml_300bots` part of the [retraining plan](topics/fsrs-training/retraining-plan.md). The generator now reads the opening catalog from `backend/tempo_demo.sqlite` (families drawn uniformly, since the catalog has no popularity column); `train.py` gained `--target {pass,true}` (log-loss on pass/fail, or MSE on the hidden `p_clean`) and `--no-personalise`; train and benchmark report RMSE(bins), RMSE and MAE against the truth, and the error in days to 90%. The whole v1 run (`experiments/fsrs-synthetic-v1/`) and its page `ml/ml_300bots/fsrs_results.html` were removed at the team's request (retrievable at `09f8a22`), and generated data is now ignored. Results on 60 test clients, RMSE against the true chance: defaults 27.7 pp, pass/fail arm A2 14.1 pp, true-recall arm B2 13.8 pp (B2 stopped at the 300-iteration limit); hold-out clients agree. Scored on the same clients, the v1 weights reach 13.1 pp, better than A2, and also a lower log-loss on A2's own fit clients, so A2's optimizer stopped in a worse local optimum; A2 stays better calibrated (2.6 vs 4.1 pp). In days, A2 and B2 schedule a median 0.14 and 0.10 days early, and 45–47 days early on lines whose true time to 90% is 30 days or more. After the run the package moved to the shared layout: `ml/ml_300bots/ml_engine/src/tempo_ml/` became `ml/tempo_ml/` with `catalog.py`, `fsrs/` (`model.py`, `train.py`), `simulator/` (`clients.py`, `memory/multiplicative.py`, `recall.py`, `practice.py`, `grading.py`, `generate.py`, which now takes `--config`) and `evaluate/` (`metrics.py`, `days.py`); generator settings in `ml/configs/multiplicative-memory*.json`; tests `ml/tests/` (simulator, memory models, trainers, metrics); generated data `ml/data/` (ignored); and the run `ml/experiments/2026-11-13-fsrs-synthetic-v2/` with `SUMMARY.md`, `results/binary/` (A2), `results/true-recall/` (B2), `dataset_MANIFEST.txt`, `code.diff` (the run used uncommitted code on `09f8a22`) and its scripts (`holdout_benchmark.py`, `compare_v1.py`, `benchmark_data.py`). `ml/ml_300bots/` and its `summary.md` were removed; `ml/ml_1000bots/` is unchanged and not yet moved. The catalog reader follows `d2e5903` and reads only `family_side`. Checks: 42 tests pass (7 new), including loading the current catalog; regenerating the data from `09f8a22` plus `code.diff` reproduced all eight CSVs byte for byte; after the reorganisation a test dataset is byte-identical and the v1 comparison and hold-out benchmark reproduce exactly; the 21 `ml_1000bots` tests still pass. Record: [2026-11-13-fsrs-synthetic-v2](../ml/experiments/2026-11-13-fsrs-synthetic-v2/SUMMARY.md). The commit hash is assigned by this entry's landing commit.

## Rebuild the frontend from the UI prototype and connect it to the backend

On 2026-11-14, on `feature/frontend-learning`, replaced the React screens in `frontend/` with the design of `prototype/tempo.html`, now driven by the backend instead of browser-only data. Screens: a dashboard with a 30-day memory timeline and the lines fading soonest (product to-do 4), Learning mode filtered by `opening_families.family_side`, an opening page with the board beside every learnable variation, guided lessons that save progress in the browser and resume where the player left, Repeating mode (no hints; the first mistake shows the expected move once, a second offers re-learning or continuing), the repertoire with recall, days until forgetting and review history (product to-dos 1 and 5), and themes with recoloured Lichess piece sets (credits shown in Settings). Every opening is learned and reviewed only from its family's side.

Backend additions, all additive: `POST /api/repertoire` returns each learned line with its schedule, FSRS stability, current recall from the scheduler and completed reviews; `POST /api/review/line` reviews one chosen repertoire line from its family's side; `POST /api/review/abandon` closes a review after a mistake, graded Again, when the player chooses to re-learn; `POST /api/learning` accepts an optional `resume_at` at a position where the player is to move; a wrong move in Repeating returns `expected_move`. "Days until you forget" is defined as `next_review_at - now`, the moment predicted recall falls to the scheduler's target.

Checks: a scripted controller run on a copy of the demo database covered resume (and its rejection on the wrong side), learning to completion, a direct review with a wrong move returning the expected move, closing it as Again, a clean fast review graded Easy, the repertoire's recall and history, and refusing to review an unlearned line; the terminal demo completed for all three sides; `npm test` passed 12 tests (4 new for memory labels, the timeline and family grouping) and `npm run build` passed. In the browser against the local backend at 1440 by 900 and 375 by 812: learned an Alekhine line as Black, reviewed it with two mistakes then continued (graded Again), chose re-learning on a second review (Again recorded, lesson opened), left an Italian Game lesson at 4 of 18 half-moves and resumed it from the dashboard, dragged d2-d4, switched to the Walnut theme with Merida pieces, and saw no console errors or horizontal overflow. The commit hash is assigned by this entry's landing commit.

## Implement the opening catalog structure

On 2026-11-13, implemented the [opening catalog structure](topics/opening-catalog/opening-catalog.md) in the backend and the frontend Learning list. `opening_families.family_side` is now required and only `white` or `black`; Accepted and Declined families are folded into their gambit (Queen's Gambit, King's Gambit and Danish Gambit created); Four Knights Game is White; `opening_lines.side_in_games` is dropped; `opening_lines.parent_line_id` links each line to the longest shorter line of its family; only lines that no other line extends can be learned or join a repertoire, while existing repertoire lines stay reviewable. `Store.add_line` upserts on `moves_uci`. `Store` upgrades older databases at start-up, keeping line and family IDs and practice data; this replaces the family-split migration from `0d2dc08`. The committed demo database was upgraded this way: 82 families (43 white, 39 black), 2,719 lines, 1,889 learnable. The frontend Learning list shows learnable lines only and labels same-name lines with the moves where they differ. Two choices were settled with the user: parent links stay inside a family, and older databases are upgraded at start-up. The ML opening scripts and their CSV files are unchanged; the retraining plan's catalog query no longer selects `side_in_games`. Reason: apply the decisions of the catalog design review.

Checks with Python 3.13.5 and fsrs from `backend/requirements.txt`, on database copies: the start-up upgrade of the layouts at `0d2dc08`, `5cbe0a6` and `4ef8d43` kept every line's moves and all practice rows, with a clean foreign-key check and idempotent restart; heading line 1591 is refused in Learning over the HTTP API and the controller, leaf 1598 is learned, and repertoire heading 982 is still reviewed; `add_line` upsert, parent recomputation and side rules behave as recorded; the terminal demo completes for White, Black and Both. Frontend with Node.js 26.13.1: `npm test` passed 4 tests, including a new `distinguishingMoves` test; `npm run build` passed; the live Learning page listed 1,889 lines with distinct labels on same-name lines and no console errors. The committed demo database is the start-up upgrade of the previous seed (sha256 `5eb848f1…`); practice data from a local session after the upgrade was left out. Documentation build and freshness check pass; lint reports no new findings beyond the 30 existing errors in `OPEN.md`. The commit hash is assigned by this entry's landing commit.

## Record the accepted opening catalog structure

On 2026-11-13, recorded the decisions of a catalog design review in a new topic, [opening catalog structure](topics/opening-catalog/opening-catalog.md). The decisions: family side is only White or Black; `side_in_games` is removed; Accepted/Declined families merge into their gambit; progress stays per line; same-name lines are told apart by their moves in the frontend; `moves_uci` is a line's permanent identity; lines gain `parent_line_id`; and only subvariations can be learned. Reason: keep the agreed design in a record before implementation, and route its team confirmation through open work. No code, schema or data changed. Catalog counts come from read-only queries on `backend/tempo_demo.sqlite` at `0d2dc08`. The database schema and opening library records link the new topic, and `OPEN.md` routes to it. Brought the hand-written `docs/topics/database-schema/database-schema.html` in step with its record: it described the earlier three-table schema and now shows `opening_families`, the six-field `opening_lines`, the start-up migration note and the link to the new topic. Checks with Python 3.13 and `PYTHONUTF8=1`: the documentation build and freshness check pass. Lint reports no new findings; it still fails on 30 existing "bullet without an owning-doc link" errors in the product to-dos section of `OPEN.md`, the same count as before this change. The commit hash is assigned by this entry's landing commit.

## Plan the retraining on the cleaned opening catalog

Added the [retraining plan](topics/fsrs-training/retraining-plan.md) after the opening catalog lost its short lines in `5cbe0a6`. Both variants (`ml/ml_1000bots/`, `ml/ml_300bots/`) are to be retrained on the binary target, gain one true-recall arm each (MSE against the hidden true recall, diagnostic only), report the error in days, and stop holding datasets. Found that the `ml_300bots` generator cannot run: its catalog file `ml/ml_300bots/openings/opening_lines.csv` is not in the repository. Routed from `docs/index.md` and `docs/open/OPEN.md`; probe scripts kept in `docs/topics/fsrs-training/evidence/2026-11-13-probe/`. Nothing was retrained or deleted. Documentation lint reports no new errors; the build check needs Mistune, which is not installed here. The commit hash is assigned by this entry's landing commit.

probed scheduling error in days on `tempo_v1` val agents → first-run global fit schedules a median 0.27 days early (median absolute error 1.30 days, −10.5 days median on lines with a true interval of 30 days or more), default weights +0.04 days; true intervals up to 1,867 days dominate the mean, about 5 minutes.

## Learning mode: opening variations panel and drag-and-drop moves

On 2026-11-13, on the shared frontend branch `feature/frontend-learning`, the guided Learning session gained a Variations panel beside the board. It lists the lines of the same opening family from the catalog: first the lines that continue the current line, with the moves each one adds, then the other variations in opening-tree order. Learned lines are marked, the shortest unlearned continuation is marked as the suggested next line, and choosing any line starts a Learning session for it with the same side; the completion card offers the suggestion as "Learn next". Pieces can now also be dragged with a mouse or finger and dropped on the destination square; clicking a piece and then a square still works, and only the side to move can be picked up. The grouping logic lives in `frontend/src/lib/variations.ts`. Checks: `npm test` passed 7 tests (4 new for the variation grouping and move numbering), `npm run build` passed, and a browser check at 1440 by 900 against the local backend dragged e2-e4 in Alekhine Defense, clicked e4-e5, switched to the Four Pawns Attack from the panel, and saw a dragged wrong move answered with "Try again". The commit hash is assigned by this entry's landing commit.

## Integrate the browser frontend and fitted FSRS runtime

Combined Zeel's `frontend/` and `backend/` layout with the simulator, opening library, and first training run already on main. Moved the existing SQLite seed byte for byte and used the training run's fitted CSV at `backend/fitted_global.csv`. Excluded installed dependencies and build output. Main advanced to `ce8c46f` during integration. Its database added 78 practice events and six progress rows without changing the catalog or schema. Kept the original tracked seed from `4ef8d43` to exclude those added demo records. Moved the product to-do details into their own record to satisfy strict documentation lint.

Checks passed on Python 3.12 and Node 24: the Black-side terminal retry, an HTTP Learning-to-Review session on a copied seed, the scheduler's 21 fitted parameters, three frontend tests, the production build, 21 ML tests, and the documentation build, freshness check and strict lint. The HTTP session rejected an off-line move, selected the learned line for Review, and saved an Again grade and future due date. Chromium could not start in this environment. The landing commit supplies the source identity.

## FSRS training on synthetic clients

Added `ml/`, a synthetic-client simulator that follows the synthetic clients and review dataset records (three archetypes, practice speed-up, Again on any blunder, 500/1800 ms grading, the seven-column schema), and trained FSRS-6 weights on it. Proposed departures, not accepted by the team: recall decided once per line instead of per move, and extra columns `line_id`, `day`, `timestamp`, `baseline_ms`. Reason: with per-move recall, 93.0% of sessions were Again (22.2% with per-line recall) and the hidden true weights could no longer check a fit. Dataset tempo_v1: 1,000 clients, 97,605 reviews, seed 7; committed in `ml/data/tempo_v1/` (38 MB) with a sha256 manifest and regenerated byte-identical on 2026-11-12. Results on 200 unseen val clients, log-loss of pass prediction: default FSRS-6 0.3930, global fit 0.3910, true weights 0.3849; about 100 clients reach the plateau; per-client fits did not help (py-fsrs returns defaults below 512 reviews). Synthetic data only; the true memory model is FSRS-6, so results are optimistic. Checks: 21 FSRS-6 tests pass against py-fsrs 6.3.2. Record: [FSRS training](topics/fsrs-training/fsrs-training.md); experiment: `ml/runs/2026-11-11-first-training/SUMMARY.md`. The commit hash is assigned by this entry's landing commit.

## Opening library with White/Black side

Added `ml/openings/`: the Lichess chess-openings list (3,865 lines, CC0) and `classify.py`, which adds ECO group, family, variation, line length and a hand-set side for every base opening (69 white, 70 black, 1 both); Accepted/Declined families follow their base gambit. `side_evidence.py` checked the sides on 2,806,195 real Lichess games from two days: 92 of 93 families with a clear verdict agree; the exception is Benko Gambit Declined. All lines replay legally with python-chess and the name split rebuilds every original name. Side labels await team confirmation. Record: [opening library](topics/opening-library/opening-library.md). The commit hash is assigned by this entry's landing commit.

## Bring the latest demo data into the frontend branch

On 2026-11-12, merged main at `dc4678d` into `feature/frontend`. The incoming tree changes add `demo/fitted_global.csv`, `demo/synthetic_reviews.csv` and `demo/tempo_demo.sqlite` without conflicts. Verified the staged demo files match main and that the merge changes no frontend files. Builds and backend runtime tests were not rerun because no source or dependency inputs changed; the demo data was imported unchanged. The merge commit supplies the source identity.

## Merge main into the frontend branch

On 2026-11-12, merged main at `4b2824d` into `feature/frontend` to bring the team's current backend, architecture documentation and GitHub Pages configuration into the frontend branch. Resolved the single conflict in `docs/index.md` by retaining the frontend route and all routes from main. The frontend TypeScript check and production build passed through `npm run build`. Backend runtime tests and documentation rendering were not rerun: their source was imported unchanged from main, and the manual resolution only combines documentation links. The merge commit supplies the source identity.

## TEMPO practice backend and presentation walkthrough

Added the practice controller, ML controller, FSRS runtime, and SQLite schema for Learning and Repeating. Added the offline synthetic review generator and a Windows launcher for the local demo. The documentation site now links the System Architecture and End-to-End Flow pages from the sidebar. Verified all four review grades using the supplied weights, persisted stability and due dates, and reproduced the 50,400-session synthetic CSV. The documentation build, freshness check, and lint passed. Generated site files and local demo data are Git-ignored. The landing commit supplies the source identity.

## Review dataset schema and human calibration topic record

Created the canonical topic record (`docs/topics/review-dataset/record.md`) and page source (`docs/topics/review-dataset/index.md`) defining the CSV review session schema (`agent_name, opening_name, review_status, t_days, grade, total_time_ms, accuracy`), the normalized 4-point FSRS grading function based on blunder status and cognitive delay ($\bar{\Delta}$), and the Stage 2 human telemetry calibration pipeline. Registered the topic in `docs/site/site.toml` and `docs/index.md`. No application code was implemented.

## Synthetic client cognitive and behavioral model topic record

Created the canonical topic record (`docs/topics/synthetic-clients/record.md`) and page source (`docs/topics/synthetic-clients/index.md`) defining the cognitive traits, log-normal hesitation sampling, practice-based automaticity decay, FSRS retrievability, and soft blunder penalties for simulated players. Registered the topic in `docs/site/site.toml` and `docs/index.md`. No application code was implemented.

## Shared TEMPO context in the project context

Merged the team's shared TEMPO background (product purpose, vocabulary, the two modes, review planner, FSRS, synthetic clients, the four parts in scope, the earlier prototype and agent guidelines) into `docs/PROJECT_CONTEXT.md`, replacing the starter's placeholder purpose line. Reason: `AGENTS.md` makes that file the one orientation every agent reads first, and the kit names it the canonical home for project purpose, so a separate context file would go unread or duplicate it. The starter's repository map, build and review sections are kept unchanged. Only the Repeating Mode behaviour and synthetic training data are recorded as decided; everything under "What we are building now" stays open for team discussion. No build or application behaviour was measured. The commit hash is assigned by this entry's landing commit.

## Starter origin

Created a neutral documentation example with a project-owned page registry, a shared build-sheet theme and a visual guide. No application behavior or benchmark was measured. No consumer build or browser result is claimed by this template. The repository commit containing this file supplies its initial source identity.
