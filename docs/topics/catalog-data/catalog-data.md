# Catalog and data

## Scope and ownership

This topic owns the current opening catalog, its five-table SQLite storage
contract, line identity, family/parent/learnability decisions and startup
migration. [Historical provenance](provenance.md) retains the retired library
classifier, original input identities and game evidence; it is supporting
evidence within this topic, not a separate current subsystem.

[App & Practice](../app-practice/app-practice.md) owns the HTTP/UI contract and
practice lifecycle. [Architecture](../system-architecture/system-architecture.md)
owns runtime coordination; [Synthetic Players](../synthetic-clients/record.md)
owns simulated consumers. Catalog content is shared; per-player repertoire
and practice events remain separate. The catalog the app reads is built by the
import tool `backend/catalog_build.py`: since 2026-12-23 from the whole Lichess
opening list, from 2026-12-08 until then from the catalog before the rebuild,
kept as `backend/catalog_data/source_catalog.sqlite`. The
[catalog rebuild proposal](../../open/catalog-rebuild.md) holds its rules
CR1 to CR16.

## Status

**The catalog of the whole opening list since 2026-12-23.** The owner decided
to switch the app to it ("Switch the app"): 101 families, 2,262 lines, 1,466
of them learnable and 796 headings, and 657 routes of merged lines
([shape](#catalog-shape-since-2026-12-23),
[how it was built and compared](#unfiltered-source-not-adopted-2026-12-23)).
A database with an earlier catalog moves to it when the backend starts, with its
practice data ([decision 9](#9-older-databases-are-upgraded-when-the-backend-starts)).
The page "The catalog" shows this catalog. The page "How the catalog was made" explains
the rebuild of 2026-12-08 as history, shows its rules on this catalog's lines and
has a chapter on the change of source.

**The rebuilt catalog from 2026-12-08 to 2026-12-23.** At the owner's request the
app read the catalog the import tool built from the lines with at least four
White moves: 72 families, 1,962 lines, 1,243 of
them learnable and 719 headings, and 450 routes of merged lines. That database is
kept as `backend/catalog_data/catalog_2026-12-08.sqlite`. The rebuild
cleared the demo database's 2 learned lines and 34 practice events (CR15);
the database before the switch is kept outside the repository by the owner
and, byte for byte, as `backend/catalog_data/source_catalog.sqlite`.
Decisions 6 to 9 below record what changed. Since 2026-12-08 Repeating
plays a line's own moves and its stored case-1 routes in turn
([proposal, section 5](../../open/catalog-rebuild.md#5-proposed-schema-additions)).

Implemented in the backend and frontend Learning flow; see
[implementation](#implementation). The catalog review was recorded on
2026-11-13. Same-family parent links and startup migration were settled with
the user, as recorded in [the worklog](../../worklog.md). The owner confirmed
decision 4 and accepted the changed decisions 6 to 8 later; what still waits is
in [open questions](#open-questions).
The current `ml/tempo_ml/catalog.py` reads this SQLite catalog; historical
opening-building scripts and their CSV workflow are described in
[opening library](provenance.md).

## Decisions

The before/after catalog counts and references to the old schema in this
section describe the 2026-11-13 design review, not the present state of an
arbitrary local database. [Evidence](#evidence) records the original inputs,
hashes and checks. The current mechanisms are listed under
[implementation](#implementation).

### 1. A family belongs to White or Black

`opening_families.family_side` holds only `white` or `black` and is required.
`both` and empty values are removed.

- A family named "Defense" is a Black opening.
- Four Knights Game, the one family labelled `both` in that review (48 lines), becomes
  `white`.
- The backend and terminal demo can practise a line from White, Black or both
  sides. The current browser automatically uses the family side; it exposes
  no session-side selector. Session perspective belongs to
  `practice_events.side`, not to the catalog.
  Practising the other side is a learning aid for knowing the replies; it does
  not change which side a line belongs to.

**Why:** the family side states what the opening is. The Queen's Gambit is a
White opening even when a player drills Black's replies.

### 2. Remove `opening_lines.side_in_games`

A line's side is its family's side. The per-line game-evidence column is
dropped from the schema, the demo database, `Store.add_line` and the catalog
queries.

**Why:** the column is a per-family measurement from
`ml/ml_1000bots/openings/side_evidence.py` (removed 2026-11-14 at `ea3d01d`; pre-removal source at `825e9d8`) copied onto every line of the
family, so it never described individual lines. It only adds a hint that
the other side also plays a family. TEMPO does not need that hint, because the
player chooses the session side. In the demo database, 1,973 of 2,719 lines
already match their family side (48 of them are Four Knights `both`/`both`).
Of the rest, 15 are empty and the others are `both`, except the 6 lines of
Benko Gambit Declined, where games show `white` against the family's `black`.

**Rejected:** keeping the hint per family on `opening_families`. Nothing in the
app reads it.

### 3. Accepted and Declined are variations of their gambit

Every `X Accepted` and `X Declined` family is merged into family `X`. Its lines
keep their `line_id` and full name, change `family_id`, and take the parent's
side. The catalog stays flat: family → lines.

| Merged families | Lines | Parent family | Parent side |
|---|---|---|---|
| Queen's Gambit Accepted, Declined | 46, 188 | Queen's Gambit (created) | white |
| King's Gambit Accepted, Declined | 101, 27 | King's Gambit (created) | white |
| Danish Gambit Accepted | 4 | Danish Gambit (created) | white |
| Blackmar-Diemer Gambit Accepted, Declined | 22, 9 | Blackmar-Diemer Gambit (9 lines) | white |
| Benko Gambit Accepted, Declined | 10, 6 | Benko Gambit (7 lines) | black |
| Latvian Gambit Accepted | 8 | Latvian Gambit (6 lines) | black |
| Blumenfeld Countergambit Accepted | 1 | Blumenfeld Countergambit (3 lines) | black |
| Semi-Slav Defense Accepted | 1 | Semi-Slav Defense (71 lines) | black |

Twelve families are removed and three are created, so 91 families become 82.

**Why:** opening books treat Accepted and Declined as branches of the gambit,
and the side is the gambit's. The Queen's Gambit stays White, although books
call the Declined lines Black's defence. The Benko Gambit stays Black, which
also settles the one disagreement between hand labels and game evidence.

**Rejected:**

- A subfamily table. Subfamilies would carry no data of their own, since side
  comes from the family, and a gambit-only middle level would make gambits the
  only families with one. Other families split just as much (the Sicilian into
  Najdorf, Dragon and others).
- A `variation` column. Line names already carry the Lichess
  "Family: Variation, Subvariation" structure. If grouping inside families is
  needed later, it is added for every family, not only gambits.

### 4. Progress stays per line

`player_lines` keeps one review schedule per (player, line). It does not gain a
side.

**Why:** a line is remembered from its family's side. Drilling the other side
is a learning aid, not a second repertoire item.

**Rejected:** keying `player_lines` on (player, line, side).

**Confirmed on 2026-12-07** by the owner, after the Learning and Repeating
redesign proposed a separate schedule per side: "option B use family side
only". Lines are learned from the family's side only; the redesign drops its
side choice (R24, R25 step 2) and the catalog rebuild trims and merges from
the family's side. Weakness: a player cannot build a repertoire from the
other side, such as White against the Sicilian or the Caro-Kann.

### 5. Lines with the same name are told apart by their moves

The frontend shows each line's distinguishing move next to its name, for
example "Najdorf Variation · 6.Bg5". The database does not change. In the demo
database, 228 names are shared by 751 lines; "Sicilian Defense: Najdorf
Variation" names 5 lines.

**Rejected:** a stored `display_name` unique within a family. The move is the
information a player needs, and it is derived from `moves_uci`.

### 6. `moves_uci` is a line's permanent identity

`moves_uci` is already unique. Any catalog load upserts on it: an existing
line keeps its `line_id` and has its name, ECO code and family updated; a new
line is inserted; a line removed upstream is not deleted while a player has it
in `player_lines`. `Store.add_line` updates an existing line instead of failing
on a duplicate move sequence.

**Why:** `line_id` is what practice history and progress reference. Rebuilding
the catalog by delete and reinsert could reassign IDs and attach progress to
the wrong lines.

**Rejected:** a separate `source_key`. The Lichess source has no line ID and
names are not unique, so the key would be the move sequence again.

When this was decided the repository had no catalog import script; the
[import tool](../../open/catalog-rebuild.md#6-the-import-tool) of 2026-12-08
is the first one.

**Changed on 2026-12-08.** A line's identity is its family and its moves:
`UNIQUE (family_id, moves_uci)` replaces the unique `moves_uci`, because
trimming inside each family gives four pairs of lines in different families
the same moves (owner's decision). The rebuild wrote the catalog afresh once
(CR15); the import tool keeps the source line's `line_id` for every line it
keeps, gives new headings new IDs above the source's, and stores each merged
line's moves in `opening_line_routes` with the line it merged into, so that a
later import can map them back instead of adding them.

**Built on 2026-12-22.** When `Store.add_line` gets a family and moves that
are a stored route and not a line, it returns the line they merged into and
changes nothing. On a copy of the rebuilt catalog, adding the Bayonet Attack's
moves, a stored route to row 3900, returns 3900 and leaves 1,962 rows; before,
it created line 4228. The [rebuild record](../../open/catalog-rebuild.md#38-identity-and-output)
holds the rule (CR15) and its check.

A kept line keeps its ID even when trimming or extension changed its moves,
and a heading row at a branch point takes the ID and name of a stored
heading that ended on the moves leading to it, with the moves up to the
branch point (`build_tree` in `backend/catalog_build.py`). Line 982,
Alekhine Defense, ended on 4.c4 before the rebuild and now stands at 4…Nb6,
where its lines branch. In the rebuilt catalog 1,600 of the 1,962 rows keep
an ID from the catalog before it: all 1,243 learnable lines, 653 of them
with unchanged moves, and 357 headings; the other 362 headings are new.
Source inspection and a read-only query on 2026-12-08, recorded under
[catalog shape after the rebuild](#catalog-shape-after-the-rebuild-2026-12-08).

**Changed on 2026-12-23.** A line that comes from the opening list has its row
in the list as `line_id` (1 to 3865), in every build. A heading that a build names
itself is numbered from 3866 afresh in every build, so such an ID is no identity:
of the 362 of 2026-12-08, 228 mean another position now and 134 are unused.
Practice data therefore follows the family with the name, the moves or the
position, never such an ID ([decision 9](#9-older-databases-are-upgraded-when-the-backend-starts)).
The heading 3900 of the examples above is 3887 now. A line that leaves the
catalog still stays in a database where practice data refers to it.

The page shows the identity on two pairs of the rebuilt catalog. Lines 641
and 642 are both named "London System, with Be2"; they part at White's fifth
move, 5.Be2 against 5.h3 c5 6.Be2. Lines 464 (English Opening, Symmetrical
Variation) and 3260 (Queen's Gambit Declined, Semi-Tarrasch Defense) have the
same nine plies in two families. `rule_figures.py` asserts both.

### 7. Lines form a tree through `parent_line_id`

`opening_lines` gains a nullable `parent_line_id`: the longest other line of
the **same family** whose moves are a prefix of this line's moves. The
backend recomputes it whenever the catalog changes. Families stay flat; the
tree runs inside them.

In the 2026-11-13 demo database, after the merges of decision 3, 1,774 of 2,719 lines
have a parent and 945 are roots.

**Why:** the tree shows how lines branch, so lines with the same name sit at
different points and can be learned in order. Scheduling and progress do not
change. Links stay inside a family so a family's lines never hang under
another family's line.

**Rejected:** linking to the longest prefix anywhere in the catalog. It gives
1,820 lines a parent, 55 of them in another family after the merges, for
example Pterodactyl Defense lines under Modern Defense.

**Rejected for now:** a full move tree that stores each position once (7,843
distinct move prefixes against 32,511 stored moves). It would change the
scheduler and practice logic and is only worth it for per-move learning.

**Changed on 2026-12-08.** The import tool sets `parent_line_id` by position
(CR9): a line hangs under the closest branch point on its route, so lines
that reach one position by different move orders share a parent, and a
heading row stands where lines branch (CR10). The backend no longer
recomputes every parent from move prefixes; `Store.add_line` links only the
line it adds, by prefix, as described under [the schema](#opening_lines-12-fields).

### 8. Only subvariations can be learned

A line can be learned only when no other line has it as `parent_line_id`. The
shorter lines become headings in the tree; their moves are practised as the
start of every subvariation below them. Learnability is derived from the tree
and not stored:

```sql
NOT EXISTS (SELECT 1 FROM opening_lines AS c WHERE c.parent_line_id = o.line_id)
```

- `Store.learning_catalog` and `Store.list_lines` return every line with a
  `learnable` flag, so headings are available for a tree view.
- `PracticeController.start_learning` refuses a heading line, and
  `MLController.initialize_progress` refuses to add one to a repertoire.
- The frontend Learning list shows only learnable lines.
- Reviews cover every line already in `player_lines`, including one that later
  becomes a heading when the catalog gains a longer line. Demo line 982 is such
  a heading and stays reviewable.

In the 2026-11-13 demo database, 1,889 lines can be learned and 830 are headings.
Learnable lines are 7 to 36 plies long, median 11.

**Why:** the derived rule stays correct when the catalog changes, without a
flag to keep in step.

**Rejected:** a stored `is_playable` flag. It is only needed for manual
exceptions and can drift from the tree.

**Trade-off accepted:** a player can no longer learn a short heading line,
such as the Najdorf with 6.Bg5, on its own before its subvariations.

**Changed on 2026-12-08: learnability is stored.** The rebuilt catalog keeps
16 case-3b lines learnable although lines hang below them (owner's decision
on the 18 such lines of the analysis run; the import tool ends with 16),
so "no line below it" no longer decides it. `opening_lines.learnable` holds
1 for a line a player can learn and 0 for a heading; the import tool sets it
and `LEARNABLE` in `backend/store.py` is now `o.learnable = 1`. The
`is_playable` flag rejected above is in effect adopted, for the reason it was
rejected: an exception the tree cannot express. In the rebuilt catalog 1,243
lines can be learned, 16 of them with lines below them, and 719 are
headings; since 2026-12-23 it is 1,466, 17 and 796.

**Added on 2026-12-23.** A batch started before a catalog switch can hold a line
that is a heading afterwards. Finishing the batch still puts it into Repeating
(`initialize_progress(..., studied=True)`), as reviews cover every line a player
holds. Starting to learn such a line stays refused.

### 9. Older databases are upgraded when the backend starts

`Store` rebuilds the two opening tables when it opens a database in an older
layout: the single-table catalog with an `opening_family` column, or the
two-table catalog with `side_in_games` and no `parent_line_id`. It keeps every
line ID and each surviving canonical family's ID, folds Accepted and Declined families into their gambit,
sets each family's side by decisions 1 and 3, and computes `parent_line_id`.
Practice history and progress are untouched. The rebuild runs in one
transaction and rolls back if a reference would break or a family's side
cannot be decided. It replaces the family-split migration added in `0d2dc08`.

Merged Accepted/Declined families do not keep separate IDs; a new canonical
family receives an ID. The older single-table catalog has no family IDs to
preserve. `Store._rebuild_catalog` implements these distinctions.

**Why:** the backend writes practice data into `backend/tempo_demo.sqlite`, so
contributors' local copies differ from the committed one. Upgrading at start-up
keeps their data.

**Rejected:** a one-off script that rewrites only the committed database and a
`Store` that refuses older layouts.

**Added on 2026-12-08.** A catalog in the layout before the rebuild, without
the `learnable` column, is moved to the rebuilt layout when the backend opens
it: every row and line ID is kept, the new `position`, `master_games` and
`online_games` stay empty, `learnable` is set by the rule before the rebuild,
and moves become unique per family. Practice history and progress are kept.
The new table is built under another name and renamed into place, so the
practice tables' references stay on `opening_lines`. This upgrade does not
rebuild the catalog's content: only the committed demo database holds the
rebuilt catalog.

**Added on 2026-12-22.** A catalog without `own_moves_added` and
`original_move_changed` gains both columns with 0 in every row, so it marks no
line as extended. The hosted app then copies the values from the shipped
`backend/tempo_demo.sqlite` at each start (`fill_extensions` in
`backend/hosting.py`), only to a line with the same `line_id` and `moves_uci`
and only where the values differ; every other column and table stays as it is.
A local copy made before this change keeps 0, so its app shows no "Extended"
tag, until the copy is replaced. *Replaced on 2026-12-23:* the switch below gives
every database the whole shipped catalog, and `fill_extensions` is gone.

**Added on 2026-12-23: the catalog itself is switched at start-up.** After the
layout upgrades, and in the same transaction, `adopt` in
`backend/catalog_switch.py` gives the database the catalog of
`backend/catalog_data/catalog.sqlite`. An empty hosted database is filled the same
way. The table `catalog_switches` keeps the SHA-256 of the catalog's rows, so
a later start changes nothing. An error, or a reference that would break, leaves
the database as it was. Every line that practice data refers to is looked up inside its family,
in this order:

1. a line of the opening list with the same ID and the same name or moves;
2. any line with the same moves;
3. the line or heading that a merged line's stored moves lead to
   (`opening_line_routes`), without a last opponent's move;
4. a line, else a heading, that ends on the same position.

A line found by none of these stays in that database as a heading, under the
longest line it extends: its holders can review it, nobody can start it.
From the catalog of 2026-12-08, all 1,243 learnable lines and 718 of the 719
headings are found; the other is Modern Defense, Semi-Averbakh Variation (1.Nf3).

| Data | What the switch does |
|---|---|
| Events, study attempts | All stay and point at the new line. An event stores a move's index, not the move, so when the line's moves differ, `recorded_moves_uci` keeps the moves the index counts in |
| Progress | Moves with its memory, due date and failed reviews. No grade is added and nothing is recalculated |
| Progress on two lines that are one now | The line's own row stays untouched when it has a review, because only those reviews tested the moves it asks. Otherwise the row reviewed last stays, due at the earliest date of all the rows. `moved_from` keeps the rows as they were |
| Batch in study | Teaches the new line's moves; its count of new own moves grows by those the player did not know |
| Finished batch | Points at the new line and keeps the moves it taught |

**What it means for lines 451 and 1235**, the two learnable lines that merged:

- **451 became 429** (English Opening, White). The player's six own moves are the
  same, in the same order. New are 7.O-O at the end, and 3.Nf3 on the board after
  2…Nc6. Every second review plays Black's moves in 451's order, because that order is a
  stored case-1 route.
- **1235 became 1260** (Sicilian Defense, Black). The nine own moves are the same,
  but 4…Nc6 and 5…exd4 change places, and three of the nine come on boards that
  1235 never reached. 1235's order is not played again (it is no case-1 route).

Repeating asks for those moves in the next review without teaching them first.
Whether that is right is [open](#open-questions).

**Why at start-up:** as above, contributors and the hosted app have their own
databases. **Rejected:** trusting IDs (see decision 6); clearing practice data as
on 2026-12-08, when only the demo database existed; calling a moved review "Again"
or resetting its memory, because the player gave no such answer.

*Tests:* `backend/tests/test_catalog_switch.py`. The databases of `7c233d7`,
`ed23d4a`, `5cbe0a6`, `0d2dc08`, `d2e5903`, `2dc24ce` and `ef8ea57` were upgraded
as copies on 2026-12-23: every event (98, 34 or none) and progress row (9, 2 or
none) stayed, with the same content but for the line it points at.

## Schema

## opening_families (3 fields)

| Field | What it stores |
|---|---|
| `family_id` | Unique family ID. Primary key. |
| `name` | Unique family name, such as Sicilian Defense. Accepted and Declined lines belong to their gambit's family, such as Queen's Gambit. |
| `family_side` | Side the family belongs to: `white` or `black`. Required. |

## opening_lines (12 fields)

One row per opening line or heading. Each line contains moves for both colors.

| Field | What it stores |
|---|---|
| `line_id` | Integer primary key. Current upserts and recognized migrations preserve existing line IDs. |
| `family_id` | Reference to `opening_families.family_id`. One family can have many lines. A line's side is its family's side. |
| `parent_line_id` | Reference to `opening_lines.line_id`: the line of the same family this line hangs under in the tree, the closest branch point on its route. The import tool sets it by position ([decision 7](#7-lines-form-a-tree-through-parent_line_id)); `Store.add_line` links an added line by its moves. Empty when there is none. |
| `name` | Full name of the opening line. Several lines can share a name. |
| `eco` | Lichess opening classification code. Multiple lines can share a code. |
| `moves_uci` | Ordered move sequence for White and Black in UCI notation, unique within its family. With the family, the line's permanent identity. |
| `position` | The position after the last move, in FEN without the move counters. Set by the import tool; empty in an upgraded older catalog. |
| `master_games` | Games in the Lichess masters database that reach that position, from the counts the import used. Empty for most headings and in an upgraded older catalog. |
| `online_games` | The same in the Lichess online database, without bullet. |
| `learnable` | 1 for a line a player can learn, 0 for a heading. |
| `own_moves_added` | How many of the player's own moves (the family side's) the rebuild added to a short line (CR13). 0 for a line it did not extend and for every heading. Set by the import tool; Learning shows it as "Extended +N moves". |
| `original_move_changed` | 1 when an extended line no longer starts with its originally stored moves. Exactly one move differs then: the stored last move, the opponent's, which CR4 cut and CR13 replaced with the most-played one. |

A line can be learned only when the catalog marks it `learnable`; `LEARNABLE` in `backend/store.py` holds the condition. Learning a heading is refused, and only learnable lines can join a repertoire. A line already in a player's repertoire stays reviewable if it later becomes a heading.

`Store.add_line` takes moves in UCI; convert PGN first. It inserts a line or, when its family already has the moves, updates that line's name and ECO code and keeps its `line_id`. Moves the family stores as a merged line's route add nothing: it returns the line they merged into. A new family needs a side. The new line hangs under the longest line of its family it extends and takes over the longer lines that extended that line; other parents stay as the import tool set them. The new line is learnable when nothing hangs under it, and its parent becomes a heading. The family side is separate from the side selected for a practice session.

## opening_line_routes (5 fields)

One row per line the rebuild merged into another (CR8). The primary key is `(family_id, moves_uci)`.

| Field | What it stores |
|---|---|
| `family_id` | The merged line's family. |
| `moves_uci` | The merged line's own moves, as stored before the rebuild. |
| `line_id` | The line or heading it merged into. |
| `name`, `eco` | The merged line's name and ECO code, for search and display. |

Repeating reads this table: `review_orders` in `backend/practice_controller.py` plays a line's own moves and its case-1 routes in turn, counted from completed reviews (proposal, sections 5 and 7). `Store.add_line` looks up a family's moves here, so that importing a merged line again returns the line it merged into (CR15, since 2026-12-22). The catalog switch finds the line a merged line became here (decision 9). Search does not read it.

Startup migration is specified under [decision 9](#9-older-databases-are-upgraded-when-the-backend-starts).

## practice_events (13 fields)

One row per suggestion, move attempt, or completed session.

| Field | What it stores |
|---|---|
| `event_id` | Unique event ID. Primary key. |
| `player_id` | Player the event belongs to. |
| `line_id` | Reference to opening_lines.line_id. |
| `session_id` | Groups events from the same session. Can be empty for a suggestion. |
| `event_type` | line_suggested, move_attempted, or session_completed. |
| `mode` | learning or repeating. |
| `side` | Perspective used by the session: white, black, or both. Empty for planner suggestion events. The browser currently selects the family side automatically; the backend/demo also support a chosen side. |
| `occurred_at` | UTC timestamp with microsecond precision, serialized as ISO 8601 text. |
| `move_index` | Zero-based position of the expected move in the full line. Filled for move attempts. |
| `is_correct` | Whether the move attempt matched the expected move. Filled for move attempts. |
| `response_time_ms` | Server monotonic time since the side was selected or the previous attempt completed, rounded to nonnegative milliseconds. Includes request/UI waiting time; filled for move attempts. |
| `fsrs_rating` | Again, Hard, Good, or Easy for a completed Repeating session, including one closed early after a mistake. Empty for Learning completion. |
| `recorded_moves_uci` | The line's moves when the event was recorded, if a catalog switch has given the event a line with other moves; `move_index` counts in these. Empty otherwise. Since 2026-12-23. |

## player_lines (9 fields)

One row per player and opening line. The primary key is (player_id, line_id).

| Field | What it stores |
|---|---|
| `player_id` | Player who owns this progress record. |
| `line_id` | Reference to opening_lines.line_id. |
| `learned_at` | When the player first completed Learning for this line as White, Black, or Both. |
| `last_reviewed_at` | When the player last completed a review of the line or closed one early after a mistake. |
| `next_review_at` | When the line is due for review again. |
| `fsrs_state` | Current FSRS state used to update the review schedule. |
| `fails_in_row` | Failed reviews (Again) in a row (R23). |
| `to_relearn` | 1 while the line is listed under "To relearn" and its reviews pause (R23). |
| `moved_from` | JSON list of the progress rows that a catalog switch moved or joined here, each with its line, that line's moves and its values as they were. Empty otherwise. Since 2026-12-23. |

## catalog_switches (3 fields)

One row per catalog the database was given, the last one current: `switch_id`,
`catalog` (SHA-256 of the catalog's rows) and `switched_at`. Since 2026-12-23.

Three more tables refer to families and lines: `study_batches`,
`study_batch_items` and `study_attempts`, for Learning in batches. Their fields
are described in `PRACTICE_SCHEMA` in `backend/store.py`.

### Declared types and required values

Verified against `CATALOG_SCHEMA` and `PRACTICE_SCHEMA` in `backend/store.py`
at `788e060`; this table retains the exact declared storage types and
nullability that the former catalog DDL specified. Integer primary keys are
SQLite rowid keys and may be generated when omitted. No `AUTOINCREMENT` or
cross-deletion never-reuse promise is declared; the current upsert/migration
operations preserve existing line IDs.

| Column | SQLite type | Required value |
|---|---|---|
| `opening_families.family_id` | `INTEGER` | generated integer primary key |
| `opening_families.name` | `TEXT` | required (NOT NULL) |
| `opening_families.family_side` | `TEXT` | required (NOT NULL) |
| `opening_lines.line_id` | `INTEGER` | generated integer primary key |
| `opening_lines.family_id` | `INTEGER` | required (NOT NULL) |
| `opening_lines.parent_line_id` | `INTEGER` | nullable |
| `opening_lines.name` | `TEXT` | required (NOT NULL) |
| `opening_lines.eco` | `TEXT` | required (NOT NULL) |
| `opening_lines.moves_uci` | `TEXT` | required (NOT NULL) |
| `opening_lines.position` | `TEXT` | nullable |
| `opening_lines.master_games` | `INTEGER` | nullable |
| `opening_lines.online_games` | `INTEGER` | nullable |
| `opening_lines.learnable` | `INTEGER` | required (NOT NULL), default 1, 0 or 1 |
| `opening_lines.own_moves_added` | `INTEGER` | required (NOT NULL), default 0 |
| `opening_lines.original_move_changed` | `INTEGER` | required (NOT NULL), default 0, 0 or 1 |
| `opening_line_routes.family_id` | `INTEGER` | required (NOT NULL) |
| `opening_line_routes.moves_uci` | `TEXT` | required (NOT NULL) |
| `opening_line_routes.line_id` | `INTEGER` | required (NOT NULL) |
| `opening_line_routes.name` | `TEXT` | required (NOT NULL) |
| `opening_line_routes.eco` | `TEXT` | required (NOT NULL) |
| `practice_events.event_id` | `INTEGER` | generated integer primary key |
| `practice_events.player_id` | `TEXT` | required (NOT NULL) |
| `practice_events.line_id` | `INTEGER` | required (NOT NULL) |
| `practice_events.session_id` | `TEXT` | nullable |
| `practice_events.event_type` | `TEXT` | required (NOT NULL) |
| `practice_events.mode` | `TEXT` | required (NOT NULL) |
| `practice_events.side` | `TEXT` | nullable |
| `practice_events.occurred_at` | `TEXT` | required (NOT NULL) |
| `practice_events.move_index` | `INTEGER` | nullable |
| `practice_events.is_correct` | `INTEGER` | nullable |
| `practice_events.response_time_ms` | `INTEGER` | nullable |
| `practice_events.fsrs_rating` | `TEXT` | nullable |
| `practice_events.recorded_moves_uci` | `TEXT` | nullable (since 2026-12-23) |
| `player_lines.player_id` | `TEXT` | required (NOT NULL) |
| `player_lines.line_id` | `INTEGER` | required (NOT NULL) |
| `player_lines.learned_at` | `TEXT` | required (NOT NULL) |
| `player_lines.last_reviewed_at` | `TEXT` | nullable |
| `player_lines.next_review_at` | `TEXT` | required (NOT NULL) |
| `player_lines.fsrs_state` | `TEXT` | required (NOT NULL) |
| `player_lines.fails_in_row` | `INTEGER` | required (NOT NULL), default 0 |
| `player_lines.to_relearn` | `INTEGER` | required (NOT NULL), default 0 |
| `player_lines.moved_from` | `TEXT` | nullable (since 2026-12-23) |
| `catalog_switches.switch_id` | `INTEGER` | generated integer primary key |
| `catalog_switches.catalog` | `TEXT` | required (NOT NULL) |
| `catalog_switches.switched_at` | `TEXT` | required (NOT NULL) |

The composite `player_lines` primary key is `(player_id, line_id)`; both
columns are explicitly required. Named uniqueness, foreign keys and check
constraints are described under Storage operations and constraints.

## Implementation

| Path | What it does |
|---|---|
| `backend/store.py` | The schema; `family_name` and `family_side` hold decisions 1 and 3; `link_parents` computes decision 7 for the oldest layouts and `link_new_line` for an added line; `LEARNABLE` and `is_learnable` hold decision 8; `Store._rebuild_catalog` and `Store._add_rebuild_columns` are decision 9; `add_line` returns the merged-into line for a stored route, else upserts on the family and its moves (decision 6) |
| `backend/catalog_build.py`, `backend/catalog_rules.py`, `backend/catalog_data/` | The import tool, its settings, its inputs (`lichess_openings.tsv`; `source_catalog.sqlite` for the IDs and sides of the families; the counts `masters.json` and `online.json`) and its output, the app's catalog (`catalog.sqlite`, SHA-256 `0225fbbfc4c910aa7cbd374ac51308181af132ffa8aebe8879158f31e7448b23`) |
| `backend/catalog_switch.py` | Moves a database to `catalog.sqlite` when the backend starts (decision 9); `create_backend` in `backend/practice_controller.py` asks for it |
| `backend/catalog_data/catalog_2026-12-08.sqlite` | The app's database from 2026-12-08 to 2026-12-23, SHA-256 `a32c2aede5181abff4a3323af724f2fa3294053c9d8655da70f49fe12209e836`: for the pages that describe it, the tests and a way back |
| `backend/practice_controller.py`, `backend/ml_controller.py` | Refuse heading lines in Learning and in a new repertoire entry |
| `backend/demo.py` | Picks the first learnable line for the terminal demo |
| `backend/tempo_demo.sqlite` | Since 2026-12-23 the rows of `catalog.sqlite` with empty practice tables: 101 families, 2,262 lines (1,466 learnable), 657 routes; SHA-256 `5823f21bc050bb4bb7fdbc93dd1409fe415af889a5db1388cd6d3ebd30b49c18`. From 2026-12-08 until then the rebuilt catalog: 72 families, 1,962 lines (1,243 learnable), 450 routes, no practice data; since 2026-12-22 with the two extension columns; SHA-256 `a32c2aede5181abff4a3323af724f2fa3294053c9d8655da70f49fe12209e836` (`5f24494e…` before them). Until then: upgraded by decision 9, 82 families (43 white, 39 black), 2,719 lines |
| `frontend/src/lib/learning.ts` | `distinguishingMoves` labels same-name lines from the move where they first differ, for example "7…Be6 8.f3" (decision 5) |
| `frontend/src/lib/catalog.ts`, `frontend/src/components/LearnPage.tsx`, `frontend/src/components/FamilyPage.tsx`, `frontend/src/lib/practiceApi.ts` | Group the API catalog into families and show learnable lines with distinguishing moves; related lessons use shared opening plies |

The former `ml/ml_1000bots/openings/` workflow read separate CSV files and kept
`side_in_games` there. That folder was removed on 2026-11-14 and is retrievable
at `825e9d8`; it is not a current implementation path. The package generator's
`ml/tempo_ml/catalog.py` uses `family_side` and, since 2026-12-09, reads only
the learnable lines, as the app's Learning does (1,466 of 2,262 since
2026-12-23; 1,243 of 1,962 before). Before that
it read every database line. Historical
game-evidence sources belong to the [opening library record](provenance.md).
`backend/synthetic_clients.py` reads the new tables unchanged; with
`--one-line-per-family` it now draws from 101 families (72 from 2026-12-08 to
2026-12-23, 91 at first).
`backend/synthetic_reviews.csv` was not regenerated.

## Evidence

Catalog counts before the change were measured on 2026-11-13 with read-only
Python 3.13 `sqlite3` queries against `backend/tempo_demo.sqlite` at commit
`0d2dc08` (sha256
`7b13a2d26a6116fea343bc047afc6b8390f09738d6ea3b7bb8b497ea63421db6`).
A line's parent is found by trying each shorter prefix of its `moves_uci`,
longest first, against the move sequences of its family. Family merges
strip a trailing " Accepted" or " Declined" from the family name. These are
counts over catalog data, not performance measurements.

Implementation checks, 2026-11-13, Python 3.13.5 with fsrs installed from
`backend/requirements.txt`, on copies of each database:

- Start-up upgrade of three layouts: the database at `0d2dc08`, the
  single-table catalog at `5cbe0a6` and the uncleaned single-table catalog at
  `4ef8d43` (3,865 lines). In each, every `line_id` kept its moves, practice
  events and progress rows kept their counts, the foreign-key check was clean, no family named Defense is White, no Accepted or
  Declined family remains, every parent is a same-family prefix, and a second
  start changed nothing.
- `backend/tempo_demo.sqlite` after the upgrade: sha256
  `5eb848f110d5f3634344b854038a4482a16c7d2ecc7da782b01c2b326188eaa0`; all
  79 surviving families kept their IDs, and Queen's Gambit, King's Gambit and
  Danish Gambit were created as families 94, 93 and 92.
- Controller flow: Learning line 1591 (a heading) is refused; line 1598 (Poisoned
  Pawn Accepted) is learned as Both and joins the repertoire; demo line 982, a
  heading already in a repertoire, is still suggested for review.
- `add_line`: re-adding line 1570's moves keeps `line_id` 1570 and updates its
  name; a line extending 1598 gets parent 1598 and makes 1598 a heading; a new
  family without a side is refused; a "Queen's Gambit Accepted" line lands in
  Queen's Gambit.
- HTTP API through `backend.web.Handler`: `/api/catalog` returns 2,719 lines,
  1,889 learnable, with `family_side`, `parent_line_id` and `learnable`;
  `/api/learning` answers 400 for line 1591 and starts line 1598.
- Terminal demo `python -m backend.demo` completes for White, Black and Both.
- Frontend, with Node.js 26.13.1 and npm 11.20.0: `npm ci` reported 0
  vulnerabilities; `npm test` passed 4 tests, including a new one for
  `distinguishingMoves`; `npm run build` passed the TypeScript check and the
  Vite 8.3.8 production build. With the backend and `npm run dev` running, the
  Learning page listed 1,889 lines, a search for "Najdorf Variation" showed 21
  lines with the four English Attack cards labelled "7…Be6 8.f3", "7…Be7 8.f3",
  "7…Be6 8.h3" and "7…Be7 8.h3", and the browser console showed no errors.
  Node.js 26 is newer than the Node 22 line the project context records.

### Read-only seed verification on 2026-11-15
A read-only SQLite query in the documentation environment confirmed 2,719
lines, 82 families (43 White, 39 Black), 1,889 learnable terminal variations,
and a minimum of four White moves. The connection used `mode=ro`; no startup
migration or practice session ran. The source remains `backend/tempo_demo.sqlite`.

Input identity: `5d6b81c:backend/tempo_demo.sqlite`, Git blob
`f955e4d5a141d8ff9d34fa66831a8f57c4d39613`, SHA-256
`5eb848f110d5f3634344b854038a4482a16c7d2ecc7da782b01c2b326188eaa0`.
Reproduce with the documentation interpreter from the project root:

```python
import sqlite3
db = sqlite3.connect('file:backend/tempo_demo.sqlite?mode=ro', uri=True)
lines = db.execute('SELECT moves_uci FROM opening_lines').fetchall()
print(len(lines))
print(db.execute('SELECT COUNT(*) FROM opening_families').fetchone()[0])
print(db.execute('SELECT family_side, COUNT(*) FROM opening_families GROUP BY family_side').fetchall())
print(min((len(row[0].split()) + 1) // 2 for row in lines))
print(db.execute('SELECT COUNT(*) FROM opening_lines o WHERE NOT EXISTS '
                 '(SELECT 1 FROM opening_lines p WHERE p.parent_line_id=o.line_id)').fetchone()[0])
db.close()
```

## Open questions

- No team confirmation is recorded for decisions 2, 3 and 5 or for the side
  labels of decision 1. Settled are decision 4 (the owner, 2026-12-07),
  decisions 6 to 8 as the rebuild changed them (the owner, 2026-12-08, with no
  separate team confirmation asked:
  [catalog rebuild, section 7](../../open/catalog-rebuild.md#7-decisions)) and
  startup migration, decision 9 (the worklog).
  The [opening library open questions](provenance.md#open-questions)
  include confirmation of side labels.
- The catalog rebuild was implemented on 2026-12-08 and changed decisions 6
  to 8; the [catalog rebuild proposal](../../open/catalog-rebuild.md) keeps
  its rules, results and the owner's decisions and lists nothing open.
- Settled on 2026-12-23, after the switch: how holders of 451 and 1235 meet the
  moves they never saw, the order of the default suggestions, the rank of the 27
  openings new to the app and the main lines
  ([catalog rebuild, section 7](../../open/catalog-rebuild.md#7-decisions)). The
  popularity numbers (`frontend/src/data/openingPopularity.json`) still lack those
  27, so they come last under "Most popular".

## Catalog and data overview sources

Three pages explain this topic. Since 2026-12-23, at the owner's request ("a new
split"), they replace the two pages of earlier that day, "The database" and "The
catalog", which had replaced one single page:

- **The catalog** (`opening-catalog.html`, `index.md` here) shows how the catalog
  looks today: openings and lines by side, how lines are counted, the size of
  each opening, line lengths, first moves, the tree with its headings, and extended lines. Its numbers are in
  [sizes, lengths, first moves and games](#sizes-lengths-first-moves-and-games).
- **How the catalog was made** (`catalog-shaping.html`,
  `docs/topics/catalog-shaping/index.md`) explains the way from the Lichess list to
  the present catalog and the reasons; its record is the
  [catalog rebuild](../../open/catalog-rebuild.md).
- **Database design** (`database.html`, `docs/topics/database/index.md`) explains
  the tables, the columns of a line, one learned line as rows, what identifies a line,
  its ID, and how practice moves to a new catalog.

Each page numbers its own figures, and each chapter leads with a diagram that a short
text explains. The page on how the catalog was made has three groups:

- **Where it comes from and why it changed:** the steps from the list to the catalog, the analysis
  findings, then the build
  stages with each of the sixteen rules in one sentence.
- **The sixteen rules, on real lines** (CR15, line IDs, is on the database page): CR1 to CR3 in one chapter, CR7 and
  CR8 in one, CR12 in two, and every other rule in a chapter of its own, each
  with a worked example. The examples are listed in the
  [rebuild record, section 3.9](../../open/catalog-rebuild.md#39-worked-examples-the-page-draws).
- **The result:** every step from the 3,865 named lines to today's 1,466, the 37
  lines dropped by hand, and the Caro-Kann Defense before the rebuild and today.
  The counts of 2026-12-08 are in the rebuild record, section 4, the owner's decisions in
  its section 7, and the analysis scripts in the
  [rebuild analysis](evidence/rebuild-analysis/rebuild-analysis.md).

Settings, constraints, case counts and tested alternatives are in folds. This
record owns catalog rationale, field mappings, storage operations and
migration; the proposal record owns the proposal. `provenance.md` retains the
historical classifier and side evidence inside the same topic. That is retired
tooling, not a current import command. Plans, checks and full evidence remain
in Reference rather than separate main pages.

The data drawings of the three pages and their generated table are written by
`docs/topics/catalog-data/catalog_figures.py` into marked regions of
the three `index.md` files (`<!-- figure-svg: NAME -->` and `<!-- gen-table: NAME -->`). For
the catalog and database pages its input is the app's database, `backend/tempo_demo.sqlite`: it
checks its SHA-256 and its tables, asserts the numbers
listed under [catalog shape since 2026-12-23](#catalog-shape-since-2026-12-23)
and fails when one differs. The pipeline figure counts the opening list and its
regrouping with `list_family` of `backend/catalog_build.py`. The typical counts and the figure of
the restored lines come from
[`comparison.json`](evidence/unfiltered-source/comparison.json). The figure of practice rows, and the "before"
side of the rebuild chapters, read the catalog before the rebuild,
`backend/catalog_data/source_catalog.sqlite`, checked the same way against
[catalog shape and figures](#catalog-shape-and-figures-2026-11-25). For the
rebuild chapters it reads the outputs of the
[rebuild analysis](evidence/rebuild-analysis/rebuild-analysis.md)
(`findings.json`, `rebuild.json`, `classify.json`, `extend.json`,
`trees.json`, `final.csv`), asserts that they agree with each other and with
the seed, and fails when a number it reads does not appear in the prose of the page on how the
catalog was made, folds included. The worked examples of the rules are drawn by
`docs/topics/catalog-data/rule_figures.py`, which `catalog_figures.py` calls
and which is not run on its own. It reads the app's database, the catalog before the rebuild, the counts
files `masters.json` and `online.json` in `backend/catalog_data/` and the
analysis outputs; it takes the case of CR6 from `case()` of the import tool
and the thresholds from `backend/catalog_rules.py`, and it stops when an
example no longer behaves as drawn. The `--check` option of
`catalog_figures.py` compares the three pages with fresh drawings without
writing. Four figures are source-authored HTML and are their own
generators: the build stages, the import tool and the decision board, which follow the rebuild
record, and on the database page the order in which a practised line is looked up (decision 9). Since
2026-12-08 the generator converts moves to the usual notation with the
`chess` package of `backend/requirements.txt`, so it runs in the
application environment. The
schema drawing uses the field mapping retained here; its arrows mean
foreign-key references, with the composite `player_lines` key shown
explicitly.

A read-only SQLite query on 2026-11-15 supplied an earlier tree example, from
the catalog before the rebuild. The input SHA-256 is
`5eb848f110d5f3634344b854038a4482a16c7d2ecc7da782b01c2b326188eaa0`,
the same seed identified above; app source pin is `dab04ac`. The documentation
interpreter executed this query without opening the backend or migrating data:

```python
import sqlite3
con = sqlite3.connect('file:backend/tempo_demo.sqlite?mode=ro', uri=True)
rows = con.execute(
    'SELECT o.line_id, o.parent_line_id, o.name, o.moves_uci, '
    'NOT EXISTS (SELECT 1 FROM opening_lines c '
    'WHERE c.parent_line_id=o.line_id) AS learnable '
    'FROM opening_lines o WHERE o.line_id=2642 OR o.parent_line_id=2642 '
    'ORDER BY o.line_id').fetchall()
print(rows)
con.close()
```

Verified output: 2642, Ruy Lopez: Steinitz Defense, is a root heading. Its four
children are learnable leaves: 2643 Center Gambit, 2644 Nimzowitsch Attack,
2645 Semi-Duras Variation, and 2683 Berlin Defense, Tarrasch Trap. Each shares
2642's prefix `e2e4 e7e5 g1f3 b8c6 f1b5 d7d6 d2d4`. Names do not define
parentage: even the Tarrasch Trap's stored name differs, while its moves have
this same-family prefix. No new chess classification is inferred.

Numeric ledger: 2,719 lines, 82 families and 1,889 learnable leaves reuse the
read-only seed verification above; 830 headings is 2,719 minus 1,889,
already recorded in decision 8. Four tables and their primary/foreign keys
come from database-schema. Example line IDs and the four-child claim come
from the exact query above. These are seed facts, not counts guaranteed for
every user's modified database. No experimental result is changed.

## Catalog shape after the rebuild (2026-12-08)

A read-only query on 2026-12-08 supplied the numbers and rows that the
first group of chapters of the page shows. Input: `backend/tempo_demo.sqlite`
of that time, since 2026-12-23 `backend/catalog_data/catalog_2026-12-08.sqlite`,
SHA-256 `5f24494e93998ae17fccfc4977bbc238ac1842e3a6efdf133a27797cb4a530c2`
until 2026-12-22 and `a32c2aede5181abff4a3323af724f2fa3294053c9d8655da70f49fe12209e836`
since, when two columns were added and no other value changed;
the catalog the import tool built ([implementation](#implementation)); the
worktree was at `69964f8`. The connection used `mode=ro`; no backend code
ran. These are counts over catalog data, not measurements, and they hold for
the committed file, not for a database a player has practised in. Reproduce
with `python docs/topics/catalog-data/catalog_figures.py --check` from the
repository root with the application interpreter; `load_now()` in that file
holds the queries. This reading reruns nothing and changes no earlier
conclusion.

The file holds the five tables of [the schema](#schema) and no account
tables. `opening_families` has 72 rows, `opening_lines` 1,962 and
`opening_line_routes` 450, pointing at 258 rows, 144 of the routes at
headings. `player_lines` and `practice_events` are empty (CR15). The
foreign-key check returns no rows.

| Quantity | Value |
|---|---|
| Lines; families | 1,962; 72 |
| Families and lines by side | White 34 families, 903 lines (571 learnable); Black 38 families, 1,059 lines (672 learnable) |
| Learnable lines; headings | 1,243; 719 |
| Learnable lines with lines below them | 16 |
| Lines with a parent; roots | 1,792; 170 |
| Links from a line to its root | 0 to 15 |
| Learnable length | 9 to 35 plies, median 12; 5 to 18 own moves, median 6 |
| Heading length | 1 to 24 plies, median 8; 19 headings of 1 or 2 plies, such as English Opening: after 1.c4 |
| Lines per family | median 10.5; 15 families have one line; the five largest hold 775 lines (39.5%) |
| Extended lines (added 2026-12-22) | 231 learnable lines in 54 families have `own_moves_added` above 0: 103 lines 1, 42 lines 2, 21 lines 3, 18 lines 4, 13 lines 5, 31 lines 6 and 3 lines 7; 55 of the 231 have `original_move_changed` 1 |
| Positions and counts | every row has a `position`; `master_games` is empty on 702 rows and `online_games` on 707, all of them headings; every learnable line has both |
| IDs | 1,600 rows keep an ID of the catalog before the rebuild: all 1,243 learnable lines, 653 of them with unchanged moves, and 357 headings; 362 headings are new, IDs 3866 to 4227 |
| Names shared by more than one line | 160 names, 493 lines |

Own moves count the family side's moves, as the app does
([App & Practice](../app-practice/app-practice.md)). The ten families the
rebuild dropped are Amar Opening, Barnes Opening, Dresden Opening, Hungarian
Opening, Kádas Opening, Mexican Defense, Nimzo-Larsen Attack, Sodium Attack,
Van't Kruijs Opening and Ware Opening.

Lines per family, largest first: Sicilian Defense 234; Queen's Gambit 186;
Ruy Lopez 130; French Defense 118; Italian Game 107; English Opening 95;
King's Indian Defense 80; Nimzo-Indian Defense 77; Caro-Kann Defense 61;
Queen's Indian Defense 60; King's Gambit 56; Semi-Slav Defense 46; Grünfeld
Defense 38; Queen's Pawn Game 38; Scotch Game 38; Four Knights Game 37; Réti
Opening 34; Slav Defense 34; Alekhine Defense 30; Scandinavian Defense 27;
Blackmar-Diemer Gambit 26; Benoni Defense 25; Tarrasch Defense 25; Dutch
Defense 23; Philidor Defense 23; Pterodactyl Defense 22; Catalan Opening 21;
Modern Defense 21; Neo-Grünfeld Defense 20; Petrov's Defense 19; Vienna Game
19; King's Indian Attack 16; Bishop's Opening 14; Bogo-Indian Defense 14;
Latvian Gambit 12; King's Pawn Game 11; Nimzowitsch Defense 10; Center Game
9; Pirc Defense 8; Ponziani Opening 8; Van Geet Opening 8; Zukertort Opening
8; Benko Gambit 7; Indian Defense 7; Vienna Gambit 7; London System 5;
Polish Opening 5; Richter-Veresov Attack 5; Rubinstein Opening 4; Torre
Attack 4; Old Indian Defense 3; Bird Opening 2; Blumenfeld Countergambit 2;
English Defense 2; St. George Defense 2; Three Knights Opening 2; Trompowsky
Attack 2; and one line each for Amsterdam Attack, Colle System, Danish
Gambit, Elephant Gambit, Englund Gambit, Formation, Grob Opening, King's
Pawn Opening, Lion Defense, Marienbad System, Mikenas Defense, Owen Defense,
Pseudo Queen's Indian Defense, Robatsch Defense and Zaire Defense.

### The drawn tree after the rebuild: line 982

Line 982, Alekhine Defense, is a heading of the Black family Alekhine
Defense (30 lines, 20 learnable) at 1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.c4 Nb6
(8 plies), under the new heading 3868 "after 3…d6". Its subtree holds 15
rows: 5 headings and 10 learnable lines. Move notation is converted from the
stored UCI moves with the `chess` package, 1.11.2.

| Line | Name after "Alekhine Defense: " | Parent | Plies | Kind | Moves added to the parent | Master games | Online games |
|---|---|---|---:|---|---|---:|---:|
| 982 | (Alekhine Defense) | 3868 | 8 | heading | 4.c4 Nb6 | | |
| 984 | Exchange Variation | 982 | 12 | heading | 5.exd6 cxd6 6.Nc3 g6 | | |
| 986 | Exchange Variation, Voronezh Variation | 984 | 16 | learnable | 7.Be3 Bg7 8.Rc1 O-O | 979 | 125,010 |
| 985 | Exchange Variation, Karpov Variation | 984 | 20 | learnable | 7.h3 Bg7 8.Nf3 O-O 9.Be2 Nc6 10.O-O Bf5 | 334 | 25,808 |
| 987 | Four Pawns Attack | 982 | 9 | heading | 5.f4 | | |
| 994 | Four Pawns Attack, Trifunovic Variation | 987 | 10 | learnable | 5…Bf5 | 213 | 236,267 |
| 3869 | after 6.fxe5 | 987 | 11 | heading (new) | 5…dxe5 6.fxe5 | | |
| 3870 | Four Pawns Attack | 3869 | 12 | heading (new) | 6…Nc6 | | |
| 993 | Four Pawns Attack, Tartakower Variation | 3870 | 22 | learnable | 7.Be3 Bf5 8.Nc3 e6 9.Nf3 Qd7 10.Be2 O-O-O 11.O-O Be7 | 4 | 1,911 |
| 990 | Four Pawns Attack, Ilyin-Zhenevsky Variation | 3870 | 16 | learnable | 7.Nf3 Bg4 8.e6 fxe6 | 3 | 1,713 |
| 991 | Four Pawns Attack, Korchnoi Variation | 3869 | 20 | learnable | 6…Bf5 7.Nc3 e6 8.Nf3 Be7 9.Be2 O-O 10.O-O f6 | 7 | 936 |
| 988 | Four Pawns Attack, Cambridge Gambit | 987 | 10 | learnable | 5…g5 | 17 | 48,155 |
| 989 | Four Pawns Attack, Fianchetto Variation | 987 | 10 | learnable | 5…g6 | 184 | 318,278 |
| 996 | Modern Variation, Alekhine Gambit | 982 | 10 | learnable | 5.Nf3 Bg4 | 108 | 442,429 |
| 1008 | Modern Variation, Vitolins Attack | 982 | 10 | learnable | 1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.Nf3 Bg4 5.c4 Nb6 | 108 | 442,429 |

Line 1008 reaches the position of line 996 by another move order, in which
White's fourth move parts the routes (case 3b of CR6), so both stay
learnable; the tree hangs it under 982 by position and it keeps its own
moves. Before the rebuild, the Ilyin-Zhenevsky, Korchnoi and Main Line
lines hung directly under Four Pawns Attack; now the new headings 3869 and
3870 stand where they branch. Line 995, Hunt Variation (`… c2c4 d5b6 c4c5`),
ended on White's 5.c5; trimmed, it ends where 982 stands, so it merged into
982 and its moves, name and ECO code B03 are a row of `opening_line_routes`
pointing at 982. The family's other routes are the Two Pawns Attack, Tate
Variation and the Steiner Variation (to 959), the Balogh Variation (to 3868)
and the Modern Variation, Panov Variation (to 1008).

### Session sides on line 996

Line 996, Alekhine Defense: Modern Variation, Alekhine Gambit, is 1.e4 Nf6
2.e5 Nd5 3.d4 d6 4.c4 Nb6 5.Nf3 Bg4 (10 plies). By the side rules of
[session sides on line 995](#session-sides-on-line-995), the player makes
Black's 5 moves in a Black session, White's 5 in a White session and all 10
in a Both session; the app plays the rest. It ends on Black's move, as every
learnable line of a Black family does after CR4.

## Catalog shape since 2026-12-23

A read-only query (`mode=ro`) of `backend/tempo_demo.sqlite` on 2026-12-23,
SHA-256 `5823f21bc050bb4bb7fdbc93dd1409fe415af889a5db1388cd6d3ebd30b49c18`. These
are counts over catalog data and hold for the committed file.

| Quantity | Value |
|---|---|
| Lines; families | 2,262; 101 |
| Families and lines by side | White 47 families, 1,028 lines (668 learnable); Black 54 families, 1,234 lines (798 learnable) |
| Learnable lines; headings | 1,466; 796 |
| Learnable lines with lines below them | 17 |
| Lines with a parent; roots | 2,030; 232 |
| Links from a line to its root | 0 to 15 |
| Learnable length | 9 to 35 plies, median 12; 5 to 18 own moves, median 6 |
| Heading length | 1 to 24 plies, median 8; 32 headings of 1 or 2 plies |
| Lines per family | median 5; 34 families have one line; the five largest hold 823 lines (36.4%) |
| Extended lines | 455 learnable lines in 88 families: 103 lines gained 1 own move, 138 gained 2, 65 gained 3, 51 gained 4, 33 gained 5, 38 gained 6, 17 gained 7, 9 gained 8 and 1 gained 9; 61 of the 455 have `original_move_changed` 1 |
| Positions and counts | every row has a `position`; `master_games` is empty on 757 rows and `online_games` on 769, all of them headings |
| Routes | 657, pointing at 352 rows; 251 of the routes at headings |
| IDs | 2,034 rows have the ID of their line in the opening list; 228 headings are named by the build, IDs 3866 to 4093 |
| Names shared by more than one line | 182 names, 556 lines |
| Learnable lines by own moves | 5: 485, 6: 304, 7: 234, 8: 153, 9: 114, 10: 113, 11: 27, 12: 16, 13: 14, 14: 5, 18: 1 |
| Learnable lines with more than one move order in Repeating | 37: 34 with two and 3 with three (`review_orders`; 33 on 2026-12-08) |
| Merged lines without a route | 86 (43 on 2026-12-08) |

The file holds the three catalog tables, `catalog_switches` with one row, and the
five practice and study tables, all empty. It has no account tables.

The largest families are the Sicilian Defense with 262 lines, Queen's Gambit 191,
French Defense 133, Ruy Lopez 130, Italian Game 107, English Opening 102, King's
Indian Defense 80 and Nimzo-Indian Defense 77. The Caro-Kann Defense has 74 lines,
47 of them learnable: the 39 of the rebuild and 1092, 1122, 1132, 1133, 1136, 1168,
1170 and 1171. The Alekhine Defense has 38, 25 of them learnable: the 20 of the
rebuild and 962, 966, 969, 974 and 997. The Scotch Game keeps its 38 lines, 25 of
them learnable.

**The drawn tree and the session sides.** The tree of
[line 982](#the-drawn-tree-after-the-rebuild-line-982) has the same 15 rows, moves
and counts as on 2026-12-08. Only heading numbers differ: "after 6.fxe5" is 3867
(was 3869), "Four Pawns Attack" with 6…Nc6 is 3868 (was 3870), and 982 hangs under
the named line 981 (was the generated heading 3868).
[Line 996](#session-sides-on-line-996) is unchanged.

### Sizes, lengths, first moves and games

What the page [The catalog](index.md) draws, from the same query; the game counts are only here,
because the owner had their chapter removed on 2026-12-23. All counts are over the
1,466 learnable lines unless the row says otherwise; `EXPECT_LOOK` in
`catalog_figures.py` asserts the main ones.

| Quantity | Value |
|---|---|
| Own moves, White openings (668 lines) | 5: 236, 6: 137, 7: 95, 8: 62, 9: 52, 10: 45, 11: 18, 12: 9, 13: 9, 14: 4, 18: 1; median 6 |
| Own moves, Black openings (798 lines) | 5: 249, 6: 167, 7: 139, 8: 91, 9: 62, 10: 68, 11: 9, 12: 7, 13: 5, 14: 1; median 6 |
| Own moves, all | mean 6.8; 789 lines have 5 or 6, 1,176 have 5 to 8, 63 have more than 10; the longest is 2817, Ruy Lopez: Marshall Attack, Main Line, Spassky Variation, with 18 |
| Median own moves by opening, 15 lines or more | 8: Benoni, Neo-Grünfeld, Semi-Slav and Tarrasch Defenses; 5: Alekhine, Indian, Modern, Nimzowitsch and Scandinavian Defenses and Zukertort Opening |
| Lines per opening | median 4; 34 openings have one, 48 have three or fewer, 41 have 10 or more |
| Largest openings | Sicilian Defense 165, Queen's Gambit 117, French Defense 87, Ruy Lopez 86, Italian Game 65, English Opening 61, King's Indian Defense 51, Nimzo-Indian Defense 49, Caro-Kann Defense 47, King's Gambit 42: 770 in these ten, 520 in the first five |
| White's first move | 1.e4 758, 1.d4 553 (together 1,311, 89%), 1.c4 74, 1.Nf3 44, ten others 37 (1.b4 11, 1.Nc3 10) |
| Black's reply to 1.e4 | e5 355, c5 169, e6 88, c6 47, others 99 |
| Black's reply to 1.d4 | Nf6 313, d5 183, others 57 |
| Rows above a learnable line in the tree | 0 for 121 lines, median 3, at most 15 |
| Rows directly below a heading | two for 550 of the 796 headings |
| Extended lines | 455, of them 241 by 1 or 2 own moves; 1,011 lines gained none |
| Master games at the last position | median 100.5; none for 130 lines; 1 to 9: 167, 10 to 99: 434, 100 to 999: 510, 1,000 to 9,999: 218, 10,000 or more: 7 |
| Online games at the last position, without bullet | median 22,527.5; 1 to 9: 6, 10 to 99: 16, 100 to 999: 101, 1,000 to 9,999: 387, 10,000 to 99,999: 595, 100,000 or more: 361; 956 lines have 10,000 or more |
| All games in each database (the explorer's count at the starting position) | 2,997,412 master games, 5,247,579,605 online games: 1,751 times as many |
| Share of all master games that reach the last position | median 1 in 29,825; 1 in 1,000 or more often: 63 lines, to 1 in 10,000: 455, to 1 in 100,000: 475, to 1 in a million: 275, rarer or never: 198 |
| Share of all online games that reach the last position | median 1 in 232,941; the same five groups: 2, 83, 399, 618, 364 |
| Lines with a larger share among masters than online | 1,106; the other 360 have a larger share online |

## Unfiltered source, adopted on 2026-12-23 {#unfiltered-source-not-adopted-2026-12-23}

At the owner's request the import tool was run on the whole Lichess opening
list instead of the lines with at least four White moves, with the grouping and
the rebuild rules unchanged, and then without 37 lines the owner dropped by hand.
**The app reads the result since 2026-12-23.** The owner decided it on that day,
after reading the new learnable lines: "Switch the app". In this section "today"
is the catalog of 2026-12-08, and "the candidate" is the one the app has now.

| Step | Catalog of 2026-12-08: lines; families | Whole list: lines; families |
|---|---|---|
| Opening list | 3,865; 140 | 3,865; 140 |
| After the length filter | 2,719; 91 | no filter |
| After the grouping | 2,719; 82 | 3,865; 125 |
| Lines no longer line starts from | 1,889 | 2,531 |
| After trim and merge (CR4 to CR8) | 1,406 | 1,812 |
| By the rules alone | 1,962; 72 (1,243 learnable) | 2,311; 104 (1,503 learnable) |
| **After the owner's 37 drops** | **1,962; 72** | **2,262; 101** |
| Learnable; headings | 1,243; 719 | 1,466; 796 |
| Learnable in White and in Black families | 571; 672 | 668; 798 |
| Extended lines (CR13) | 231 | 455 |
| Stored routes (CR8) | 450 | 657 |

**Every step of the present build**, which the page
[How the catalog was made](../catalog-shaping/index.md#results) draws. The counts are those of
`candidate.build` in `comparison.json`; the numbers kept and grown at CR12 come from
the import tool's own stages, which `build_steps` in `catalog_figures.py` runs in memory:

| Step | Lines | Left |
|---|---:|---:|
| Named lines in the list | | 3,865 |
| Only the start of a longer line; some become headings | −1,334 | 2,531 |
| Merged at trim and merge (CR4 to CR8) | −719 | 1,812 |
| Not played enough (CR12): 96 with 5 own moves or more, 51 shorter | −147 | 1,665 |
| Joke names (CR12) | −37 | 1,628 |
| Cannot reach 5 own moves (CR13) | −101 | 1,527 |
| Dropped by the owner | −37 | 1,490 |
| Merged after growing (CR14): 20 reached another line, 4 were covered by a grown one | −24 | 1,466 |

CR12 keeps 1,015 of the 1,812 lines as they are and lets 613 short ones grow. The Caro-Kann Defense
has 47 learnable lines and 27 headings; 23 of the 47 were extended.

**What the rules find in the whole list.** [`findings.py`](evidence/unfiltered-source/findings.py)
repeats the counts of the [rebuild record, section 2](../../open/catalog-rebuild.md#2-what-the-analysis-found),
on the whole list and writes [`findings.json`](evidence/unfiltered-source/findings.json). It first
reproduces the recorded counts on the list of 2026-12-08 and stops if one differs. A leaf is a line that no
longer line of its family continues.

| Count | List of 2026-12-08 | Whole list |
|---|---:|---:|
| Leaves | 1,889 | 2,531 |
| Leaves ending on the opponent's move (White; Black families) | 953 (439; 514) | 1,274 (645; 629) |
| Leaves adding no own move after their split | 511 | 768 |
| Leaves with 4 own moves or fewer | 478 | 1,120 (69, 260, 423 and 368 with 1, 2, 3 and 4) |
| Median own moves of a leaf | 6 | 5 |
| Lines whose end another move order reaches; leaves among them | 228; 79 | 272; 90 |
| Of those lines, with the other route in their own family | 208 | 224 |
| Lines by case 1, 2, 3a, 3b; leaves | 52, 46, 43, 87; 15, 17, 17, 30 | 74, 62, 48, 88; 19, 23, 18, 30 |
| Merged by the tool: same moves, case 1, 2, 3a | 409, 28, 25, 21 | 639, 29, 30, 21 |
| Lines grown before the last merges; had lost a last move; grew with another | 238; 99; 57 | 475; 127; 66, without the 37 the owner dropped |

**Rebuild it**, from the repository root; no token is needed:

```
python -m backend.catalog_build --out new_catalog.sqlite
```

The result is kept as `backend/catalog_data/catalog.sqlite`. Two builds gave the same bytes, SHA-256
`0225fbbfc4c910aa7cbd374ac51308181af132ffa8aebe8879158f31e7448b23` with Python
3.14.0, SQLite 3.50.4 and chess 1.11.2; the bytes can differ with another
SQLite, the SQL text (`iterdump` joined by newlines, SHA-256
`7213af8a06d249cd755e5a6eba71444243941ceec00c3ec105c1df01864bd08e`) less so.

**Inputs.** The list is `backend/catalog_data/lichess_openings.tsv`
([provenance](provenance.md#source), restored from `825e9d8`). 2,642 master and
1,356 online counts were fetched from the Lichess explorer on 2026-12-23, the
online ones with the owner's token. Since the adoption they are in the tool's two
count files, `masters.json` and `online.json`, which also hold every earlier count
unchanged; the smaller files are in Git at `06038ee`. **Limit:** the online counts of the restored lines are about
two weeks newer than the others; the position after 1.e4 c6 had 224,161,885
games then and 227,348,669 on 2026-12-23, 1.4% more.

**Identity.** A line's ID is its row in the list, which is how the existing
lines got theirs, so the 1,146 restored lines take the unused IDs below 3866.
Every existing line and family keeps its ID, name and side; the 43 new families
get IDs 95 to 137 in name order. Headings the build names itself are numbered
from 3866 in every build: 228 of today's 362 numbers mean another position in
the candidate, so an ID from 3866 up is no identity across builds.

**The catalog of 2026-12-08 again.**
`python -m backend.catalog_build --source backend/catalog_data/source_catalog.sqlite --out earlier.sqlite`
gives its families, routes and lines, except that the newer counts fill empty
counts on six headings (1078, 4049, 4050, 4060, 4073 and 4074; checked on
2026-12-23). `catalog_2026-12-08.sqlite` keeps it exactly. **To go back**, put that
file in the place of `backend/catalog_data/catalog.sqlite`, restore
`backend/opening_walk.json` and `backend/tempo_demo.sqlite` from `06038ee`, and
start the app: databases move back by decision 9, with their practice data. A
player's lines that the earlier catalog lacks then stay with that player as headings.

**Sides.** 21 of the new families are named "Defense" and are Black by decision
1. The other 22 take the hand label of the historical classifier, listed as
`RESTORED_FAMILY_SIDES` in `backend/catalog_rules.py`: 18 White, and Duras
Gambit, Lasker Simul Special, Queen's Indian Accelerated and Slav Indian Black.
No new family is labelled `both`. No game evidence points to the other side; it
says `both` for East Indian Defense, Horwitz Defense, King's Knight Opening,
Lasker Simul Special, Wade Defense and Yusupov-Rubinstein System. Only Accepted
and Declined families are folded (new to the grouping: Center Game Accepted,
Danish Gambit Declined, Englund Gambit Declined), so near names such as Queen's
Indian Accelerated and Queen's Indian Defense stay apart.

**The owner accepted these sides on 2026-12-23** with the decision to switch: told
that it accepts them, four less certain ones included, the owner asked for no
change. The four are East Indian Defense and Wade Defense (Black), and King's
Knight Opening and Yusupov-Rubinstein System (White). Weakness: the game evidence
for these four says `both`, so a player of the other side is not offered them.

**Dropped by the owner (2026-12-23).** After reading the 262 new learnable lines
that the rules give, the owner chose to drop those that no longer play the move
they are named after: "Drop those 37". A line is one of them when CR4 cut its
last stored move, the opponent's, CR13 grew it along another, and the same move
does not come later. Zukertort Opening, Wade Defense, stored as 1.Nf3 d6 2.e4
Bg4, had grown with 2…Nf6. Six more restored lines changed that move but play it
later, and stay: 296, 545, 771, 1203, 2914 and 2952. It is a list, not a rule:
today's 55 lines with a changed last move stay too, because the owner decided
only about these. `OWNER_DROPPED_LINES` in `backend/catalog_rules.py` holds each
ID with the name and stored moves the owner saw, and the build stops when a
listed line differs. The drop comes after growth and before CR14, so a dropped
line absorbs no other. Its effect on the rest of the candidate:

- Hungarian Opening, Kangaroo Defense and Polish Defense lose their only
  learnable line and leave: 104 families become 101.
- 12 headings go, because fewer lines branch there: five named by the list (179,
  540, 768, 1822, 1830) and seven generated. No row is added.
- No other line changes its moves, name or learnability; 12 learnable lines and 8
  headings hang under another position.
- Lines 117, 510, 597 and 1825 had merged into 113, 507, 587 and 1836 at trim and
  merge. They go with them, and their four routes too.
- **Weakness:** the list names lines, so it has to be reviewed again when the
  counts or the rules change how lines grow.

**The comparison** is made by
[`compare.py`](evidence/unfiltered-source/compare.py) from tracked files and
kept, line by line, in [`comparison.json`](evidence/unfiltered-source/comparison.json).

| Fate of the 1,146 restored lines | Lines |
|---|---:|
| Learnable, all of them extended (127 Black, 98 White; 192 in families of the earlier source) | 225 |
| Heading | 211 |
| Starts a longer line, but no row stands there | 293 |
| Merged at trim and merge into a line that stays | 187 |
| Merged at trim and merge into a line dropped later | 49 |
| Merged after growth into a line that stays | 12 |
| Dropped: short and not played enough (CR12) | 29 |
| Dropped: joke name (CR12) | 9 |
| Dropped: cannot reach 5 own moves (CR13) | 94 |
| Dropped by the owner | 37 |

- **Families.** 27 of the 43 new families get a learnable line; Barnes Opening and
  Nimzo-Larsen Attack, dropped today, return; none vanishes.
- **Two learnable lines disappear.** 451 (English Opening, King's English
  Variation, Four Knights Variation, Fianchetto Line, with Bc5) merges into
  restored line 429, which plays its moves in another order and goes on.
  1235 (Sicilian Defense, Morphy Gambit, Andreaschek Gambit) merges into
  restored line 1260, which reaches the same final position. Progress on them
  moves to those lines ([decision 9](#9-older-databases-are-upgraded-when-the-backend-starts)).
  No learnable line becomes a heading. `backend/opening_walk.json`, the walk order,
  was made again for the new catalog.
- **The other 1,241 learnable lines** keep their moves, name and side; 24 hang
  under another position. Of the 357 headings named by the list, 1269 goes, 3110
  shows another move order and 6 more hang under another position.
- **Of the 362 headings the build named itself,** 159 become named lines of the
  list, 202 stay generated and one (Modern Defense, Semi-Averbakh Variation)
  goes.
- **Two families, one position.** 18 final positions are learnable in two
  families; 4 are today.

**Regrouping.** The list names 140 families. 15 Accepted and Declined families join
their gambit and none is created, which leaves 125; the build then leaves 24 of
them without a learnable line, so 101 stay.

**Typical counts of this build,** by own moves, master and online games: 1: 22.5 and
1,750,327.5; 2: 15 and 297,511; 3: 16.5 and 229,524; 4: 71 and 106,796; 5: 124 and
74,197; 6: 195 and 46,821; 7: 283.5 and 24,590.5; 8: 191 and 17,743.5; 9: 81 and
6,777; 10: 80 and 5,091; 11: 45.5 and 4,250.5; 12 or more: 31 and 760.

**CR12's bar at 3 own moves.** 239 restored lines join the 35 there, so the
typical counts fall from 177 to 16.5 master and from 433,893 to 229,524 online
games. 5% of 16.5 is under one, so one master game passes. From 4 own moves up
nothing changes. Built again with today's two values held at 3 own moves, the
catalog has 1,455 learnable lines instead of 1,466. The 11 that need the lower
bar are all restored lines: 131 passes CR12 only with it, and 86, 115, 155, 172,
191, 195, 493, 653, 882 and 1357 pass either way but reach 5 own moves only
with it, because CR13's online bar uses the same typical count. 17 more lines
pass CR12 only with it and are dropped at CR13.

**Checks.** With the old filter switched back on, the step gives exactly the
lines, families and parents of `source_catalog.sqlite`, and the build then gives
the three catalog tables of `backend/tempo_demo.sqlite` at `06038ee`. The app database
before the filter (`4ef8d43:demo/tempo_demo.sqlite`, 3,865 lines), upgraded by
`Store`, gives the same lines, IDs, family names and sides as the new step. In
the candidate, every move is legal, every stored position is the one its moves
reach, every learnable line ends on an own move with at least 5, every parent
is a row of the same family without a cycle, every heading has a line below and
every route points at a row. Two pairs of learnable lines share a final position
inside one family, 996 with 1008 and 3285 with 3300: case 3b of CR6, the same
two as today. These are counts over catalog data at base commit `3f44a63`.

## Catalog shape and figures (2026-11-25)

These numbers describe the catalog before the rebuild, which
`backend/catalog_data/source_catalog.sqlite` keeps byte for byte (the same
SHA-256 as below).

A read-only query on 2026-11-25 supplied the numbers and rows that the page's
drawings show. Input: `backend/tempo_demo.sqlite`, SHA-256
`5eb848f110d5f3634344b854038a4482a16c7d2ecc7da782b01c2b326188eaa0`, the same
seed as the [read-only seed verification](#read-only-seed-verification-on-2026-11-15);
the worktree was at `54c6d0c`. The connection used `mode=ro`; no backend code
ran. These are counts over catalog data, not measurements, and they hold for
the committed seed, not for a locally modified database. Reproduce with
`python docs/topics/catalog-data/catalog_figures.py --check` from the
repository root with the documentation interpreter; `load()` in that file
holds the queries.

The file holds only the four tables of [the schema](#schema): no account
tables, 2 `player_lines` rows (one demo player, lines 982 and 983) and 34
`practice_events` rows.

| Quantity | Value |
|---|---|
| Lines; families | 2,719; 82 |
| Families and lines by side | White 43 families, 1,279 lines; Black 39 families, 1,440 lines |
| Lines with a parent; roots | 1,774; 945 |
| Leaves; headings | 1,889; 830 |
| Links from a line to its root | 0: 945, 1: 504, 2: 467, 3: 334, 4: 191, 5: 129, 6: 73, 7: 40, 8: 22, 9: 12, 10: 2 lines |
| Leaf length in plies | 7 to 36, median 11; 1,395 of 1,889 leaves are 7 to 14 plies |
| Heading length in plies | 7 to 28, median 10 |
| Lines per family | median 10; 17 families have one line; the five largest hold 1,082 lines (39.8%) |
| Stored moves; distinct move prefixes | 32,511; 7,843 |
| Names shared by more than one line | 228 names, 751 lines; "Sicilian Defense: Najdorf Variation" names 5 |
| Longest prefix anywhere in the catalog | 1,820 lines would have a parent, 55 of them in another family |

The last three rows repeat the 2026-11-13 counts of decisions 5 and 7 on the
current seed; they are unchanged.

Leaves by length in plies (plies: leaves): 7: 196, 8: 194, 9: 188, 10: 195,
11: 176, 12: 176, 13: 128, 14: 142, 15: 90, 16: 71, 17: 89, 18: 54, 19: 51,
20: 42, 21: 30, 22: 19, 23: 10, 24: 10, 25: 9, 26: 9, 27: 6, 28: 2, 29: 1,
36: 1. Headings by length: 7: 114, 8: 114, 9: 119, 10: 83, 11: 83, 12: 69,
13: 65, 14: 48, 15: 32, 16: 33, 17: 23, 18: 13, 19: 14, 20: 8, 21: 2, 22: 4,
23: 2, 24: 2, 25: 1, 28: 1. The app counts a line in the player's own moves
([App & Practice](../app-practice/app-practice.md)): an 11-ply line is six
moves for White and five for Black.

Lines per family, largest first: Sicilian Defense 293; Queen's Gambit 234;
Ruy Lopez 216; Italian Game 179; French Defense 160; King's Gambit 128; King's
Indian Defense 116; Nimzo-Indian Defense 103; English Opening 101; Caro-Kann
Defense 72; Queen's Indian Defense 72; Semi-Slav Defense 72; Grünfeld Defense
58; Scotch Game 50; Four Knights Game 48; Slav Defense 45; Benoni Defense 41;
Blackmar-Diemer Gambit 40; Petrov's Defense 40; Dutch Defense 38; Alekhine
Defense 36; Queen's Pawn Game 35; Philidor Defense 34; Pterodactyl Defense 33;
Réti Opening 31; Catalan Opening 29; Scandinavian Defense 27; Tarrasch Defense
26; Benko Gambit 23; Pirc Defense 23; Neo-Grünfeld Defense 22; Vienna Game 22;
Bishop's Opening 21; Modern Defense 21; Bogo-Indian Defense 20; King's Indian
Attack 14; Latvian Gambit 14; Vienna Gambit 14; Indian Defense 11; Ponziani
Opening 11; Center Game 10; Nimzowitsch Defense 10; Zukertort Opening 10;
King's Pawn Game 9; Van Geet Opening 8; Bird Opening 7; London System 7; Old
Indian Defense 6; Rubinstein Opening 6; Grob Opening 5; Hungarian Opening 5;
Richter-Veresov Attack 5; Blumenfeld Countergambit 4; Danish Gambit 4; English
Defense 4; Lion Defense 4; Polish Opening 4; Trompowsky Attack 4; Colle System
3; Torre Attack 3; Van't Kruijs Opening 3; Formation 2; Marienbad System 2; St.
George Defense 2; Three Knights Opening 2; and one line each for Amar Opening,
Amsterdam Attack, Barnes Opening, Dresden Opening, Elephant Gambit, Englund
Gambit, King's Pawn Opening, Kádas Opening, Mexican Defense, Mikenas Defense,
Nimzo-Larsen Attack, Owen Defense, Pseudo Queen's Indian Defense, Robatsch
Defense, Sodium Attack, Ware Opening and Zaire Defense.

### The drawn tree: Alekhine Defense, line 982

Line 982, Alekhine Defense (`e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 c2c4`), is a root
of the Black family Alekhine Defense (36 lines). Its subtree holds 14 lines:
4 headings and 10 leaves. Move notation was converted from the stored UCI
moves with chess.js 1.4.0, the frontend's dependency; the generator checks that
each line still has the stored moves and one SAN move per ply.

| Line | Name after "Alekhine Defense: " | Parent | Plies | Kind | Moves added to the parent |
|---|---|---|---:|---|---|
| 982 | (Alekhine Defense) | none | 7 | heading | 1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.c4 |
| 995 | Hunt Variation | 982 | 9 | leaf | 4…Nb6 5.c5 |
| 984 | Exchange Variation | 982 | 9 | heading | 4…Nb6 5.exd6 |
| 986 | Exchange Variation, Voronezh Variation | 984 | 17 | leaf | 5…cxd6 6.Nc3 g6 7.Be3 Bg7 8.Rc1 O-O 9.b3 |
| 985 | Exchange Variation, Karpov Variation | 984 | 21 | leaf | 5…cxd6 6.Nc3 g6 7.h3 Bg7 8.Nf3 O-O 9.Be2 Nc6 10.O-O Bf5 11.Bf4 |
| 987 | Four Pawns Attack | 982 | 9 | heading | 4…Nb6 5.f4 |
| 994 | Four Pawns Attack, Trifunovic Variation | 987 | 10 | leaf | 5…Bf5 |
| 992 | Four Pawns Attack, Main Line | 987 | 13 | heading | 5…dxe5 6.fxe5 Nc6 7.Be3 |
| 993 | Four Pawns Attack, Tartakower Variation | 992 | 22 | leaf | 7…Bf5 8.Nc3 e6 9.Nf3 Qd7 10.Be2 O-O-O 11.O-O Be7 |
| 990 | Four Pawns Attack, Ilyin-Zhenevsky Variation | 987 | 17 | leaf | 5…dxe5 6.fxe5 Nc6 7.Nf3 Bg4 8.e6 fxe6 9.c5 |
| 991 | Four Pawns Attack, Korchnoi Variation | 987 | 20 | leaf | 5…dxe5 6.fxe5 Bf5 7.Nc3 e6 8.Nf3 Be7 9.Be2 O-O 10.O-O f6 |
| 988 | Four Pawns Attack, Cambridge Gambit | 987 | 10 | leaf | 5…g5 |
| 989 | Four Pawns Attack, Fianchetto Variation | 987 | 10 | leaf | 5…g6 |
| 996 | Modern Variation, Alekhine Gambit | 982 | 11 | leaf | 4…Nb6 5.Nf3 Bg4 6.Be2 |

Ilyin-Zhenevsky and Korchnoi share 5…dxe5 6.fxe5 with Main Line, but no stored
line ends there, so all three hang under Four Pawns Attack: the tree has a
node only for a stored line.

### Session sides on line 995

Line 995, Alekhine Defense: Hunt Variation, is 1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.c4
Nb6 5.c5 (9 plies). `PracticeController._choose_side` in
`backend/practice_controller.py` starts a Black session at ply 1 and the
others at ply 0, and a session advances two plies per player move, one for
Both. So the player makes Black's 4 moves in a Black session, White's 5 in a
White session and all 9 in a Both session; the app plays the rest. A line of
fewer than two plies offers only White (`_available_sides`).

### The seed's rows for line 982

Family 1 is Alekhine Defense, side `black`; line 982 is Alekhine Defense, ECO
B03. The demo player `98c896163585433190ccd843cf20db76` has a `player_lines`
row for 982: `learned_at` 2026-11-13T09:02:50 UTC, `last_reviewed_at`
09:03:12, `next_review_at` 09:08:42, and an FSRS card in `fsrs_state`. The 21
`practice_events` rows for 982, in event-ID order, are a Learning session (4
move attempts and a completion), a planner suggestion, a Repeating session (4
attempts and a completion graded Hard) and two Learning sessions of the same
shape. These events, recorded on 2026-11-13, store session side `white` on
this Black family: the session side is stored apart from the family side.

## Study tables in the same database

Read in `backend/store.py` (`PRACTICE_SCHEMA`) on
2026-12-23. Learning in batches adds three tables. The backend creates them
when it opens a database. The committed `backend/tempo_demo.sqlite` holds them
since the switch of 2026-12-23, without rows.

| Table | One row per | Holds |
|---|---|---|
| `study_batches` | Batch of one opening for one player | Status (`in_study` or `finished`), when it was created and finished, study sessions done, the first day of the current study window and the day of the last session that counted |
| `study_batch_items` | Line of a batch, in walk order | The catalog line, or no line for a joining branch, its moves and its number of new own moves |
| `study_attempts` | Move attempt in a study session or relearn | Player, batch, session number, step (`show`, `fading` or `recall`), the line's moves, the move played, whether it was right, its response time and when |

The rules they serve are in the
[Batching](../learning-redesign/learning-redesign.md) and
[Studying](../learning-study/learning-study.md) records.

## Account tables in the same database

Source inspection at `54c6d0c` on 2026-11-25. Since `4754804`,
`backend/auth.py` defines `ACCOUNT_SCHEMA`: `users` (`user_id` primary key,
unique `email`, `name`, `password_hash`, unique `google_sub`, `created_at`),
`auth_sessions` and `password_resets`. `Accounts.__init__` creates them through
the store's own write transaction, so they live in the same SQLite file as the
five catalog and practice tables and the three
[study tables](#study-tables-in-the-same-database) when the web app runs. A signed-in player's
`player_id` is their `user_id` (module docstring; `backend/web.py` uses
`user["user_id"]` for a request with a session cookie); a guest sends a UUID
that is not a registered account. No foreign key ties `player_id` in
`player_lines` or `practice_events` to `users`. The committed seed contains
none of the account tables. [App & Practice](../app-practice/app-practice.md)
owns the account behaviour.

## Storage operations and constraints

Source inspection at `788e060` on 2026-11-15 covers all of `backend/store.py`.
These are implementation facts, not new runtime or migration test results.

- `Store.transaction` opens a short-lived SQLite connection per operation,
  sets row access to `sqlite3.Row` and enables foreign keys by default. Writes
  explicitly use `BEGIN IMMEDIATE`; the connection context commits on success
  or rolls back on an exception, and always closes. No WAL, backup policy,
  retention policy or application-level busy retry is configured here.
- Construction creates missing tables. Recognized legacy layouts trigger the
  transactional rebuild described in decision 9, and a catalog without the
  `learnable` column gets the upgrade added to decision 9 on 2026-12-08. `create_backend`
  also gives the database the app's catalog (decision 9, since 2026-12-23); a plain
  `Store(path)` does not. This is a specific layout
  detector, not a general schema-version migration framework. Migration turns
  foreign-key enforcement off on that connection, then checks all references
  before committing. `run_statements` avoids `executescript`'s implicit commit.
- `Store.add_line` normalizes whitespace and rejects empty moves. It accepts
  UCI text without validating chess legality. It folds family suffixes, creates
  a missing family using `family_side`, returns the merged-into line without
  a change when the moves are only a stored route of the family (since
  2026-12-22), otherwise upserts on the family and its moves,
  and links only the added line (since 2026-12-08; before, it recomputed all
  parent links). For an existing
  family, a supplied side does not update the stored family side. This API
  offers no deletion, family relabel or PGN-import operation.
- `family_side` first uses the Queen's Gambit, Benko Gambit and Four Knights
  overrides, then the Defense/Defence name rule, then an unambiguous supplied
  existing side. Otherwise it raises. These implemented decisions retain the
  team's confirmation status under Open questions.
- `list_lines` returns catalog metadata and a derived `learnable` boolean,
  ordered by family name, line name and line ID. `learning_catalog(player_id)`
  also returns moves, the two extension columns (since 2026-12-22) and whether
  that player's repertoire contains the line;
  it returns headings too, so the consumer still filters learnability.
- `repertoire_rows` selects that player's progress joined to catalog details,
  ordered by due date, first learned date and line ID. It attaches repeating
  completion history in insertion/event-ID order. Recall and stability are
  derived later by the runtime, not stored as extra columns. `add_event`
  serializes supplied timestamps to UTC ISO text with microseconds.
- Family names are unique, and ordered move strings are unique within a
  family (since 2026-12-08; before, across the catalog). Catalog name and ECO are
  required, with no uniqueness constraint on either. The five store tables
  include no players or accounts table: `player_id` is required text, and
  `(player_id, line_id)` is the progress primary key. The HTTP layer's UUID
  check is an application boundary, not a database identity/authentication
  constraint. Since `4754804` the web app also keeps accounts in the same
  database; see [account tables](#account-tables-in-the-same-database).
- Table checks restrict family side, event type, mode, optional session side,
  correctness, nonnegative response time and optional FSRS grade. Foreign keys
  connect families, lines, parent lines, events and progress. They do not prove
  that a parent is a branch point on the line's route: the import tool sets
  parents by position, and `link_parents` sets them by move prefix only in the
  oldest layouts. The database does not validate UCI legality, timestamp format,
  FSRS JSON validity or per-event conditional field requirements.
- Named indexes are `opening_lines_family`, `opening_lines_parent`,
  `practice_events_player` on `(player_id, event_id)` and `player_lines_due`
  on `(player_id, next_review_at)`, in addition to uniqueness/primary-key
  indexes. Suggestion events and completed reviews have different meanings;
  current chosen-line reviews omit suggestions. Browser-local progress and
  active process sessions live outside these tables.

## Code coverage and verification limits

| Reviewed source or input | Owning explanation | Gap filled in this pass |
|---|---|---|
| `backend/store.py`: schemas and indexes | Schema; Storage operations and constraints | Database-enforced checks versus controller assumptions; indexes and missing identity table |
| `timestamp`, `run_statements`, `Store.transaction` | Storage operations and constraints | UTC serialization, short connections, write locking, rollback and missing operational policies |
| `family_name`, `family_side`, `link_parents`, `is_learnable` | Decisions 1, 3, 7, 8; Storage operations | Side precedence, same-family prefix mechanism and leaf derivation |
| `Store.__init__`, `_rebuild_catalog` | Decision 9; Evidence | Exact layout detection and retained historical migration scope |
| `add_line`, `list_lines`, `learning_catalog` | Decisions 5/6; Storage operations | Whitespace/upsert semantics, existing-family side behavior, headings in API data |
| `repertoire_rows`, `add_event` | Schema; Storage operations | Ordering, completion history and derived runtime fields |
| `backend/tempo_demo.sqlite` | Read-only seed verification; query below | Current fields, indexes, counts and foreign-key closure checked without mutation |
| Removed `ml/ml_1000bots/openings/` | Historical provenance | Historical classifier/side evidence separated from current import capability |

A fresh read-only check used Python 3.12.14 `sqlite3` in `.build/docs-env`.
It confirmed 82 families, 2,719 lines, 1,889 leaves, the four documented table
layouts and named indexes, and no `PRAGMA foreign_key_check` rows. SHA-256
before and after remained
`5eb848f110d5f3634344b854038a4482a16c7d2ecc7da782b01c2b326188eaa0`.
Reproduce from the repository root with the documentation interpreter:

```python
from pathlib import Path
import sqlite3
p = Path('backend/tempo_demo.sqlite').resolve()
with sqlite3.connect(p.as_uri() + '?mode=ro', uri=True) as db:
    for table in ('opening_families', 'opening_lines', 'practice_events', 'player_lines'):
        print(table, list(db.execute('PRAGMA table_info(' + table + ')')))
        print(list(db.execute('PRAGMA index_list(' + table + ')')))
    print(list(db.execute('PRAGMA foreign_key_check')))
    print(db.execute('SELECT COUNT(*) FROM opening_families').fetchone())
    print(db.execute('SELECT COUNT(*) FROM opening_lines').fetchone())
    print(db.execute('SELECT COUNT(*) FROM opening_lines o WHERE NOT EXISTS '
                     '(SELECT 1 FROM opening_lines c WHERE c.parent_line_id=o.line_id)').fetchone())
```

The check did not call `Store`, open a write connection, migrate a database,
exercise lock contention or run an app session. The older migration checks
above retain their original source/environment. A complete current upstream
rebuild and a database operational/recovery policy remain product work;
this audit supplies no invented import or backup command.

## Retired duplicate schema page

The actual topic consolidation replaces the separate database-schema record
and hand-maintained `database-schema.html` with this topic's complete field
mapping and requested `opening-catalog.html` explanation (since 2026-12-23
`database.html` explains the tables). The former standalone
page contained the same four-table lookup and practice notes, no separate
interactive or measured evidence. Repository searches found no runtime caller.
Its historical bytes remain at
[788e060:docs/topics/database-schema/database-schema.html](https://github.com/davszi/Tempo/blob/788e06039dd2869b23261dd80ea8fc49367ab33c/docs/topics/database-schema/database-schema.html).
The current supported topic URL `opening-catalog.html` is unchanged; retired
source/Reference paths are replaced by the current topic routes in live docs.
