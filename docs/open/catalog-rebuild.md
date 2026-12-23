# Proposal: rebuild the opening catalog with fewer, fuller lines

Status: implemented on 2026-12-08, including Repeating's turns among a
line's stored routes (section 5); the second half of CR15, mapping a merged
line's moves on a later import, followed on 2026-12-22. The import tool (section 6) builds the
catalog, and since 2026-12-08 the app reads it from `backend/tempo_demo.sqlite`.
Since 2026-12-23 it is built from the whole Lichess opening list, without the
original length filter ([section 7](#7-decisions)): 1,466 learnable lines in 101
families instead of 1,243 in 72. The rules are the same; the counts in sections 2 to
5 are of the earlier source, kept as
`backend/catalog_data/source_catalog.sqlite`, and its catalog of 2026-12-08. The owner asked on 2026-12-02
for a reusable import tool "but don't implement it yet" and for a page that
explains the database. The owner's decisions so far are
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
(unchanged as a rule, but applied to new heading rows). It adds six columns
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
games; on 2026-12-08 the owner accepted the mixed CR12 below
([section 7](#7-decisions)). The rebuild scripts listed here measured the
masters-only rule of [section 4.1](#41-the-earlier-masters-only-result-2026-12-02);
`mixed_rule.py`, `extend_online.py` and `build_final.py` measured the
accepted rules, whose result is [section 4](#4-results). `rebuild.py`,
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
1,384. The 28 are in 16 families, 9 of them in the Queen's Gambit: the
Lasker Defense, Bernstein Variation, for example, starts 1.d4 Nf6 2.c4 e6
3.Nc3 d5 while the kept line plays 1.d4 d5 2.c4 e6 3.Nc3 Nf6. The
Grünfeld Modern Exchange Variation, Kramnik's Line, is one of the four that
merge into others of the 28: trimmed, it has the moves of the Modern
Exchange Variation. The Caro-Kann and the Scotch have no such line. The
master-games steps then keep 21 of the 24, extend 2 and drop 1,
which gives 1,234 learnable lines instead of 1,211
([with the case split](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md#master-games-steps-with-the-case-split-2026-12-03)).
The counts of [section 4.1](#41-the-earlier-masters-only-result-2026-12-02) are without the split; those of [section 4](#4-results) are with it.

**CR7. The longer line survives.** Longer lines are decided first, so a line
merges only into a line that stays; of two equally long lines the one with
the alphabetically first move list survives. A line whose end position is a
branch point with no line ending there merges into the heading of CR10 at
that point. *Check:* the trimmed Bayonet (4.g4), Tal (4.h4), Prins (4.b4),
Bronstein (4.Ne2) and Short (4.Nf3) Advance lines all end on 3…Bf5, where
the remaining Advance lines branch; they merge into the new Advance
heading. A tie between equally long lines: the Queen's Gambit Declined,
Baltic Defense, Pseudo-Slav (2940, 1.d4 d5 2.Nf3) merged into the
Pseudo-Chigorin (2998, 1.d4 d5 2.c4), because `c2c4` comes before `g1f3`.
*Why:* merging into a line that is itself merged later would lose the line.

**CR8. A merged line keeps its route and name.** Every merged line's full
stored moves, name and ECO code are written to `opening_line_routes` with
the `line_id` of the row it merged into (owner's decision of 2026-12-03 to
keep alternative move sequences; the table accepted on 2026-12-07).
*Check:* after the build, `opening_line_routes` holds `e2e4 c7c6 d2d4 d7d5
e4e5 c8f5 g2g4`, Caro-Kann Advance Variation, Bayonet Attack, pointing at
the Advance heading. *Why:* search finds the old name, the app can show the
other route or play it as the opponent in case 1, and a later import finds
the moves (CR15). The play in Repeating (`practice_controller.py`) and the
import lookup (`Store.add_line`, since 2026-12-22) are built; `hosting.py`
copies the table, and search does not read it. The built catalog
stores 450 routes; 43 merged lines have none
([section 6](#6-the-import-tool)). In Repeating the app plays a line's own moves and its
case-1 routes in turn, so each order is played over time (owner's decision
of 2026-12-07).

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
named by the words its lines' names share, or, when they share none or only
the name of the row above, "after" and the move it follows. The family's first branch point is the family
itself and gets no new heading. *Check:* the seven Caro-Kann Advance lines
after 3.e5 Bf5, which have no parent and no common node today, hang under a
new heading "Advance" at 3…Bf5; the Caro-Kann lines after 4.Nxe4 Nf6 hang
under "after 4…Nf6". *Why:* without a node at the branch point the tree
cannot show that the lines share their first moves. Headings are computed
again after CR12 to CR14 drop or extend lines, so a heading left with fewer
than two lines below it is removed (owner's decision of 2026-12-07).
**Limit:** the owner accepted the generated names as they are on
2026-12-08, so no person reviews them before the build. The analysis computed
headings only from the lines left after CR4 to CR8, so the 412 new headings
of [section 4.1](#41-the-earlier-masters-only-result-2026-12-02) are not the
count after recomputing; the full run of [section 4](#4-results) recomputes
them: 364.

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

**Online games too (owner's decisions of 2026-12-07 and 2026-12-08).** Each
line also carries its `online_games`: the games in the Lichess explorer's
online database, without bullet and ultra-bullet, over every rating group,
that reach its end position, read from a committed counts file. The
explorer's online database needs a personal token; the tool needs it only
to refresh the file. *Check:* the trimmed Caro-Kann Apocalypse Attack has
34,310,724 online games without bullet (`online_nobullet.json`). *Why:* masters games are a poor sample for openings
played mostly by club players.

**CR12. Keep, extend or drop, by masters and online games relative to
line length** (accepted by the owner on 2026-12-08, replacing the
masters-only rule). The **typical count** for a number of own moves is the
median count of all lines left after trim and merge with that many own
moves (12 or more pooled), taken separately for master and online games. A
line **passes** a database when its count is at least `PLAYED_SHARE` of
that database's typical count for its own moves; it is **played enough**
when it passes either database. A joke-named line must reach
`JOKE_SHARE` instead. Each line takes the first outcome whose condition it
meets:

| Order | Condition | Outcome |
|---|---|---|
| 1 | Name contains a word of the joke list, and not played enough at `JOKE_SHARE` | drop |
| 2 | Fewer than `SHORT_OWN_MOVES` own moves, and played enough | extend (CR13) |
| 3 | Fewer than `SHORT_OWN_MOVES` own moves | drop |
| 4 | Played enough | keep |
| 5 | Otherwise | drop |

There is no "kept for review". *Check*
([mixed rule](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md#attempt-3-the-whole-catalog-without-bullet-2026-12-07)):
at 4 own moves the typical counts of the full run are 77 master and
106,796 online games, so a line passes with 3.85 master or 5,340 online
games; the Caro-Kann
Martian Gambit (0 master, 25,998 online games), dropped as a joke under the
masters-only rule, is kept; the Scotch Sea-Cadet Mate (0 master, 0 online)
is dropped. *Why:* longer lines are played less because players leave
theory along the way, so a fixed count would drop deep lines for their
length alone; a line played either by masters or by club players is worth
learning.

The masters-only rule it replaces, measured in [section 4.1](#41-the-earlier-masters-only-result-2026-12-02):
protected trap keep; joke under 100 master games drop; under 5 own moves
extend with 100 or more master games, else drop; under 10 master games keep
and list for review; otherwise keep.

No line is protected any more (owner's decision of 2026-12-08). Until
then the four online traps Englund Gambit, Stockholm Variation; Italian
Game, Jerome Gambit; Latvian Gambit Accepted, Foltys Variation; and Ruy
Lopez, Halloween Attack were kept at their 3 or 4 own moves (owner's
decision of 2026-12-01). With online games counted they are played enough,
so CR13 extends them: the Stockholm Variation to 5 own moves, the Jerome
Gambit to 7, the Foltys Variation and the Halloween Attack to 5. The joke
list is in `classify.py`. *Why:* a short line teaches too little to be worth its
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

**A grown line can lose the move it is named after.** CR4 cuts an
opponent's last move, and CR13 then follows the most-played move, which can
be another one. The Hector Gambit is named for White's 4.Ng5; the catalog
stores it as 4.Nxe4 Nf6 5.Qe2 Nxe4. Of the 238 lines the tool grew to 5 or
more own moves, 99 had lost a last opponent move to CR4, and 57 of those
grew with a different move. The 238 are counted before CR14 and the last
merge (7 and 3 lines); the built catalog holds 231 extended lines, 55 of
them with a different move. Computed on 2026-12-22 by running the functions of
`backend/catalog_build.py` on the source catalog and comparing each grown
line with its stored moves; no output changed. No decision covers the
names of these lines. Since 2026-12-22 Learning tags every extended line
"Extended +N moves" ([section 5](#5-proposed-schema-additions)).

**Changed by the owner on 2026-12-07:** where the masters position has too
few games to continue, the extension follows the online moves (without
bullet) instead. How the online bar is set is the agent's proposal: the
masters bar times the ratio of the typical online to the typical masters
count for lines of the same own moves. Its effect is in the
[analysis](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md).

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

**Online fallback** (owner's decision of 2026-12-07; its bars accepted on
2026-12-08). Where the masters position has fewer games than a step
needs, the step follows the most-played online move instead. Below
`EXTEND_FLOOR_OWN_MOVES` the online position needs `PLAYED_SHARE` of the
typical online count for the line's own moves, the bar of CR12; beyond it,
`EXTEND_PAST_FLOOR_GAMES` times the ratio of the typical online to the
typical master count for those own moves. A line that cannot reach
`EXTEND_FLOOR_OWN_MOVES` own moves in either database is dropped (owner,
2026-12-08). *Check:* the Caro-Kann Ulysses Gambit (3 own moves, 7 master
games) grows along online moves to 9 own moves; the English Opening,
Porcupine Variation (13 master, 1,700 online games) cannot grow and is
dropped.

### 3.7 Settings and data

| Setting | Starting value | Used by |
|---|---|---|
| `PLAYED_SHARE` | 5% of the typical count | CR12, CR13 |
| `JOKE_SHARE` | 10% of the typical count | CR12 |
| `SHORT_OWN_MOVES` | 5 own moves | CR12 |
| `EXTEND_FLOOR_OWN_MOVES` | 5 own moves | CR13 |
| `EXTEND_MIN_GAMES` | 10 master games | CR13 |
| `EXTEND_PAST_FLOOR_GAMES` | 50 master games | CR13 |
| `EXTEND_TOP_SHARE` | half of the games at the position | CR13 |
| `EXTEND_CAP_OWN_MOVES` | 10 own moves | CR13 |

The values of CR13 are the owner's choice of 2026-12-01; `PLAYED_SHARE`
and `JOKE_SHARE` were accepted on 2026-12-08, `SHORT_OWN_MOVES` on
2026-12-08. `JOKE_MIN_GAMES` (100), `SHORT_KEEP_GAMES` (100) and
`RARE_GAMES` (10) belonged to the masters-only CR12 and are retired. The
counts files are the masters counts and the online counts without bullet
(about 0.4 MB each). Besides them the tool reads the source lines and the
joke-word list.

### 3.8 Identity and output

**CR15. Identity after the rebuild.** The rebuild writes the catalog afresh
and clears `player_lines` and `practice_events` (owner's decision of
2026-12-01). Every later import keeps a line's `line_id` when its family
and moves are unchanged, and maps a family's moves found in
`opening_line_routes` to the line they merged into instead of adding them
again. *Check:* importing the seed's
Bayonet Attack moves a second time adds no line. Met since 2026-12-22: on a
copy of the built catalog, `Store.add_line` with those moves returns 3900 and
the catalog stays at 1,962 rows; before, it added line 4228. A route match
changes nothing, the name and ECO code of row 3900 included. If a family has
the same moves both as a line and as a route, the line wins; the built catalog
has no such pair. Tests:
[`backend/tests/test_catalog_switch.py`](../../backend/tests/test_catalog_switch.py).
`backend/catalog_build.py` always builds a new file from its source and does
not use `Store.add_line`. Since 2026-12-23 practice data is kept when the app
gets another catalog: a database moves to it at start-up, and progress on a merged
line follows its route
([catalog decision 9](../topics/catalog-data/catalog-data.md#9-older-databases-are-upgraded-when-the-backend-starts)).
"The rebuild clears" above was the switch of 2026-12-08. *Why:*
[decision 6](../topics/catalog-data/catalog-data.md#6-moves_uci-is-a-lines-permanent-identity)
keeps a player's history attached to a line.

**CR16. What the tool writes.** One SQLite file with `opening_families`
(a family left with no learnable line after CR12 to CR14 is not written;
owner's decision of 2026-12-08),
`opening_lines` (with `parent_line_id` by CR9, `position` after the last
move in FEN without the move counters, `master_games` and `online_games`) and
`opening_line_routes`; `(family_id, moves_uci)` is unique, so two
families may hold the same moves (owner's decision of 2026-12-08). *Check:*
English Opening, Symmetrical Variation (464) and Queen's Gambit Declined,
Semi-Tarrasch Defense (3260) both keep their identical moves after
trimming. *Why:* trimming inside each family (CR2) can give two families
the same moves; each family is the opening its player chose. The schema
of [section 5](#5-proposed-schema-additions).

### 3.9 Worked examples the page draws

Added on 2026-12-22. The page "How the catalog was made" (until 2026-12-23 part of
"The database and the catalog rebuild", then of "The catalog") shows
each rule on lines of the catalog. This is a new reading of saved data; it
reruns no analysis and changes no earlier conclusion.
[`rule_figures.py`](../topics/catalog-data/rule_figures.py) reads every
line, position and count below from `source_catalog.sqlite`, the catalog
of 2026-12-08 (`catalog_2026-12-08.sqlite`), the two counts files and the rebuild
analysis, and stops when one differs. The catalog of 2026-12-23 numbers the
headings above 3865 anew: 3900 is 3887 there.

Since 2026-12-23 the page draws the examples on the catalog the app reads. Every
example below holds there too, with these differences: the heading "Advance" is
3887; the build starts from the 3,865 lines of the opening list and gives 2,262
rows; the typical counts are the tool's own, so the bar at 4 own moves is 3.55
master games; and of the 2,262 rows 1,598 have the ID of a line from before the
rebuild, 436 the ID of a line the length filter had left out, and 228 are new
headings. The two builds of the CR3 example were run again on 2026-12-23,
with `PYTHONHASHSEED` 1 and 2 on the opening list: both gave the same rows, 101,
2,262 and 657, and the same as `backend/tempo_demo.sqlite`. The table states the values of 2026-12-08.

Line numbers are `line_id`s before the rebuild
unless stated.

| Rule | Example |
|---|---|
| CR1 | `e2e5` from the starting position: `replay` of the import tool refuses it |
| CR2 | 464 English Opening, Symmetrical Variation, and 3260 Queen's Gambit Declined, Semi-Tarrasch Defense: the same nine plies, both kept |
| CR3 | Two builds from the 2,719 source lines, run on 2026-12-22 with `PYTHONHASHSEED` 1 and 2, gave the same rows in all three catalog tables, 72, 1,962 and 450, and the same as `backend/tempo_demo.sqlite` |
| CR4 | 1121 Caro-Kann Bayonet Attack: 4.g4 removed, ends on 3…Bf5 |
| CR5 | 1190 Caro-Kann Maróczy Attack without 6.f4: its ten plies are the first ten of 1193, Lobron System, which goes on to 12…Be7 |
| CR6, case 1 | Pterodactyl Defense 1042 and 1045: Black plays …g6, …Bg7, …c5 either way; merged |
| CR6, case 2 | Caro-Kann Panov Attack 1160, 4…Nf6 5.Nc3 Nc6, and 1159, 4…Nc6 5.Nc3 Nf6; 1160 is stored as a route to 1159 |
| CR6, case 3a | Bishop's Opening 1906, through 2.Bc4, and 1956, through 2.Nc3; merged |
| CR6, case 3b | French Defense 1653, 3.Nc3 Nf6 4.exd5 exd5 5.Bg5, and 1651, 3.exd5 exd5 4.Nc3 Nf6 5.Bg5; both kept and learnable |
| CR7, CR8 | Caro-Kann Advance lines 1121, 1123, 1124, 1125 and 1126 merge into the heading 3900, "Advance"; the route of 1121 keeps its seven plies, name and ECO code B12 |
| CR9 | After 4.Nxe4, 1183 (through 3.Nc3) and 1185 (through 3.Nd2) are in one position, the heading 1172, "Main Line", with the Karpov, Classical, "after 4…Nf6" and Finnish rows under it |
| CR10 | The new heading 3900, "Advance" |
| CR11 | 1095 Caro-Kann Apocalypse Attack, trimmed: 717 master and 34,310,724 online games |
| CR12 | The six lines of the next table |
| CR13 | 1103 Hector Gambit, 3 to 5 own moves: on Black's 6th move the most-played move has 570 of 1,356 master games. 1095 Apocalypse Attack, 3 to 8: 46 master games left, 50 needed. 1117 Two Knights Attack, Mindeno Variation, Retreat Line, 4 to 10: the cap. 1141 Ulysses Gambit, 3 to 9, on online games because 7 master games were left at the start: 3,311 online games left, 4,184 needed (50 times 6,777 / 81, the typical counts at 9 own moves) |
| CR14 | 1091 and 1094, Caro-Kann Accelerated Panov Attack, both grown to 9…O-O; they differ in White's 3rd and 4th moves only |
| CR15 | 1163 unchanged with its ID, 1095 changed with its ID, 1121 merged into a route to 3900, 3900 new; 1,600 of the 1,962 rows keep an ID, 362 are new headings |
| CR16 | Two rows of the built catalog: 1163 has `master_games` 3,774, `online_games` 613,812 and `learnable` 1; the heading 3900 has `learnable` 0 and empty counts |

CR6 case 2 used Modern Defense 1031 and 1032 as its check. That pair is
right, but CR12 then drops 1032, so neither is in the built catalog; the
page uses the Panov pair instead.

CR12 on six lines, with the typical counts of
`mixed_rule_split_notraps.json`:

| Line | Own moves | Master games | Online games | Outcome |
|---|---:|---:|---:|---|
| 1163 Caro-Kann, Panov Attack, Main Line | 6 | 3,774 | 613,812 | keep |
| 1191 Caro-Kann, Martian Gambit (joke name) | 6 | 0 | 25,998 | keep |
| 1103 Caro-Kann, Hector Gambit | 3 | 2,823 | 5,610,784 | extend |
| 176 Bird Opening, Siegener Gambit | 4 | 0 | 641 | drop |
| 2348 Scotch Game, Sea-Cadet Mate | 10 | 0 | 0 | drop |
| 1111 Caro-Kann, Scorpion-Grob Gambit (joke name) | 3 | 0 | 1,068 | drop |

**Two sets of typical counts.** At 4 own moves the median master count is 77
in the analysis, a bar of 3.85 games, and 71 in the import tool, a bar of
3.55, because the tool keeps slightly different lines in its first merge
(`tool_summary.json`). Every other typical count is the same in both. The
page's figures used the analysis's values until 2026-12-23 and use the tool's
[present ones](../topics/catalog-data/catalog-data.md#unfiltered-source-not-adopted-2026-12-23) since.

## 4. Results

From the full run of 2026-12-08 with the accepted rules
(`final_summary_notraps.json`, [the full rebuild](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md#the-full-rebuild-with-the-accepted-rules-2026-12-08)
and [without the trap protection](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md#without-the-trap-protection-2026-12-08)):
the case split of CR6, the mixed CR12 at `PLAYED_SHARE` 5% and
`JOKE_SHARE` 10% with no protected line, CR13 with the online fallback,
lines that cannot reach 5 own moves dropped, CR14, then parents and
headings recomputed (CR9, CR10) with the 18 case-3b lines kept learnable.
Learnable lines are those neither dropped nor merged.

| | Whole catalog | Caro-Kann Defense | Scotch Game |
|---|---:|---:|---:|
| Learnable lines now | 1,889 | 57 | 33 |
| Merged by trim and merge (CR4 to CR8, with the case split of CR6) | 481 | 16 | 6 |
| Lines after trim and merge | 1,408 | 41 | 27 |
| Played enough, kept (CR12) | 1,015 | 24 | 23 |
| Short and played enough, extended (CR12, CR13) | 247 | 16 | 2 |
| Dropped: joke names (CR12) | 28 | 1 | 0 |
| Dropped: short and not played enough (CR12) | 22 | 0 | 0 |
| Dropped: not played enough (CR12) | 96 | 0 | 2 |
| Of the extended, using online moves | 67 | 4 | 0 |
| Dropped: cannot reach 5 own moves (CR13) | 7 | 0 | 0 |
| Merged after extension (CR14) | 7 | 1 | 0 |
| Merged when the tree is rebuilt (CR5, CR6) | 3 | 0 | 0 |
| Of those learnable, case-3b lines kept inside the tree | 18 | 0 | 0 |
| **Learnable lines after** | **1,245** | **39** | **25** |
| Median own moves of learnable lines after | 6 | 6 | 6 |
| Lines with no parent now | 945 | 36 | 8 |
| Positions reached by two move orders in the new tree | 108 | 4 | 0 |
| New headings | 364 | 14 | 5 |

Other counts:

- 82 families before, 72 after; the 10 dropped have no learnable line
  left: Amar Opening, Barnes Opening, Dresden Opening, Hungarian Opening,
  Kádas Opening, Mexican Defense, Nimzo-Larsen Attack, Sodium Attack, Van't
  Kruijs Opening, Ware Opening.
- No learnable line has fewer than 5 own moves.
- Learnable lines by own moves: 5: 357, 6: 276, 7: 210, 8: 139, 9: 108, 10: 92, 11: 27, 12: 16, 13: 14, 14: 5, 18: 1.

The per-line results are `mixed_rule_split_notraps.csv` (CR12),
`extend_online_floor0.05_drop_split_notraps.csv` (CR13, CR14) and
`cards_final_notraps.json` (the learnable lines after the tree is rebuilt);
`trees_final_notraps.json` holds the rebuilt Caro-Kann and Scotch trees.
The same run with the four traps protected, which the owner replaced, is
`final_summary.json`: 1,245 learnable lines, 4 of them under 5 own moves.

### 4.1 The earlier masters-only result (2026-12-02)

The first analysis, before the case split and the mixed CR12, from
`rebuild.json`, `classify.json` and `extend.json`. It is kept as the
evidence the owner's decisions of 2026-12-01 to 2026-12-07 were made on.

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
| `opening_lines.learnable` | 1 for a line a player can learn, 0 for a heading; a case-3b line inside the tree is learnable although lines hang below it (owner's choice of 2026-12-08) |
| `opening_lines.online_games` | Online games without bullet that reach that position, from the counts the import used (accepted by the owner on 2026-12-08) |
| `opening_lines.own_moves_added` | The player's own moves CR13 added; 0 for a line that was not extended and for a heading (2026-12-22) |
| `opening_lines.original_move_changed` | 1 when the stored last move, the opponent's, was replaced by another one (2026-12-22) |

The last two serve a tag in Learning that a project member asked for on
2026-12-22, choosing the wording "Extended +N moves", where N counts the
player's own moves. The import tool writes them, because the catalog before
the rebuild is not part of the app's database.
[App & Practice](../topics/app-practice/app-practice.md#screens-and-practice)
says where the tag shows.

**Replaces `opening_line_names`** (proposed on 2026-12-03 after the owner's
decision to keep alternative move sequences, accepted on 2026-12-07,
[section 7](#7-decisions)): every merged line keeps its full move list.

| Addition | What it stores |
|---|---|
| `opening_line_routes (family_id, moves_uci, line_id, name, eco)`, primary key `(family_id, moves_uci)` | Each merged line's own moves, name and ECO code, and the line it was merged into |

- **Identity.** A later import that meets a merged line's moves finds them
  here and maps them to the surviving `line_id`, so decision 6 keeps working
  for merged lines instead of adding them back as new lines.
- **Display and search.** The app can show "also reached by …" and find the
  old name.
- **Practice.** In case 1 the app, which plays the opponent, plays the
  line's own moves and its stored routes in turn in Repeating, without a
  second review schedule (owner, 2026-12-07). The turn comes from the
  number of the player's completed Repeating reviews of the line in
  `practice_events`: the review after `k` of them plays route `k` modulo
  the number of routes, so no column is added (owner, 2026-12-08). In cases
  2 and 3a the other order is the player's own choice and is shown, not
  tested.
- **Route turns, built on 2026-12-08** at the owner's request ("make
  Repeating play the stored routes"). `review_orders` in
  `backend/practice_controller.py` lists a line's orders: its own moves
  first, then each case-1 route by its moves. When a review starts, the
  count of the player's `session_completed` Repeating events for the line,
  a review closed early as Again included, picks order `k` modulo their
  number; the route's moves replace the line's up to the position where it
  joins, and the line's own moves follow. The session response names the
  route (`route`), and the review-complete card shows it. On the rebuilt
  catalog 33 of the 1,243 learnable lines get more than one order: 30 two
  and 3 three. Tests: `backend/tests/test_route_turns.py`. Three readings,
  proposed by the agent, were accepted by the owner on 2026-12-08
  ([section 7](#7-decisions)):
  - **Which routes belong to a line.** A route stored on the line or on a
    heading on its path, since a route merged into a heading (CR7) reaches
    every line below it and a heading is never reviewed. Routes stored on
    other lines that happen to reach a position on this line are not
    played; counting them too would give 140 lines more orders.
  - **Which routes are case 1.** Trimmed to end on an own move as CR4
    trims, the route must reach the line's position after the same number
    of plies with the family side's moves the same and in the same order.
    Of the pairs of a learnable line and a route stored on it or its
    headings, 45 qualify, which give 36 distinct orders; the others
    are cases 2, 3a or 3b, or do not end on the line (CR14's routes keep
    their moves before extension).
  - **Duplicates and sides.** Routes that differ only after they join the
    line give one order, played once per turn. A review from the side that
    is not the family's plays the line's own moves, because a route keeps
    only the family side's moves the same.

Heading rows, including new ones, are ordinary `opening_lines` rows with
children; decision 8 already makes them unlearnable. `parent_line_id` is kept
and computed by position (CR9). `moves_uci` is unique within a family:
`UNIQUE (family_id, moves_uci)` replaces the unique `moves_uci` (owner,
2026-12-08); `opening_line_routes` is keyed the same way (agent's
proposal, following that decision).

Line identity: the rebuild writes the catalog afresh. Players' existing
repertoires are not carried over (owner, 2026-12-01), so the seed's 2
`player_lines` rows and 34 `practice_events` rows are cleared at the rebuild.
After it, decision 6 applies again: later imports keep a line's `line_id`
when its moves are unchanged.

## 6. The import tool

Built on 2026-12-08 at the owner's request ("build the import tool now"),
as a tool that writes a new catalog file. The same day the owner asked to
switch the app to it, "backing up first": `backend/tempo_demo.sqlite` then held
the tool's catalog (SHA-256
`a32c2aede5181abff4a3323af724f2fa3294053c9d8655da70f49fe12209e836`
since the two extension columns of 2026-12-22,
`5f24494e93998ae17fccfc4977bbc238ac1842e3a6efdf133a27797cb4a530c2`
before), with
empty practice tables (CR15). Since 2026-12-23 the tool reads the whole opening
list, and its output is kept as `backend/catalog_data/catalog.sqlite`, the source
from which databases are switched
([catalog record](../topics/catalog-data/catalog-data.md#unfiltered-source-not-adopted-2026-12-23)). The
[capability map](../CAPABILITY_MAP.md#capabilities) lists it as `exists`.

- **Code:** [`backend/catalog_build.py`](../../backend/catalog_build.py),
  539 lines against the estimated 400; the settings and the joke list in
  [`backend/catalog_rules.py`](../../backend/catalog_rules.py), 49 lines
  against 80; tests in
  [`backend/tests/test_catalog_build.py`](../../backend/tests/test_catalog_build.py),
  143 lines against 200, 14 tests on the requirements' examples.
- **Run**, from the repository root:
  `python -m backend.catalog_build --out new_catalog.sqlite`. It reads the opening
  list, `backend/catalog_data/lichess_openings.tsv`. With
  `--source backend/catalog_data/source_catalog.sqlite`, the default until
  2026-12-23, it builds the catalog of 2026-12-08 again. A rebuilt catalog is no
  source, because the rules would apply twice.
  It reads the source read-only, refuses to overwrite an existing file and
  prints a summary; `--summary` also writes it to a file.
- **Input:** the whole opening list (owner's decision of 2026-12-23); until then the
  lines of the catalog before the rebuild (owner's decision of 2026-12-07).
- **Counts:** `backend/catalog_data/masters.json` and
  `backend/catalog_data/online.json` (online games without bullet), copied from
  the rebuild analysis's caches and extended on 2026-12-23 to 5,524 and 3,255
  positions for the whole list; a missing
  position stops the build unless `--fetch` is given, and online counts
  then need a personal Lichess token.
- **Steps:** CR1 to CR16 in the order of section 3, the case split of CR6
  applied in the first merge, a second merge (CR5 to CR7) on the lines
  after extension, then parents and headings by position.
- **Output:** `opening_families`, `opening_lines` and `opening_line_routes`
  (section 5); headings, new ones included, have `learnable` 0 and their
  counts are empty when the counts files have no entry for their position
  (702 of the 719 headings).
- **Dependency:** the `chess` package, 1.11.2 here, added to
  `backend/requirements.txt` with the owner's approval of 2026-12-08.

**Against the analysis** (`tool_summary.json` in the
[rebuild analysis](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md),
the same counts files): 72 families, the same ten dropped; 1,406 lines after
trim and merge instead of 1,408; 1,243 learnable lines instead of 1,245,
median 6 own moves, none under 5; the same drops (28 joke names, 22 short,
96 not played enough, 7 unable to reach 5 own moves) and merges after
extension (7 and 3); 362 new headings instead of 364; 16 learnable lines with
lines below them, the case-3b lines inside the tree. The small differences
come from applying the case split in the first merge, where the analysis
merged every case and restored the case-3b lines afterwards. 450 merged
lines are stored as routes; 43 merged lines are not, because the line they
merged into was dropped later or their moves are a row of their own.

## 7. Decisions

Each with its date, who decided, the words and the known weakness.

- **Masters counts are the data source.** 2026-12-01, the owner: "master's
  data is currently enough". Weakness: online traps are undercounted
  (CR11).
- **Joke lines handled.** 2026-12-01, the owner, asking for the counts: "yes,
  fetch the Lichess game counts, but also care for joke lines". The joke list
  itself is the agent's; the owner accepted it on 2026-12-08, see below.
- **Four online traps protected.** 2026-12-01, the owner: "yes, protect
  those". Weakness: chosen by judgement, not data; they stay short.
  Replaced on 2026-12-08, see below.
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

- **Stored routes are played in turn.** The owner, asked how the app picks
  among a line's case-1 routes when it plays the opponent in Repeating:
  "Take turns, so each stored order gets played over time. I think this is
  the best solution". Weakness: one review tests one order, so an order
  comes back only every few reviews.
- **Short lines extend along online moves where master games run out.**
  Asked how to extend the 46 short lines the mixed CR12 would keep but
  whose positions have too few master games for CR13, the owner chose
  "Extend along online moves" over dropping them. Weakness: online main
  moves can be club favourites that strong players avoid, so such a line
  may teach a dubious continuation.
- **The mixed CR12 is accepted as tested.** 2026-12-08, the owner, asked
  to accept 5% for every line, 10% for joke names and the same bar below
  the extension floor: "Accept as tested". It replaces the masters-only
  CR12 and its "kept for review" outcome. Weakness: the typical counts are
  medians of this catalog's own lines, so the bar moves when the catalog
  changes, and online counts change as games are played.
- **A short line that cannot reach 5 own moves is dropped.** 2026-12-08,
  the owner, on the 7 lines that pass the mixed CR12 on a few master games
  but cannot be extended in either database: "Drop them". Only the four
  protected traps stayed under 5 own moves, until their protection was
  removed the same day. Weakness: a line can be played
  enough to keep and still be dropped because its next positions split
  between many replies.

- **The agent's remaining recommendations are accepted.** 2026-12-08, the
  owner: "i accept your recommandation on every point 4 which I didn't
  quite understand", on the agent's list of five open points; point 4,
  how the turn among stored routes is kept, stays open. Accepted: the
  joke-word list in `classify.py` as it is; the generated heading names as
  they are, without a person's review; the changes to catalog decisions 6
  to 8, by the owner, with no separate team confirmation asked; the
  `online_games` column; and `SHORT_OWN_MOVES` at 5 own moves. Weakness:
  the joke list and the heading names were written by the agent and read
  by no person, so a wrong word or an odd name reaches the catalog.

- **The turn among stored routes comes from the count of reviews.**
  2026-12-08, the owner chose "Count reviews" over storing a counter in
  `player_lines`. Weakness: if a line's practice history is cleared, its
  turns start again from the first route.

- **Case-3b lines stay learnable inside the tree.** 2026-12-08, the
  owner: "Keep them learnable", on the 18 case-3b lines whose end lies on
  another learnable line's route (16) or on the same position (2), which
  parents by position (CR9) would make inner nodes that decision 8 does not
  let a player learn. Decision 8 gains this exception. Weakness: the tree
  no longer tells learnable lines from headings by leaves alone; the
  catalog must mark these lines, which the `learnable` column does (section 5).

- **Moves are unique per family.** 2026-12-08, the owner chose "Unique per
  family" for the four pairs of rows in different families whose moves are
  identical after trimming. `UNIQUE (family_id, moves_uci)` replaces the
  unique `moves_uci`, and a line's identity (decision 6, CR15) is its
  family and moves. Weakness: one position can be two learnable lines with
  two review schedules for a player who learns both families.

- **Families with no learnable line are dropped.** 2026-12-08, the owner:
  "Drop them", on the ten families the full run leaves with no learnable
  line: Amar Opening, Barnes Opening, Dresden Opening, Hungarian Opening,
  Kádas Opening, Mexican Defense, Nimzo-Larsen Attack, Sodium Attack,
  Van't Kruijs Opening and Ware Opening. 72 families remain. Weakness: a
  player cannot start those openings at all, and a player whose first move
  is one of them gets no line for it.

- **No line is protected; the four traps are extended.** 2026-12-08, the
  owner, after asking whether any line is under 5 own moves: "can you
  lengthen them to be at least 5 moves, perhaps by eliminating the
  protection as we now have online games loaded". The four traps go
  through CR12 like any line; online games play them enough, and CR13
  extends each to 5 own moves or more, so no learnable line is under 5.
  This replaces the protection of 2026-12-01. Weakness: the lines now go
  past the trap's point along the most-played moves, three of them along
  online moves, so they teach how club games continue, not a refutation.

- **The import tool is built as a tool that writes a new file.** 2026-12-08,
  the owner: "build the import tool now", then chose, of the agent's
  options, to install the `chess` package and add it to the requirements,
  a `learnable` column on `opening_lines` and a tool that writes a new
  catalog file without switching the app. Weakness: the app still reads
  `backend/tempo_demo.sqlite` with today's schema; switching it is a
  separate step.

- **The app is switched to the rebuilt catalog, backing up first.**
  2026-12-08, the owner: "switch the app to the new catalog, backing up
  first", then chose to switch first and build the route turns of
  Repeating as the next step. The database before the switch is backed up
  outside the repository and kept in it as
  `backend/catalog_data/source_catalog.sqlite`; an older database the
  backend opens is upgraded to the new columns without losing data.
  Weakness: the demo database's practice data is cleared, and an older
  database keeps its old lines until it is replaced.

- **The three readings of the route turns are accepted.** 2026-12-08, the
  owner, on the agent's readings in section 5 (routes stored on the line
  or a heading on its path; case 1 checked where the route joins the line;
  one turn per distinct order and the line's own moves from the other
  side): "Accept all three". Weakness: routes stored on other lines that
  reach a position on this line are not played, so their order is tested
  only through the line they are stored on.

- **The source is the whole opening list, and the app is switched to its
  catalog.** 2026-12-23, the owner: "I want to eliminate the original length
  filter and apply the grouping that is curerntly applied and then the rebuild";
  after reading the 262 new learnable lines, "Drop those 37"; then "Switch the
  app". It replaces the source decision of 2026-12-07 ("we keep the current opening
  database"). The rule values are unchanged. Weakness: CR12's bar at 3 own moves
  falls so low that one master game passes it, and the 37 dropped lines are a list
  that has to be read again when counts or rules change.

- **The sides of the new families are accepted.** 2026-12-23, the owner, told that
  the switch accepts the recorded sides, four less certain ones included, asked
  for no change. The four: East Indian Defense and Wade Defense are Black; King's
  Knight Opening and Yusupov-Rubinstein System are White. Weakness: the game
  evidence for these four says `both`
  ([sides](../topics/catalog-data/catalog-data.md#unfiltered-source-not-adopted-2026-12-23)).

- **Holders of 451 and 1235 are simply asked the new moves.** 2026-12-23, the owner:
  "Yes, just ask". One to three own moves of 429 and 1260 come up in the next
  review without being taught first. Rejected: listing the line under "To relearn"
  first. Weakness: a player can fail on a move the app never showed, and can now
  hold two own moves for one position: 429 plays 3.Nf3 where 404, 417, 420 and 427
  play 3.g3, and 1260 plays 3…e5 where 17 Smith-Morra lines play 3…dxc3.

- **The default suggestions keep the catalog order.** 2026-12-23, the owner: "Keep
  it as built". Measured for a new player who takes every suggestion: 402 lines are
  offered, 76 of them lines that came back, and 21 earlier lines no longer are, the
  London System (2949, 4,401 master games) among them. Rejected: earlier lines
  first, which offers 411 lines and loses none of the 21. Weakness: a line's ID,
  which is its place in the Lichess list, decides which of two clashing lines is offered.

- **The 27 openings new to the app stand at the end of Specialist.** 2026-12-23, the
  owner: "Put in Specialist". Their order inside the group, most online games first,
  is the agent's choice (`frontend/src/data/openingDifficulty.json`). Weakness:
  nobody has judged how hard each one is.

- **All main lines stay.** 2026-12-23, the owner: "Keep all as now", also for the
  Elephant Gambit (2164) and the Mikenas Defense (526), where a change was proposed.
  Weakness: those two end on positions without a master game; 2162 and 525, the
  lines the rule would name, have 35 and 31
  ([main lines](../topics/learning-redesign/evidence/main-lines/main-lines.md#the-catalog-of-2026-12-23)).

## 8. Open questions

- Settled on 2026-12-08: section 4 and the drawn trees first showed the
  masters-only CR12 and now show the full run with the accepted rules. The mixed
  rule's first whole-catalog effect (1,226 learnable lines, median 6 own moves)
  is in the [analysis](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md#attempt-5-dropping-lines-that-cannot-reach-5-own-moves-2026-12-08),
  without recomputed headings.
- The full run with the accepted rules (2026-12-08,
  [analysis](../topics/catalog-data/evidence/rebuild-analysis/rebuild-analysis.md#the-full-rebuild-with-the-accepted-rules-2026-12-08))
  found three conflicts the rules do not settle. The first is answered
  (section 7): the 18 case-3b lines stay learnable, 1,245 in all; moves
  are unique per family; and the ten families left with no learnable line
  are dropped, which leaves 72 families. No design choice is open; section 4
  holds the result.
- Repeating plays a line's case-1 routes in turn, counted from completed
  reviews (decided, section 7): built on 2026-12-08, and the owner
  accepted the agent's three readings of it the same day (section 7).
- Mapping a merged line's moves on a later import (second half of CR15,
  accepted on 2026-12-07) was found missing and built on 2026-12-22; CR15
  in [section 3.8](#38-identity-and-output) holds the behavior and the check.
