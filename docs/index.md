# Documentation reading index

[Project context](PROJECT_CONTEXT.md) owns purpose, accepted decisions,
repository orientation and run/build commands. [Task routes](../AGENTS.md)
identify the adopted shared guides. Since the 2026-11-26 site refactor the
site has a home page and the sixteen pages listed below, plus
six Learning and five Repeating pages; each page below has
a canonical record in its topic folder, except Database design, whose record is
Catalog & Data. The sidebar groups them as Learning,
The app, Memory and scheduling, Simulator and training, Studies,
Lessons, Supporting and Direction. The Learning pages, which explain the
accepted Learning design (mostly built since 2026-12-15; records in
`topics/learning-*/`), and the Repeating pages (`topics/repeating-*/`) are not
listed below. Reference
renders supporting records, setup, open work and dated experiment material.

## Reading order

| Order | Group | Page | Canonical record and responsibility |
|---|---|---|---|
| 1 | The app (hidden) | [Learning and Repeating](https://davszi.github.io/Tempo/html/learning-and-repeating.html) | [App & Practice](topics/app-practice/app-practice.md): player journey, screens, board input, identity, saved lessons, HTTP contract and display semantics |
| 2 | The app | [How the app is built](https://davszi.github.io/Tempo/html/system-architecture.html) | [System Architecture](topics/system-architecture/system-architecture.md): components, process/session/transaction boundaries, due-line selection, runtime FSRS and demo |
| 3 | The app | [The catalog](https://davszi.github.io/Tempo/html/opening-catalog.html) | [Catalog & Data](topics/catalog-data/catalog-data.md): the catalog the app reads since 2026-12-23: sizes, lengths, first moves, tree, extended lines and game counts |
| 4 | The app | [How the catalog was made](https://davszi.github.io/Tempo/html/catalog-shaping.html) | [Catalog rebuild](open/catalog-rebuild.md): its source, rules, results, decisions and import tool |
| 5 | The app | [Database design](https://davszi.github.io/Tempo/html/database.html) | [Catalog & Data](topics/catalog-data/catalog-data.md): all catalog, practice and study tables, line identity and IDs, store operations, constraints and migration |
| 6 | Memory and scheduling | [How FSRS models memory](https://davszi.github.io/Tempo/html/fsrs-memory.html) | [FSRS memory](topics/fsrs-memory/fsrs-memory.md): stability, difficulty and recall, grade updates, the review date and the 21 weights, computed from the repository model with the shipped weights |
| 7 | Memory and scheduling | [Per-move recall and line pass chance](https://davszi.github.io/Tempo/html/move-recall.html) | [Move Recall Model](topics/move-recall/move-recall.md) and [Training approaches](topics/move-recall/approaches.md): FSRS recall as one move, the pass chance and its 0.9 scheduling target, the training arms and the accuracy and pass-chance targets compared with the earlier arms |
| 8 | Memory and scheduling | [Grading a review](https://davszi.github.io/Tempo/html/session-grading.html) | [Session Grading](topics/session-grading/session-grading.md): the grading rule for Repeating without hints of 2026-12-09 (one retry per move, mistake limits, time bands, pass chance), the review on the Repeating screen, its rationale, test vectors, implementation targets, open items and validation plan; the first rule of 2026-11-16 and the rule before it as history |
| 9 | Simulator and training | [Synthetic players](https://davszi.github.io/Tempo/html/synthetic-clients.html) | [Synthetic Players](topics/synthetic-clients/record.md): traits, memory models, recall/retry/timing/session generation and separate demo producer |
| 10 | Simulator and training | [Simulated review dataset](https://davszi.github.io/Tempo/html/review-dataset.html) | [Review Dataset](topics/review-dataset/record.md): observable export, grading inputs, the earlier grade rule, hidden-truth boundary and future human calibration |
| 11 | Simulator and training | [Fitting FSRS weights](https://davszi.github.io/Tempo/html/fsrs-training.html) | [FSRS Training](topics/fsrs-training/fsrs-training.md): fitting inputs/objectives, optimizer, evaluation/clock/metric contracts, artifacts, dated results and limits |
| 12 | Studies | [Fitting on multiplicative memory](https://davszi.github.io/Tempo/html/study-multiplicative-memory.html) | Experiment record [2026-11-13-fsrs-synthetic-v2](../ml/experiments/2026-11-13-fsrs-synthetic-v2/2026-11-13-fsrs-synthetic-v2.md) |
| 13 | Studies | [Fitting on FSRS memory](https://davszi.github.io/Tempo/html/study-fsrs-memory.html) | Experiment record [2026-11-14-fsrs-memory](../ml/experiments/2026-11-14-fsrs-memory/2026-11-14-fsrs-memory.md) |
| 14 | Studies | [Line-level or per-move recall](https://davszi.github.io/Tempo/html/study-move-recall.html) | Experiment record [2026-11-16-move-recall](../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md) |
| 15 | Lessons | [What went wrong](https://davszi.github.io/Tempo/html/lessons.html) | [Lessons](topics/lessons/lessons.md): what went wrong in the first three experiments and the records, the four lessons and the rule each failure gives, and the experiments refactor done on 2026-11-26 |
| 16 | Supporting | [Weight-space programming](https://davszi.github.io/Tempo/html/weight-space-programming.html) | [Weight-space programming](topics/weight-space-programming/weight-space-programming.md): concept proposal for discussion, no Tempo implementation |
| 17 | Direction | [What comes next](https://davszi.github.io/Tempo/html/direction.html) | [Direction](topics/direction/direction.md): each open direction with a link to its owning record; owns no status or decision |

## Actual merges and splits

Frontend and the whole-flow record are merged into `app-practice`; there are
no separate frontend or whole-flow topic folders. Architecture links to the
app journey instead of maintaining a second walkthrough. Runtime scheduling
belongs to Architecture; offline fitting belongs to Training.

Catalog decisions and database field mappings are merged into `catalog-data`.
[Historical opening-library provenance](topics/catalog-data/provenance.md)
is supporting evidence in that same topic, with its retired classifier and
dated input identities preserved. A historical preparation path does not
establish a current importer.

Simulator implementation and hidden memory models belong to Synthetic
Players. Training links to that producer and owns fitting/evaluation instead.
Review Data & Grading remains one output contract; its human-calibration
specification is marked future. The decided grading rule has its own topic,
Session Grading, because its implementation spans the simulator, training
and the app; Review Data keeps the export's grading inputs and the earlier
synthetic evidence. The Session Grading record keeps the earlier rules; the
Grading a review page explains only the current one.
Historical study protocols and results remain with their producing
experiments; since 2026-11-26 each of the first three studies has its own study
page, whose record is the experiment's own record, and Training keeps the method. FSRS memory has its
own explanation page and record; Direction gathers open directions without
owning them. The completed retraining plan's durable
requirements are incorporated into Training; its superseded task text remains
available through its pinned Git reference there.

A topic's `index.md` explains its canonical record for people. Full field and
endpoint lookup, source coverage tables, exact provenance and run chronology
stay in linked Reference pages. Source coverage is explicitly scoped source
inspection; a successful HTML build is not a completeness or app-acceptance test.

## Supporting material

- [Product backlog](open/product-backlog.md) owns unfinished acceptance;
  [Open work](open/OPEN.md) routes unresolved questions to their owners.
- [ML setup and reproducibility](development/ml.md) owns package installation,
  CLI commands and configuration/artifact use.
- [Development conventions](development/conventions.md) owns conventions
  that hold across pages, such as the colour meanings of the Learning
  figures.
- [Multiplicative-memory study](../ml/experiments/2026-11-13-fsrs-synthetic-v2/2026-11-13-fsrs-synthetic-v2.md)
  and [FSRS-memory study](../ml/experiments/2026-11-14-fsrs-memory/2026-11-14-fsrs-memory.md)
  retain their separate historical inputs, protocols, results and reproduction.
- [Move recall model](topics/move-recall/move-recall.md) owns the decision
  that FSRS recall means one player move, the 0.9 pass-chance scheduling
  target and the training arms; [training approaches](topics/move-recall/approaches.md)
  describes the accuracy and pass-chance targets. Decided 2026-11-16; the
  simulator, training and evaluation implement it, and so does the app's
  scheduler since 2026-12-07. Explained on the "Per-move recall and line pass chance" page.
- [Capability map](CAPABILITY_MAP.md) identifies supporting tooling.
- [Worklog](worklog.md) records dated changes and verification, including the
  code-to-documentation audit's scope and limits.

## Shared practices

Read the matching guide in the initialized `.docs-kit` submodule:

| Action | Shared guide |
|---|---|
| Code, performance or execution | `rules/engineering/code.md`, `performance.md`, `execution.md` |
| Delivery, handoffs or Git | `rules/engineering/delivery.md`, `handoffs.md`, `git.md` |
| Records and canonical ownership | `rules/records.md`, `rules/documentation.md` |
| Human pages and figures | Focused guides linked from `rules/writing.md` |
| Site build, browser checks and publication | Focused guides linked from `rules/maintenance.md` |

`AGENTS.md` is the rule router. `PROJECT_CONTEXT.md` is the project orientation.
Neither duplicates the shared kit's policy.
