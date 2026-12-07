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

Written as requirements on 2026-12-03 at the owner's request. Each
requirement CR1 to CR16 says what the import tool must do and gives a check
with a line from the seed catalog; its reason follows it. On 2026-12-07 the
owner accepted every requirement except CR12, which must also check online
games ([section 7](#7-decisions)); CR11 and CR12 below still describe the
masters-only rule the analysis measured. `rebuild.py`,
`classify.py`, `extend.py` and `transpositions.py` implement them for the
analysis; the checks quote their outputs.

Terms. The **player** plays the family's side, its **own moves**; the
**opponent** plays the other side. Lines are only learned from the family's
side (owner's decision of 2026-12-07, [section 7](#7-decisions)). A **route** is a line's moves from the start up to a
position. A **position** is the piece placement and the side to move.

The build runs in this order: check the input (CR1), then per family trim
(CR4), merge (CR5 to CR8), link parents (CR9), add headings (CR10), count
master games (CR11), keep, extend or drop (CR12 to CR14), and write the
catalog (CR15, CR16). The named settings are in
[3.7](#37-settings-and-data).

**CR1. Legal input.** The tool reads source lines with family, family side,
name, ECO code and moves in UCI. It replays every line from the starting
position; an illegal move stops the build and names the line. *Check:* a
line whose moves include `e2e5` from the start is refused. *Why:* the
current store does not check legality ([Storage operations](../topics/catalog-data/catalog-data.md#storage-operations-and-constraints)).

**CR2. Per family.** Every rule below runs inside one family; a line never
merges into, hangs under or is counted against a line of another family.
*Check:* in the seed, 208 of the 228 lines with a transposed end have their
other route in the same family, and only those can merge. *Why:* a family
is the opening the player chose, and its side decides which moves are own
moves.

**CR3. The same input gives the same catalog.** With the same source lines
and the same counts file, two builds write identical catalogs. Every tie is
broken by the alphabetically first move list. *Check:* `rebuild.py` gave
identical outputs under three hash seeds (rebuild analysis, Runs). *Why:*
earlier scratch runs that broke ties by Python's set order differed by one
or two lines between runs.

### 3.1 Trim the opponent's last move

**CR4. Every line ends on an own move.** A line that ends on the opponent's
move loses that move. *Check:* Caro-Kann Advance Variation, Bayonet Attack
(line 1121), 1.e4 c6 2.d4 d5 3.e5 Bf5 4.g4, becomes 1.e4 c6 2.d4 d5 3.e5 Bf5;
after the build no learnable line ends on an opponent's move. *Why:* the app
plays the opponent's moves, so a session that ends on one finishes without
the player answering it; that last move tests nothing. In the seed 953 of
1,889 learnable lines end that way.

### 3.2 Merge lines that another line covers

**CR5. A line covered by the same moves is merged.** After trimming, a line
whose moves are the start of a longer line of its family is merged into
that line. *Check:* Caro-Kann Classical Variation, Maróczy Attack (line
1190), 1.e4 c6 2.d4 d5 3.Nd2 dxe4 4.Nxe4 Bf5 5.Ng3 Bg6 6.f4, trimmed to
5…Bg6, lies on the longer Classical lines and merges into them. *Why:*
practising the longer line plays the same moves.

**CR6. A line covered by another move order is merged unless the opponent
can force the other order.** When a line's end position is reached by a
longer or equally long line of its family by different moves, split the two
routes' moves by side:

| Case | Player's moves | Opponent's moves | Requirement |
|---|---|---|---|
| 1 | same, same order | differ | merge |
| 2 | differ | same, same order | merge: the other order is the player's own choice |
| 3a | differ | differ, the routes part on a player's move | merge: the player reaches the other route only by choosing it |
| 3b | differ | differ, the routes part on an opponent's move | keep both lines; their equal `position` marks that they transpose |

*Check*, one learnable pair per case from the seed: case 1, Pterodactyl
Defense 1.d4 g6 2.e4 Bg7 3.Nc3 c5 4.d5 and 1.d4 g6 2.Nc3 Bg7 3.e4 c5 4.d5,
where Black plays …g6, …Bg7, …c5 either way; case 2, Modern Defense 3…c6
4.Nf3 d6 and 3…d6 4.Nf3 c6; case 3a, Bishop's Opening 2.Bc4 and 2.Nc3,
White's own choice; case 3b, French Defense 3.Nc3 Nf6 4.exd5 exd5 5.Bg5 and
3.exd5 exd5 4.Nc3 Nf6 5.Bg5, where White's third move decides whether Black
plays …Nf6 or …exd5 first. *Why:* in cases 1, 2 and 3a the player never
meets a position they have not practised; in 3b the opponent can lead them
onto one. The owner agreed on 2026-12-03 that cases 1 and 2 are harmless
and accepted the split into 3a and 3b on 2026-12-07. Measured on the 228 stored lines with a
transposed end, before trimming: 52 in case 1, 46 in case 2, 43 in 3a and 87
in 3b; of the 79 learnable, 15, 17, 17 and 30
([transpositions](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md#transpositions-by-whose-moves-differ-2026-12-03)).
After trimming, of the 505 lines the analysis merges, 403 merge through the
same moves, 27 through case 1, 27 through case 2, 20 through case 3a and 28
only through case 3b
([after trimming](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md#after-trimming-2026-12-03)).
With the split those 28 stay; four of them merge into others of the 28, so
24 are restored and 1,408 lines are left after trim and merge instead of
1,384. The master-games steps then keep 21 of the 24, extend 2 and drop 1,
which gives 1,234 learnable lines instead of 1,211
([with the case split](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md#master-games-steps-with-the-case-split-2026-12-03)).
The counts of [section 4](#4-results) are without the split.

**CR7. The longer line survives.** Longer lines are decided first, so a line
merges only into a line that stays; of two equally long lines the one with
the alphabetically first move list survives. A line whose end position is a
branch point with no line ending there merges into the heading of CR10 at
that point. *Check:* the trimmed Bayonet (4.g4), Tal (4.h4), Prins (4.b4),
Bronstein (4.Ne2) and Short (4.Nf3) Advance lines all end on 3…Bf5, where
the remaining Advance lines branch; they merge into the new Advance
heading. *Why:* merging into a line that is itself merged later would lose
the line.

**CR8. A merged line keeps its route and name.** Every merged line's full
stored moves, name and ECO code are written to `opening_line_routes` with
the `line_id` of the row it merged into (owner's decision of 2026-12-03 to
keep alternative move sequences; the table accepted on 2026-12-07).
*Check:* after the build, `opening_line_routes` holds `e2e4 c7c6 d2d4 d7d5
e4e5 c8f5 g2g4`, Caro-Kann Advance Variation, Bayonet Attack, pointing at
the Advance heading. *Why:* search finds the old name, the app can show the
other route or play it as the opponent in case 1, and a later import finds
the moves (CR15).

### 3.3 Parents by position

**CR9. A line hangs under the closest branch point on its route, found by
position.** A line's parent is the nearest earlier position on its route at
which kept lines of its family split or a kept line ends, compared by
position, so lines that reach one position by different move orders share a
parent. When several move orders lead to a position, the tree follows the
one most lines use, ties alphabetically first. Each line keeps its own
stored moves; only the tree and the duplicate check use positions.
*Check:* Caro-Kann 3.Nc3 dxe4 4.Nxe4 and 3.Nd2 dxe4 4.Nxe4 reach one
position, so the Tartakower, Bronstein-Larsen and Kasparov Attack lines,
which go through 3.Nc3 and have no parent today, hang under the same Main
Line as the Karpov and Classical lines. *Why:* one Caro-Kann main line
instead of two unrelated trees.

**Rejected for now:** the full move tree that decision 7 rejected (each
position stored once, scheduling per move). Position parents need neither.

### 3.4 Headings where lines branch

**CR10. A heading row stands wherever lines branch.** Where two or more kept
lines split and no kept line ends, the tool adds a heading row: an ordinary
`opening_lines` row with children, which decision 8 makes unlearnable. It is
named by the words its lines' names share, or, when they share none, "after"
and the move it follows. The family's first branch point is the family
itself and gets no new heading. *Check:* the seven Caro-Kann Advance lines
after 3.e5 Bf5, which have no parent and no common node today, hang under a
new heading "Advance" at 3…Bf5; the Caro-Kann lines after 4.Nxe4 Nf6 hang
under "after 4…Nf6". *Why:* without a node at the branch point the tree
cannot show that the lines share their first moves. Headings are computed
again after CR12 to CR14 drop or extend lines, so a heading left with fewer
than two lines below it is removed (owner's decision of 2026-12-07).
**Limit:** generated names need a person's review. The analysis computed
headings only from the lines left after CR4 to CR8, so the 412 new headings
of [section 4](#4-results) are not the count after recomputing; not rerun.

### 3.5 Keep, extend or drop by master games

**CR11. Each line carries its master games.** Each line's
`master_games` is the number of games in the
[Lichess masters database](https://lichess.org/analysis#explorer) that
reach its end position, read from the committed counts file. *Check:* the
trimmed Caro-Kann Apocalypse Attack, 1.e4 c6 2.Nf3 d5 3.exd5 cxd5, has 717.
*Why:* masters counts separate established theory from jokes without a
token (owner's decision of 2026-12-01). **Limit:** strong players avoid the
traps club players meet online, so masters counts undercount them. Online
counts from the explorer's online-games database need a personal token;
`masters.py` records that it answered 401 without one.

**Changed by the owner on 2026-12-07:** CR12 must also check games from the
general (online) Lichess database, because masters games are a poor sample
for openings played mostly by club players. How the two counts combine, the
thresholds on the online count, and its source (the explorer with a
personal token, or the all-ratings counts that workstream W1 of the
[Learning and Repeating plan](learning-repeating-redesign.md) is to build)
are open ([section 8](#8-open-questions)); nothing is measured yet.

**CR12. Keep, extend or drop, checked in this order.** Each line takes the
first outcome whose condition it meets:

| Order | Condition | Outcome | Check from the seed |
|---|---|---|---|
| 1 | One of the four protected online traps | keep | Italian Game, Jerome Gambit (line 2450), 1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5 4.Bxf7, 4 own moves, 0 master games |
| 2 | Name contains a word of the joke list, and fewer than `JOKE_MIN_GAMES` | drop | Caro-Kann Martian Gambit (line 1191), 0 master games |
| 3 | Fewer than `SHORT_OWN_MOVES` own moves, and `SHORT_KEEP_GAMES` or more | extend (CR13) | Caro-Kann Hector Gambit (line 1103), 1.e4 c6 2.Nc3 d5 3.Nf3 dxe4, 3 own moves, 2,823 master games |
| 4 | Fewer than `SHORT_OWN_MOVES` own moves | drop | Caro-Kann Finnish Variation (line 1178), 1.e4 c6 2.d4 d5 3.Nd2 dxe4 4.Nxe4 h6, 4 own moves, 88 master games |
| 5 | Fewer than `RARE_GAMES` | keep, listed for review | Alekhine Defense, Four Pawns Attack, Tartakower Variation (line 993), 11 own moves, 4 master games |
| 6 | Otherwise | keep | |

The four protected traps are Englund Gambit, Stockholm Variation; Italian
Game, Jerome Gambit; Latvian Gambit Accepted, Foltys Variation; and Ruy
Lopez, Halloween Attack (owner's decision of 2026-12-01). The joke list is
in `classify.py`. *Why:* a short line teaches too little to be worth its
own session, unless master games show it leads somewhere; a deep line is
rare by nature, so rarity alone does not drop it.

### 3.6 Extend short lines: hybrid rule

**CR13. A short line grows along the most-played master moves** (owner's
choice of 2026-12-01):

1. Up to `EXTEND_FLOOR_OWN_MOVES` own moves, stopping only where fewer than
   `EXTEND_MIN_GAMES` master games reach the position.
2. Beyond that, only while `EXTEND_PAST_FLOOR_GAMES` or more master games
   reach the position and, on the player's move, the most-played move has
   at least `EXTEND_TOP_SHARE` of them.
3. At most `EXTEND_CAP_OWN_MOVES` own moves. A line always ends on an own
   move.

*Check:* the Caro-Kann Hector Gambit grows by 4.Nxe4 Nf6 5.Qe2 Nxe4 to 5 own
moves and stops where Black's next move has no main choice; the Apocalypse
Attack grows by 4.Ne5 Nc6 5.d4 e6 6.Bb5 Bd7 7.Nxd7 Qxd7 8.c3 Bd6 to 8 and
stops at a rare position; the Two Knights Attack, Mindeno Variation,
Retreat Line (line 1117) grows from 4 to 10 own moves and stops at the cap.
The cap applies only to extension: stored lines longer than 10 own moves
keep their length (owner's decision of 2026-12-07, [section 7](#7-decisions)).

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
the natural stop's endings and the 5-move floor.

**CR14. An extended line that reaches another line is merged.** When an
extended line reaches a position that another kept line of its family
passes through or ends on, CR5 to CR8 apply to it. *Check:* the Caro-Kann
Accelerated Panov Attack, Modern Variation (line 1091), 1.e4 c6 2.c4 d5
3.exd5 cxd5 4.cxd5 Nf6, extended to 9…O-O, reaches the end of the Van
Weersel Attack (line 1094), which plays 3.cxd5 cxd5 4.exd5; Black's moves
are the same, so it merges (case 1) and its route is kept. *Why:* the same
as CR5 and CR6.

### 3.7 Settings and data

| Setting | Starting value | Used by |
|---|---|---|
| `JOKE_MIN_GAMES` | 100 master games | CR12 |
| `SHORT_OWN_MOVES` | 5 own moves | CR12 |
| `SHORT_KEEP_GAMES` | 100 master games | CR12 |
| `RARE_GAMES` | 10 master games | CR12 |
| `EXTEND_FLOOR_OWN_MOVES` | 5 own moves | CR13 |
| `EXTEND_MIN_GAMES` | 10 master games | CR13 |
| `EXTEND_PAST_FLOOR_GAMES` | 50 master games | CR13 |
| `EXTEND_TOP_SHARE` | half of the games at the position | CR13 |
| `EXTEND_CAP_OWN_MOVES` | 10 own moves | CR13 |

The values of CR13 are the owner's choice of 2026-12-01; the others are the
agent's proposal, and those of CR12 change once online counts are added. The tool also reads three data files: the source lines,
the masters counts (about 0.4 MB) and the lists of protected traps and joke
words.

### 3.8 Identity and output

**CR15. Identity after the rebuild.** The rebuild writes the catalog afresh
and clears `player_lines` and `practice_events` (owner's decision of
2026-12-01). Every later import keeps a line's `line_id` when its moves are
unchanged, and maps moves found in `opening_line_routes` to the line they
merged into instead of adding them again. *Check:* importing the seed's
Bayonet Attack moves a second time adds no line. *Why:*
[decision 6](../topics/catalog-data/catalog-data.md#6-moves_uci-is-a-lines-permanent-identity)
keeps a player's history attached to a line.

**CR16. What the tool writes.** One SQLite file with `opening_families`,
`opening_lines` (with `parent_line_id` by CR9, `position` after the last
move in FEN without the move counters, and `master_games`) and
`opening_line_routes`; `moves_uci` stays unique. *Check:* the schema of
[section 5](#5-proposed-schema-additions).

## 4. Results

From `rebuild.json`, `classify.json` and `extend.json`. Learnable lines are
those neither dropped nor merged.

These results merge every move-order case. With the case split of CR6, 24
more lines stay after trim and merge (1,408) and 1,234 lines are learnable
after the rebuild, 23 more than below; the median of 7 own moves and the 4
lines under 5 own moves do not change, and the Caro-Kann and Scotch columns
are the same
([with the case split](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md#master-games-steps-with-the-case-split-2026-12-03)).

| | Whole catalog | Caro-Kann Defense | Scotch Game |
|---|---:|---:|---:|
| Learnable lines now | 1,889 | 57 | 33 |
| Merged by trim and merge (CR4 to CR8) | 505 | 16 | 6 |
| Lines after trim and merge | 1,384 | 41 | 27 |
| Kept as they are | 859 | 20 | 12 |
| Of those, protected traps | 4 | 0 | 0 |
| Kept, rare in masters, for review | 221 | 2 | 13 |
| Extended (CR13) | 131 | 10 | 1 |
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
Caro-Kann and Scotch trees before the rules and after CR4 to CR10; the
keep, extend and drop outcomes of CR12 to CR14 for those lines are in
`final.csv`, by line ID.

## 5. Proposed schema additions

The owner agreed on 2026-12-01 that these should be done and accepted the
columns with CR16 on 2026-12-07.

| Addition | What it stores |
|---|---|
| `opening_line_names (line_id, name, eco)`, primary key `(line_id, name)` | Every name a line answers to: its own and those of the lines merged into it. Search and display can use them. |
| `opening_lines.position` | The position after the line's last move, in standard FEN without the move counters. Used for position parents, duplicate checks and explorer lookups. |
| `opening_lines.master_games` | Master games that reach that position, from the counts the import used. |

**Replaces `opening_line_names`** (proposed on 2026-12-03 after the owner's
decision to keep alternative move sequences, accepted on 2026-12-07,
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
and computed by position (CR9). `moves_uci` stays unique.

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
- **Input:** source lines with family, name, ECO code and moves: the
  current catalog's lines (owner's decision of 2026-12-07).
- **Counts:** the masters counts committed as a data file, about 0.4 MB, so a
  rebuild needs no network; an option refreshes them. The online counts
  CR12 now needs are committed the same way once their source is chosen.
- **Steps:** check every move is legal; apply CR1 to CR16; write the
  families, lines, names, positions, counts and parents into a SQLite file.
- **Dependency:** the `chess` package (python-chess) for legality, move names
  and positions, replacing the analysis's own board replay.

## 7. Decisions

Each with its date, who decided, the words and the known weakness.

- **Masters counts are the data source.** 2026-12-01, the owner: "master's
  data is currently enough". Weakness: online traps are undercounted
  (CR11).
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

Decided on 2026-12-07 by the owner, answering the agent's list of open
details:

- **Lines are learned from the family's side only.** Of the three options
  of the open choice on progress per side, the owner chose B: "option B use
  family side only". Catalog decision 4 stays, one schedule per (player,
  line); CR4 to CR6 trim and merge from the family's side, and the practice
  tables keep their schema. Weakness: a player cannot build a repertoire
  from the other side, such as White against the Sicilian or the Caro-Kann.
- **The requirements are accepted, except CR12.** The owner: "I agree with
  everything, other than CR12". Accepted: CR1 to CR11 and CR13 to CR16,
  the split of CR6 by case (1, 2 and 3a merged, 3b kept as two lines) and
  the `opening_line_routes` table. CR12 changes: "masters games might not
  be the best sample for some openings that are maybe played more by pub
  players", so it must also check general games (CR11). This replaces "master's
  data is currently enough" of 2026-12-01. Weakness: online counts need a
  personal Lichess token or the W1 count table, neither of which exists
  yet.
- **Stored lines longer than 10 own moves keep their length.** The owner:
  "I agree". Weakness: 68 learnable lines stay longer than any extended
  line.
- **Headings are recomputed after CR12 to CR14.** The owner: "yes they
  should be recomputed". Weakness: the heading count is not rerun.
- **The source of lines is the current catalog.** The owner: "we keep the
  current opening database that we have in our app". Weakness: the
  catalog's own gaps and naming stay; the Lichess openings dataset is not
  used.

## 8. Open questions

- CR12 with online games: the source of the counts (the explorer's online
  database with a personal token, or W1's all-ratings count table), how the
  online and masters counts combine, the thresholds and the joke list.
  Every CR12 count in [section 4](#4-results) is masters-only and must be
  rerun.
- Review of the new headings' generated names.
- Team confirmation of the changes to decisions 6 to 8.
- How the app chooses among a line's stored routes when it plays the
  opponent in Repeating (CR8, case 1): always the line's own moves, in
  turn so that each route is played, or by chance. The owner asked on
  2026-12-07 what this point means; not decided.
