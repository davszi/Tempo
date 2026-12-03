# Proposal: rebuild the opening catalog with fewer, fuller lines

Status: proposal under discussion. Nothing here is implemented. The owner
asked on 2026-12-02 for a reusable import tool "but don't implement it yet"
and for a page that explains the database. The owner's decisions so far are
listed in [section 7](#7-decisions); everything else is the agent's proposal
until the owner accepts it in words.

Owner: this document holds the proposed rules, their measured effect on the
seed catalog, the proposed schema additions and import tool, and the open
choices. The [Catalog & Data record](../topics/catalog-data/catalog-data.md)
stays the owner of the catalog as it is implemented today. The scripts, cached
counts and outputs behind every number here are in
[the rebuild analysis](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md).

## 1. Scope

The proposal changes the catalog's content and three of its decisions:
[decision 6](../topics/catalog-data/catalog-data.md#6-moves_uci-is-a-lines-permanent-identity)
(a line's moves change when it is trimmed or extended),
[decision 7](../topics/catalog-data/catalog-data.md#7-lines-form-a-tree-through-parent_line_id)
(parents found by position instead of by move prefix) and
[decision 8](../topics/catalog-data/catalog-data.md#8-only-subvariations-can-be-learned)
(unchanged as a rule, but applied to new heading rows). It adds two columns
and one table, and a tool that rebuilds the catalog from source lines.

Out of scope, by the owner's decisions of 2026-12-01
([section 7](#7-decisions)): judging a family from both sides, conflicting
answers inside one repertoire, and keeping players' existing repertoires
across the rebuild.

The practice tables, `practice_events` and `player_lines`, keep their schema.

## 2. What the analysis found

Counts over the seed catalog, from `findings.json`. A learnable line is a leaf
of the line tree ([decision 8](../topics/catalog-data/catalog-data.md#8-only-subvariations-can-be-learned)).
Own moves are the moves the family's side plays: White's moves in a White
family, Black's in a Black family.

| Finding | Count |
|---|---:|
| Lines; families; learnable lines; headings | 2,719; 82; 1,889; 830 |
| Learnable lines that end on the opponent's move | 953 (439 in White families, 514 in Black) |
| Learnable lines that add no own move after they split from the closest other line of their family | 511 |
| Learnable lines with 4 own moves or fewer | 478 (110 with 3, 368 with 4) |
| Of those, lines with no parent | 381 |
| Lines whose end position another line reaches by a different move order | 228 (79 of them learnable) |
| Positions where a family gives more than one move for its own side | 544 |
| Headings with exactly one child | 394 |

The median learnable line has 6 own moves.

**Ending on the opponent's move.** The app plays the opponent's moves, so a
session that ends on one finishes without the player answering it; that last
move tests nothing. In the Caro-Kann, the Bayonet (4.g4), Tal (4.h4), Prins
(4.b4), Bronstein (4.Ne2) and Short (4.Nf3) lines each end on White's 4th
move, so all five test the same three Black moves, 1…c6 2…d5 3…Bf5.

**No new own move.** The 511 lines are the stricter case: everything they add
after the split is the opponent's. The Caro-Kann Maróczy Attack (5.Ng3 Bg6
6.f4) splits from the Main Line on White's 6.f4 and ends there. The Martian
Gambit splits on White's 5.Ng5 and then adds two new Black moves, so only its
last move is wasted.

**Move orders.** Lines are linked by move prefix, so a line can only hang
under a line that starts with exactly its moves. In the Caro-Kann,
3.Nc3 dxe4 4.Nxe4 and 3.Nd2 dxe4 4.Nxe4 reach the same position; the Karpov
and Classical lines hang under the stored 3.Nd2 "Main Line" while the
Tartakower, Bronstein-Larsen and Kasparov Attack lines, which go through
3.Nc3, are lines with no parent.

**Short lines.** Most short lines are side lines with no parent, many of them
gambits and named curiosities such as the Hillbilly Attack (1.e4 c6 2.Bc4).

Per family, from `findings.json`:

| | Caro-Kann Defense | Scotch Game |
|---|---:|---:|
| Side | Black | White |
| Lines; learnable | 72; 57 | 50; 33 |
| Lines with no parent | 36 | 8 |
| Learnable lines with 4 own moves or fewer | 29 | 4 |
| Learnable lines that end on the opponent's move | 36 | 16 |
| Learnable lines that add no own move | 16 | 7 |

## 3. Proposed rules

The rules run per family, in this order. `rebuild.py`, `classify.py` and
`extend.py` implement them for the analysis.

### 3.1 Trim the opponent's last move

A learnable line that ends on the opponent's move loses that move, so every
line ends on the player's own move. **Why:** the move is never answered in a
session.

### 3.2 Merge lines that another line covers

After trimming, a line is merged into a longer line of its family when its end
position lies inside that longer line, whatever the move order; two lines that
end on the same position become one. Longer lines are decided first, so a
line is only merged into a line that stays; ties go to the alphabetically
first move list. The merged line's name stays as an alternative name
([section 5](#5-proposed-schema-additions)) of the row at its end position:
the line that absorbs it, or, when lines branch there, the heading of
[3.4](#34-headings-where-lines-branch). The analysis's `trees.json` lists the
names that way; its "before" tree names the longer line that covers each
merged line. **Why:** practising the longer line plays the same position.

**Proposed amendment, 2026-12-03 (agent's proposal).** Two lines that end on
one position by different move orders are not all alike for the player.
Split the moves of the two routes by side; from the family's side:

| Case | Player's moves | Opponent's moves | Proposed |
|---|---|---|---|
| 1 | same, same order | differ | merge |
| 2 | differ | same, same order | merge: the other order is the player's own choice |
| 3a | differ | differ, the routes part on a player's move | merge: the player reaches the other route only by choosing it |
| 3b | differ | differ, the routes part on an opponent's move | keep both lines, marked as transposing into each other: the opponent can lead the player onto a route whose moves they have not practised |

The owner agreed on 2026-12-03 that cases 1 and 2 are harmless; 3a and 3b
are the agent's split of the remaining case. A merged route is kept, not
discarded ([section 5](#5-proposed-schema-additions)). Measured on the 228
stored lines with a transposed end, before trimming: 52 in case 1, 46 in
case 2, 43 in 3a and 87 in 3b; of the 79 learnable, 15, 17, 17 and 30
([transpositions](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md#transpositions-by-whose-moves-differ-2026-12-03)).
The merge counts of [section 4](#4-results) were computed without this split
and would change.

### 3.3 Parents by position

A line's parent is the closest earlier branch point on its route, found by
position, so lines that reach one position by different move orders share a
parent. When several move orders lead to a position, the tree follows the one
most lines use; ties go to the alphabetically first. Each line keeps its own
stored moves; only the tree and the duplicate check use positions. **Why:**
one Caro-Kann main line instead of two unrelated trees.

**Rejected for now:** the full move tree that decision 7 rejected (each
position stored once, scheduling per move). Position parents need neither.

### 3.4 Headings where lines branch

A tree node exists today only where a stored line ends. The proposal adds a
heading row wherever two or more kept lines split and no stored line ends.
A new heading takes the words its lines' names share ("Advance" for the
Caro-Kann Advance lines) or, when they share none, the move it follows
("after 2…d5"). Headings stay unlearnable under decision 8. **Why:** the
Caro-Kann Advance lines after 3.e5 Bf5 are seven lines with no parent and no
common node today; a heading at
3…Bf5 joins them, and the trimmed Bayonet, Tal, Prins, Bronstein and Short
names attach to it. **Limit:** generated names need a person's review.

The family's first branch point (1.e4 c6 for the Caro-Kann) is the family
itself, named after it, and is not counted as a new heading. Headings are
computed from the lines left after 3.1 and 3.2; the analysis does not
recompute them after 3.5 and 3.6 drop or extend lines
([section 8](#8-open-questions)).

### 3.5 Keep, extend or drop by master games

Each line left gets the number of games in the
[Lichess masters database](https://lichess.org/analysis#explorer) that reach
its end position, from `classify.py`:

- **Protected:** four short traps club players meet online stay, whatever
  their count: Englund Gambit, Stockholm Variation; Italian Game, Jerome
  Gambit; Latvian Gambit Accepted, Foltys Variation; Ruy Lopez, Halloween
  Attack.
- **Joke lines:** a line whose name contains a joke or novelty name from the
  list in `classify.py` is dropped when fewer than 100 master games reach it.
- **Short lines** (fewer than 5 own moves): extended when 100 or more master
  games reach their end ([section 3.6](#36-extend-short-lines-hybrid-rule)),
  dropped otherwise.
- **Rare long lines** (5 or more own moves, fewer than 10 master games): kept
  and listed for review, because a deep position is rare by nature.
- Everything else is kept.

**Why masters:** it separates established theory from jokes without a token.
**Limit:** strong players avoid the traps club players meet online, so masters
counts undercount them; that is why the four traps are protected. Online
counts from the Lichess explorer's online-games database need a personal
token; `masters.py` records that it answered 401 without one.

The thresholds 100 and 10 are the agent's proposal.

### 3.6 Extend short lines: hybrid rule

A short line that is kept is extended along the most-played masters moves:

1. First up to 5 own moves, stopping only where fewer than 10 master games
   reach the position.
2. Beyond 5, only while 50 or more master games reach the position and, on the
   player's move, the most-played move has at least half of them.
3. At most 10 own moves. A line always ends on the player's own move.

An extended line that reaches a position another kept line of its family
passes through is merged into that line.

**Tested alternatives,** from `extend.json`, on the 136 lines marked for
extension:

| | Fixed 5 own moves | Natural stop (no floor, cap 12) |
|---|---:|---:|
| Median own moves | 5 | 6 |
| Lines left under 5 own moves | 0 | 27 |
| Lines longer than 5 own moves | 0 | 82 |
| Own moves in all 136 lines | 680 | 912 |

The fixed target stops lines mid-sequence; the natural stop leaves 27 lines
short because the player's next move has no main choice. The hybrid keeps
the natural stop's endings and the 5-move floor. The owner chose it on
2026-12-01.

The cap applies only to extension. Stored lines longer than 10 own moves keep
their length ([section 8](#8-open-questions)).

## 4. Results

From `rebuild.json`, `classify.json` and `extend.json`. Learnable lines are
those neither dropped nor merged.

| | Whole catalog | Caro-Kann Defense | Scotch Game |
|---|---:|---:|---:|
| Learnable lines now | 1,889 | 57 | 33 |
| Merged by trim and merge (3.1, 3.2) | 505 | 16 | 6 |
| Lines after trim and merge | 1,384 | 41 | 27 |
| Kept as they are | 859 | 20 | 12 |
| Of those, protected traps | 4 | 0 | 0 |
| Kept, rare in masters, for review | 221 | 2 | 13 |
| Extended (3.6) | 131 | 10 | 1 |
| Merged after extension | 5 | 1 | 0 |
| Dropped: rare short lines | 113 | 3 | 1 |
| Dropped: joke lines | 55 | 5 | 0 |
| **Learnable lines after** | **1,211** | **32** | **26** |
| Median own moves of learnable lines after | 7 | 6 | 6 |
| Lines with no parent now | 945 | 36 | 8 |
| Positions reached by two move orders in the new tree | 110 | 3 | 1 |
| New headings | 412 | 15 | 5 |

Other counts:

- 281 lines are short after trim and merge; their master games have quartiles
  3, 88 and 467.
- 70 lines left after trim and merge carry a joke or novelty name. 15 of them
  stay, because their
  end position is common: trimming removed the joke move, or the name labels
  a real line. Examples: the Caro-Kann Apocalypse Attack, whose trimmed end
  (1.e4 c6 2.Nf3 d5 3.exd5 cxd5) has 717 master games, and the Sicilian
  Godiva Variation.
- 13 lines are named traps or mates; none is dropped (some are kept for
  review).
- Of the extended lines, 54 stopped at a rare position, 50 where theory
  splits and 27 at the cap.
- The only learnable lines under 5 own moves are the 4 protected traps.
- 68 learnable lines have more than 10 own moves, all stored lines.
- Of the 859 kept as they are, 855 are kept by the rules and 4 are the
  protected traps.

Learnable lines by own moves after the changes: 3: 1, 4: 3, 5: 291, 6: 281,
7: 218, 8: 141, 9: 110, 10: 98, 11: 28, 12: 16, 13: 17, 14: 6, 18: 1.

The per-line result is `final.csv`: every line with its decision, own moves
before and after, master games, the moves added, why the extension stopped,
its alternative names and its full move list. `trees.json` holds the
Caro-Kann and Scotch trees before the rules and after rules 3.1 to 3.4; the
keep, extend and drop outcomes of 3.5 and 3.6 for those lines are in
`final.csv`, by line ID.

## 5. Proposed schema additions

The owner agreed on 2026-12-01 that these should be done. The exact columns
are the agent's proposal.

| Addition | What it stores |
|---|---|
| `opening_line_names (line_id, name, eco)`, primary key `(line_id, name)` | Every name a line answers to: its own and those of the lines merged into it. Search and display can use them. |
| `opening_lines.position` | The position after the line's last move, in standard FEN without the move counters. Used for position parents, duplicate checks and explorer lookups. |
| `opening_lines.master_games` | Master games that reach that position, from the counts the import used. |

**Proposed on 2026-12-03 to replace `opening_line_names`** (agent's
proposal, after the owner's decision to keep alternative move sequences,
[section 7](#7-decisions)): every merged line keeps its full move list.

| Addition | What it stores |
|---|---|
| `opening_line_routes (moves_uci, line_id, name, eco)`, primary key `moves_uci` | Each merged line's own moves, name and ECO code, and the line it was merged into |

- **Identity.** A later import that meets a merged line's moves finds them
  here and maps them to the surviving `line_id`, so decision 6 keeps working
  for merged lines instead of adding them back as new lines.
- **Display and search.** The app can show "also reached by …" and find the
  old name.
- **Practice.** In case 1 the app, which plays the opponent, may choose among
  the stored routes in Repeating, without a second review schedule. In cases
  2 and 3a the other order is the player's own choice and is shown, not
  tested.

Heading rows, including new ones, are ordinary `opening_lines` rows with
children; decision 8 already makes them unlearnable. `parent_line_id` is kept
and computed by position (3.3). `moves_uci` stays unique.

Line identity: the rebuild writes the catalog afresh. Players' existing
repertoires are not carried over (owner, 2026-12-01), so the seed's 2
`player_lines` rows and 34 `practice_events` rows are cleared at the rebuild.
After it, decision 6 applies again: later imports keep a line's `line_id`
when its moves are unchanged.

## 6. Proposed import tool

The owner chose a reusable tool on 2026-12-02 and asked not to build it yet.
The [capability map](../CAPABILITY_MAP.md#capabilities) lists it as
`missing`.

- **Code:** `backend/catalog_build.py`, about 400 lines; the rule lists and
  thresholds of section 3 in one place, about 80 lines; tests, about 200
  lines.
- **Input:** source lines with family, name, ECO code and moves. By default
  the seed catalog's current lines; the Lichess openings dataset is the open
  alternative ([section 8](#8-open-questions)).
- **Counts:** the masters counts committed as a data file, about 0.4 MB, so a
  rebuild needs no network; an option refreshes them.
- **Steps:** check every move is legal; apply sections 3.1 to 3.6; write the
  families, lines, names, positions, counts and parents into a SQLite file.
- **Dependency:** the `chess` package (python-chess) for legality, move names
  and positions, replacing the analysis's own board replay.

## 7. Decisions

Each with its date, who decided, the words and the known weakness.

- **Masters counts are the data source.** 2026-12-01, the owner: "master's
  data is currently enough". Weakness: online traps are undercounted
  (3.5).
- **Joke lines handled.** 2026-12-01, the owner, asking for the counts: "yes,
  fetch the Lichess game counts, but also care for joke lines". The joke list
  itself is the agent's and is open (section 8).
- **Four online traps protected.** 2026-12-01, the owner: "yes, protect
  those". Weakness: chosen by judgement, not data; they stay short.
- **Hybrid extension.** 2026-12-01, the owner chose "Hybrid rule" after the
  natural-stop test. Weakness: past the floor it follows one most-played
  path, and masters' main moves may differ from club play.
- **One side per family stays.** 2026-12-01, the owner: "I feel like this
  would complicate the app too much and I think this assumption is ok in the
  current version of the app". Weakness: lines learned from the other side,
  such as the anti-Sicilians White plays and the Queen's Gambit Declined that
  Black plays, are trimmed and merged from the family's side, and lines that
  differ only in the other side's moves are merged.
- **Conflicting answers are out of scope.** 2026-12-01, the owner: "we are
  handling this in a learning and review mode overhaul we are currently
  doing". The 544 positions of section 2 remain.
- **Schema additions.** 2026-12-01, the owner: "i agree this should be done".
- **Existing repertoires are not preserved.** 2026-12-01, the owner: "don't
  care about a player's existing repertoire". Weakness: anyone with progress
  in a database the rebuild replaces loses it.
- **A reusable import tool, not built yet.** 2026-12-01, the owner on a
  reproducible import: "good idea"; 2026-12-02: "Reusable import tool, but
  don't implement it yet".

- **Alternative move sequences are kept.** 2026-12-03, the owner, after
  agreeing that "case 1 and 2 are harmless": "I also would like to keep the
  alternative move sequences though". Weakness: the catalog keeps rows that
  no player learns as lines; a stored route is only shown or played by the
  opponent, never scheduled.

Not yet accepted in words: rules 3.1 to 3.4, the split of rule 3.2 by case
and the `opening_line_routes` table, the thresholds of 3.5 and the joke
list.

## 8. Open questions

- Stored lines longer than 10 own moves: the agent recommends keeping them,
  since most are forcing main lines whose point comes after move 10. Cutting
  all 68 to 10 own moves would remove 286 plies and make 11 of them
  duplicates (`extend.json`, `cut_to_cap_what_if`). Not decided.
- Whether headings are recomputed after rules 3.5 and 3.6 drop or extend
  lines, so that a heading left with one line below it disappears.
- Review of the new headings' generated names, the joke list and the
  thresholds 100 and 10.
- The source of lines: the seed catalog, or the Lichess openings dataset
  (public domain, a download of about 1 MB) with a position for every name.
- Online-game counts with a personal token, if masters counts later prove
  insufficient.
- Team confirmation of the changes to decisions 6 to 8.
- The split of rule 3.2 by case (1, 2 and 3a merged; 3b kept as two lines),
  the `opening_line_routes` table, and how the app chooses among stored
  routes in Repeating so that each is played.
- Whether rules 3.1 and 3.2 change stored moves from the family's side, and
  whether the practice tables keep their schema: the Learning and Repeating
  redesign proposes a separate repertoire per side. The
  [open choice](progress-per-side.md) owns the conflict and its options.
