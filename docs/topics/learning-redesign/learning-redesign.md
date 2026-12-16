# Batching

This record holds what a batch is, the rule that keeps a batch learnable
(rule 3), its recommended size, which line is an opening's main line, the
order in which batches are suggested and how the player adjusts a batch. The
page [Batching](index.md) explains it for people. Terms are those of the
[Learning overview, section 2](../learning-why/learning-why.md#2-terms).

## 1. Status

**Accepted future specification, not implemented (2026-12-09).** The app does
not work this way yet; acceptance and scope are in the
[Learning overview, section 1](../learning-why/learning-why.md#1-status).
The per-opening main-line list (section 5) is research evidence, not app
behaviour.

## 2. Batch

R1. Learning teaches a **batch**: a set of learnable lines of one opening,
studied together in study sessions
([Studying](../learning-study/learning-study.md)). Batches exist only in
Learning; after a batch has finished studying, Repeating reviews each of its
lines on its own.

## 3. Rules every batch follows

- **One own move per position** (R2, strongly recommended since 2026-12-16,
  not a hard constraint) and **any number of opponent moves** (R3):
  [Opening tree, sections 3 and 4](../learning-opening-tree/learning-opening-tree.md#3-rule-1-one-own-move-per-position).
- **No gaps** (R4). A line can be added only when all moves before its new
  part are learned or in the same batch.

No gaps always holds, because a line with missing earlier moves cannot be
learned or played from the start. One own move per position (R2) and the
batch size (section 4) are recommendations with a warning, not hard blocks.

**Joining branches** (2026-12-09, "Teach the joining branch"). Rule 1 compares
boards, so an opponent move can lead, by another move order, to a board the
player has already learned or has in the batch. The walk then teaches it as a
short **joining branch**:

- only the new own moves up to the join are learned and counted; from the
  joined board on, the line is in known moves;
- a joining branch is not a catalog line; it is built from the catalog's
  moves, and its candidates come from the catalog's lines and routes
  (`opening_line_routes`) that pass through the joining move;
- example: in the Caro-Kann, `3.Nc3 dxe4 4.Nxe4` reaches the main line's
  board after `3.Nd2 dxe4 4.Nxe4` (line 1193); the branch adds one own move,
  `3...dxe4` at the new board after `3.Nc3` (section 12).

Once learned, a joining branch gets its own review schedule in Repeating as
a short line: the moves up to the join (2026-12-10, "Own line").

A catalog line through the joining move whose own move at the joined board
differs from the known one is not kept (rule 1): all four learnable Caro-Kann
lines through `3.Nc3` play `4...Nf6` or `4...Nd7` where the main line has
`4...Bf5`.

## 4. Recommended size

R5. A suggested batch adds about `BATCH_CAP` new own moves; starting value 15,
tunable (Bogdan, 2026-12-01, one value instead of the range 12 to 15).

- Opponent moves do not count; own moves already learned do not count.
- An own move shared by several lines of the batch counts once. Since a
  position is the board, an own move at a board reached by two move orders
  also counts once ([Opening tree, section 3](../learning-opening-tree/learning-opening-tree.md#3-rule-1-one-own-move-per-position)).
- The player may go over it: the counter turns to a warning colour and the
  app warns once that a bigger batch brings more reviews; it never blocks
  (Bogdan, 2026-12-07, "keep it a warning").
- Whether 15 is a good value is checked by the simulator (W5); no memory
  research gives a number for chess.

## 5. Main line

`MAIN_LINE`: each opening has one main line, the line batch 1 starts from.
The rule is "Book, then masters" (Priyaaaanshu, 2026-12-09):

1. **Book main line.** Where public references agree on the opening's main
   line and it is in the catalog, that line. When the catalog has only part
   of it, the longest learnable catalog line along it.
   This rule decides 19 of the 72 openings (17 where references agree, 2
   where the catalog has only part of the line).
2. **Rival book lines.** Where references name rival main lines, the rival
   that masters play most.
   This rule decides 17 openings.
3. **Masters.** Otherwise (no book main line, or one not in the catalog), the
   line masters play most: from the opening's start, at each split take the
   move with the most master games, to the end of a learnable line.
   This rule decides the other 36 openings (11 whose book line is not in
   the catalog, 25 with no book main line). Where the cache had no count, new
   answers from the public masters explorer were used and stored with the
   evidence.

The list per opening, its sources and the count per rule are kept in
[`evidence/main-lines/main_lines.csv`](evidence/main-lines/main_lines.csv)
with its record [`evidence/main-lines/main-lines.md`](evidence/main-lines/main-lines.md).
The team may override any opening's main line there.

Catalog fact, measured on 2026-12-09 by a read-only query of
`backend/tempo_demo.sqlite` (the catalog rebuilt on 2026-12-08: 72 families,
1,962 lines, 1,243 learnable): a line named "Main Line" exists in 18 of the
72 families, and in all 18 at least one such line is learnable. A catalog
name alone therefore does not give every opening a main line.

## 6. Batch order: default, depth first

R7. **Candidate.** An opponent move not yet covered, at a position the player
has learned or has in the batch. Its cost is the number of new own moves to
the end of its line, or to the join for a joining branch (section 3).

**Own move where the player has chosen none.** The plan's R7 says the cost
follows "the player's chosen own moves and, where none is chosen, the own
move of the catalog line the candidate belongs to (the most popular own move
under the R8 option)". So at a split off the main line where the player has
no own move yet, the default walk keeps the own move of the candidate's
catalog line, and the popularity option keeps the most popular own move.
When several catalog lines pass through the candidate, the walk reaches them
in its own order and keeps the own move of the first; this reading is the
record author's (the plan does not say which line), and it is how the
worked examples are computed (section 12).

R8, default (Bogdan, 2026-12-07: "start with the main line and basic depth
first search, to keep it simple for now, leave the popularity version as an
option for the user"):

- Batch 1 starts with the opening's main line (section 5), to the end of its
  line. A main line with more than `BATCH_CAP` new own moves is split over
  batches.
- Then candidates are taken in the order of a pre-order depth-first walk of
  the opening's tree from the main line: after a branch is finished, the walk
  goes back to the nearest opponent turn with an uncovered move. Children of
  one position are walked with the main line's move first; then, at a split
  where the opponent chooses, the reply masters play most is walked first
  (2026-12-09, "Most-played first"). The counts are the masters per-move
  counts the main-line rule uses (section 5): the masters cache of the catalog
  rebuild (`docs/topics/catalog-data/evidence/rebuild-analysis/masters.json`)
  plus the positions fetched from the public Lichess masters explorer for the main-line evidence and, for every split
  of the worked examples where the cache misses a catalog move, by `main_lines.py --fetch-splits`
  (`evidence/main-lines/masters_extra.json`, 2026-12-09). Where no count exists for a reply, catalog order decides.
- Every batch, batch 1 included, is filled in this order up to about
  `BATCH_CAP` new own moves; when the next candidate would go over, the
  suggestion stops there (suggested, not agreed; section 11).
- The walk needs no W1 counts: it uses only the masters counts above, which
  exist today.

Each new line leaves from moves just learned or in the batch, so rule 3 holds
along the walk.

## 7. Batch order: popularity option

A player setting, off by default: candidates by reach after the main line.
Specified in [How popularity is measured, section 4](../learning-popularity/learning-popularity.md#4-the-popularity-option).

## 8. Adjusting a batch on the tree

R9. The app prepares the next batch of an opening only when the player asks
for it ("Learn a new batch" in the opening's Show lines view,
[Repertoire, section 5](../learning-repertoire/learning-repertoire.md#5-learn-a-new-batch));
only then is it shown on the opening's tree. The Repertoire screen suggests no
new batch (Bogdan, 2026-12-07). The app never prompts the player to learn.

- The player may swap an own move, add another own move in the same position
  (with a warning, since one own move per position is a strong suggestion
  rather than a hard constraint), add or drop opponent moves, and stop,
  always without leaving a gap (rule 3). A line that would leave a gap cannot
  be added.
- Going over `BATCH_CAP` brings a warning only (section 4).
- This holds for every batch, batch 1 included: starting with the main line
  is a suggestion (Bogdan, 2026-12-01: "starting with the main line should be
  a suggestion"). "Back to the suggestion" restores the app's batch.

R10. Inside an opening, Learning and the repertoire show the opening from the
family side as a tree in the style of the Show lines view: the shared start
on the left, branches to the right, learned lines with their pass chance, the
rest grey. The prepared batch appears on it only after "Learn a new batch",
and the player adjusts the batch there; a panel beside the tree lists the
suggested lines, the own moves that can be swapped and a counter of new own
moves against `BATCH_CAP`. The drawing with who chooses at each split is an
explanation, not the screen (Bogdan, 2026-12-07; a block-shaped branch map
proposed the same day was not taken). On narrow screens the tree gives way to
a list ([Repertoire, section 4](../learning-repertoire/learning-repertoire.md#4-show-lines)).

## 9. Why the app suggests batches

Three ways of choosing a batch were compared against what a batch must do
(assessment, not measured):

| Need | Main line, then depth first (default) | By popularity (option) | Player chooses every line |
|---|---|---|---|
| Prepare for what the player will face | Partly: main line first, then nearby branches, common or rare | Yes: most-reached positions first | Only if the player knows their opponents |
| Keep each batch close to what is known | Yes: every branch leaves from moves just learned | Mostly: it may jump to another part of the opening | Depends on the player |
| Work for a beginner with no history | Yes | Yes | Only with outside help |
| Work with data the project has now | Yes: the catalog's lines are enough | Needs game counts per position (W1) | Needs no data |

Verdict: the default walk, because it works with today's data and keeps each
batch close to what is known; popularity is a setting once W1 exists. In
every order the player can change the batch within the rules.

## 10. Decisions

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-12-01 | Bogdan (owner) | (agreed in chat) | `BATCH_CAP` one value, 15, instead of 12 to 15 | Not measured; W5 checks the review load |
| 2026-12-01 | Bogdan (owner) | "starting with the main line should be a suggestion" | Batch 1 can be changed like any batch | — |
| 2026-12-07 | Bogdan (owner) | "keep it a warning" | The size is a recommendation with a warning | Bigger batches can bring more reviews than a player keeps up with |
| 2026-12-07 | Bogdan (owner) | "start with the main line and basic depth first search, to keep it simple for now, leave the popularity version as an option for the user" | Default order depth first; popularity an option | The default may teach a rare branch before a common one |
| 2026-12-07 | Bogdan (owner) | (agreed in chat) | Next batch prepared only on request; tree of the Show lines view is the screen (R9, R10) | Large openings not designed (section 11) |
| 2026-12-09 | the project member (Git author Priyaaaanshu) | "Most-played first" | In the default walk, the opponent reply masters play most is walked first; catalog order where no count exists | Counts come from the masters explorer as of 2026-12-01 (cache) and 2026-12-09 (fetched splits) and change as its database grows; a split with no count anywhere still falls back to catalog order |
| 2026-12-10 | the project member (Git author Priyaaaanshu) | "Own line" | A learned joining branch is reviewed in Repeating as its own short line, the moves up to the join | One more short line in daily reviews |
| 2026-12-09 | the project member (Git author Priyaaaanshu) | "Teach the joining branch" | An opponent move that reaches a known or batched board by another move order is taught as a short joining branch: only the new own moves up to the join count | The team must build branches that are not catalog lines; W2's batch builder needs board matching |
| 2026-12-09 | Priyaaaanshu (team member) | "Book, then masters" | Main-line rule of section 5 | References are Wikipedia and Lichess opening names, not MCO, NCO or ECO themselves; the book line can differ from what is played most today (Caro-Kann: book Classical, Advance most played); a book line can run past the catalog (Alekhine) |

## 11. Open items

Kept in the [plan, section 5](../../open/learning-repeating-redesign.md#5-not-agreed-yet):
filling a batch (stop at the next candidate that goes over, or skip to a
smaller one); what "catalog order" is where neither the cache nor a fetched
explorer answer has a masters count (no split of the worked examples needs
it); which catalog
line's own move the walk keeps when several pass through a candidate
(section 6); how a joining branch is shown on the tree and in reviews; how an
opening
with hundreds of lines stays readable (R10); the daily review load of a batch
(W5).

## 12. Worked examples

Computed on 2026-12-09 from the rebuilt catalog (`backend/tempo_demo.sqlite`,
read only) with the rules of sections 3 to 6, `BATCH_CAP` 15, main lines from
[`main_lines.csv`](evidence/main-lines/main_lines.csv), masters counts from
the sources named in section 6, and one choice this record leaves open:
stopping (not skipping) at the first candidate that goes over (section 11). Every White
split of both openings' learnable lines has a masters count, so catalog order
decides none of the splits below. The page's figures compute these numbers
with [`learning_figures.py`](learning_figures.py) (`check_walks` asserts
them). Each later batch starts with the candidate that stopped the one before.
These are design arithmetic on catalog data, not measurements.

**Alekhine Defense** (Black; main line 1005, Modern Variation, Flohr
Variation, `1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.Nf3 Bg4 5.Be2 c6`).

| Walk order | Line | New own moves |
|---|---|---|
| 1 | 1005 Modern, Flohr (main line) | 5 |
| 2 | 1008 Modern, Vitolins Attack (`5.c4`) | 1 |
| – | 1000 Keres, 1001 Larsen, 1002 Larsen-Haakert, 1003 Schmid | not kept: rule 1, they play another 4th move where batch 1 has `4...Bg4` |
| 3 | 986 Exchange, Voronezh (`4.c4 Nb6 5.exd6 cxd6 6.Nc3 g6 7.Be3`) | 5 |
| 4 | 985 Exchange, Karpov (`7.h3`) | 4 |
| | **Batch 1** | **5 + 1 + 5 + 4 = 15** |

- The Karpov adds 4, not 5: its own moves up to `6...g6` are the Voronezh's;
  `7...Bg7` counts again because after `7.h3` it is played on another board
  than after `7.Be3`.
- The next candidate in walk order is the Cambridge Gambit (988,
  `4.c4 Nb6 5.f4 g5`, 1 new own move): 15 + 1 = 16 would go over, so the
  suggestion stops at 15. Adding it anyway makes 16 of 15, with the warning
  of section 4.
- Batch 2: 988 Cambridge Gambit 1, 996 Alekhine Gambit 1 (`4.c4 Nb6 5.Nf3
  Bg4`; it ends on the Vitolins Attack's final board), 958 Hunt, Matsukevich
  Gambit 4, 959 Hunt, Mikenas Gambit 3, 960 Kmoch 3 = 12 (the next, 971
  Spielmann Gambit, 4, would make 16). Batch 3: 971 Spielmann Gambit 4, 970
  Scandinavian, Myers Gambit 3 = 7. The other Four Pawns lines (989, 990,
  991, 993, 994) are not kept: rule 1, they play another 5th move where batch
  2 has `5...g5`.
- Masters counts at the White splits the walk passes (games): after
  `2...Nd5` `3.d4` 15,505, `3.c4` 1,754, `3.Bc4` 99; after `3...d6`
  `4.Nf3` 9,867, `4.c4` 4,596; after `4...Bg4` `5.Be2` 3,196, `5.c4` 47;
  after `4.c4 Nb6` `5.exd6` 4,034, `5.f4` 1,497, `5.Nf3` 125; after
  `6...g6` `7.Be3` 1,148, `7.h3` 205; after `1...Nf6` `2.e5` 18,573,
  `2.Nc3` 2,753.

**Caro-Kann Defense** (Black; main line 1193, Classical Variation, Lobron
System, through `3.Nd2 dxe4 4.Nxe4 Bf5`).

| Batch | Candidates in walk order (new own moves) | Total |
|---|---|---|
| 1 | 1193 Classical, Lobron System, main line (12); 1191 Martian Gambit, `5.Ng5` (2) | 14 |
| 2 | 1128 Advance, Van der Wiel Attack, `3.e5 Bf5 4.Nc3` (4); 1130 Advance, Short, `4.c3` (2); joining branch `3.Nc3 dxe4 4.Nxe4` (1); 1154 Panov Attack, Modern Defense, Mieses Line (4); 1152 Panov Attack, Modern Defense, Carlsbad Line (1); 1147 Exchange, Rubinstein (2) | 14 |
| 3 | 1145 Exchange (2); 1135 Maróczy Gambit, `3.f3` (3); 1138 Mieses Attack, Landau Gambit, `3.Bd3` (3); 1141 Ulysses Gambit, `3.Nf3` (7) | 15 |
| 4 | 1103 Hector Gambit, `2.Nc3` (4); 1109 Scorpion-Horus Gambit (3); 1100 Endgame, `2.Nf3` (5) | 12 |
| 5 | 1095 Apocalypse Attack (6); 1093 Accelerated Panov Attack, Pseudo-Scandinavian, `2.c4` (9) | 15 |
| 6 | joining branch `2.c4 d5 3.cxd5 cxd5 4.exd5` (1); 1097 Breyer, Stein Attack, `2.d3` (6); 1105 Hillbilly Attack, Schaeffer Gambit, `2.Bc4` (8) | 15 |

- Batch 1 stops at 14: the next candidate, 1128 (4 new own moves), would
  make 18.
- Masters counts after `1.e4 c6`: `2.d4` 89,940, `2.Nc3` 8,182, `2.Nf3`
  5,598, `2.c4` 4,408, `2.d3` 2,710, `2.Bc4` 21 games. After `2.d4 d5`:
  `3.e5` 34,936, `3.Nc3` 20,890, `3.exd5` 17,742, `3.Nd2` 11,940, `3.f3`
  2,639, `3.Bd3` 28, `3.Nf3` 6. So the walk takes White's third moves as
  `3.Nd2` (main line), `3.e5`, `3.Nc3`, `3.exd5`, `3.f3`, `3.Bd3`, `3.Nf3`,
  and White's second moves as `2.d4` (main line), `2.Nc3`, `2.Nf3`, `2.c4`,
  `2.d3`, `2.Bc4`.
- With the joining branch (section 3), `3.Nc3 dxe4 4.Nxe4` costs 1 new own
  move (`3...dxe4`) and comes second of White's six other third moves, after
  the branch of `3.e5`, in batch 2. The four catalog lines through `3.Nc3`
  (1167, 1175, 1177, 1183) are not kept, and neither are the main-line-board
  alternatives `4...h6` (1178) and `4...Nd7` (1180, 1182, 1185, 1186).
- The second joining branch, `2.c4 d5 3.cxd5 cxd5 4.exd5` (1 new own move,
  `3...cxd5`), reaches the board of 1093 after `3.exd5 cxd5 4.cxd5`, where
  1093 plays `4...Qxd5`; 1094 Van Weersel Attack plays `4...Nf6` there and is
  not kept.
- Other lines not kept (rule 1): 1194 Classical, Seirawan; 1129 Advance, Van
  der Wiel Attack, Dreyev Defense; 1153, 1155, 1156, 1158, 1159, 1162, 1163
  (Panov lines after `3.exd5`); 1116, 1117 (Two Knights Attack, Mindeno).

**Ruy Lopez** (White; main line 2854, Closed, Chigorin Defense, Panov
System; 86 learnable lines), recomputed on 2026-12-10 the same way.

| Walk order | Line | New own moves |
|---|---|---|
| 1 | 2854 Closed, Chigorin Defense, Panov System (main line) | 13 |
| 2 | 2851 Closed, Chigorin, Yugoslav System | 2 |
| | **Batch 1** | **13 + 2 = 15** |

- The next candidate in walk order is 2853, Closed, Chigorin Defense, 1 new
  own move: 16 would go over, so the suggestion stops at 15.
