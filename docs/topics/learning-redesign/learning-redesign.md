# Batching

This record holds what a batch is, the rule that keeps a batch learnable
(rule 3), its recommended size, which line is an opening's main line, the
order in which batches are suggested and how the player adjusts a batch. The
page [Batching](index.md) explains it for people. Terms are those of the
[Learning overview, section 2](../learning-why/learning-why.md#2-terms).

## 1. Status

**Accepted (2026-12-09), mostly implemented since 2026-12-15** (`9fae912`):
the default batches, the size warning and adjusting a batch on the tree. Not
as specified: the app blocks a second own move at one position, a joining
branch gets no reviews, and the popularity order is not built; acceptance, scope
and the list of differences are in the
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
   where the catalog has only part of the line). The 29 openings the catalog
   gained on 2026-12-23 were not looked up in references; rule 3 names their
   main lines ([record](evidence/main-lines/main-lines.md#the-catalog-of-2026-12-23)).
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
name alone therefore does not give every opening a main line. Since 2026-12-23 it is
19 of the 101 families; in 18 of them such a line is learnable, in the Vienna Game
it is a heading.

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
- Then candidates are taken in the order of a basic pre-order depth-first walk
  of the opening's tree from the main line: after a branch is finished, the
  walk goes back to the nearest opponent turn with an uncovered move. Children
  of one position are walked with the main line's move first, then in catalog
  order (lowest `line_id` through the move).
- Every batch, batch 1 included, is filled in this order up to about
  `BATCH_CAP` new own moves; when the next candidate would go over, the
  suggestion stops there (suggested, not agreed; section 11).
- The walk works from the catalog's lines alone and needs no game counts.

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
| 2026-12-16 | Bogdan (owner) | (direction recorded in the [worklog](../../worklog.md)) | Sibling branches in the default walk follow catalog order, lowest `line_id` first; this reverses "Most-played first" of 2026-12-09 | The default may teach a rare branch before a common one |
| 2026-12-10 | the project member (Git author Priyaaaanshu) | "Own line" | A learned joining branch is reviewed in Repeating as its own short line, the moves up to the join | One more short line in daily reviews |
| 2026-12-09 | the project member (Git author Priyaaaanshu) | "Teach the joining branch" | An opponent move that reaches a known or batched board by another move order is taught as a short joining branch: only the new own moves up to the join count | The team must build branches that are not catalog lines; W2's batch builder needs board matching |
| 2026-12-09 | Priyaaaanshu (team member) | "Book, then masters" | Main-line rule of section 5 | References are Wikipedia and Lichess opening names, not MCO, NCO or ECO themselves; the book line can differ from what is played most today (Caro-Kann: book Classical, Advance most played); a book line can run past the catalog (Alekhine) |

## 11. Open items

Kept in the [plan, section 5](../../open/learning-repeating-redesign.md#5-not-agreed-yet):
filling a batch (stop at the next candidate that goes over, or skip to a
smaller one); which catalog
line's own move the walk suggests when several pass through a candidate
(section 6); how a joining branch is shown on the tree and in reviews; how an
opening
with hundreds of lines stays readable (R10); the daily review load of a batch
(W5).

## 12. Worked examples

Computed from the catalog of 2026-12-08 (since 2026-12-23 read from
`backend/catalog_data/catalog_2026-12-08.sqlite`)
with the rules of sections 3 to 6 (basic depth-first search in catalog order),
`BATCH_CAP` 15, main lines from [`main_lines_2026-12-09.csv`](evidence/main-lines/main_lines_2026-12-09.csv), and one
choice this record leaves open: stopping (not skipping) at the first candidate
that goes over (section 11). [`learning_figures.py`](learning_figures.py)
(`check_walks`) asserted them until 2026-12-23; since then the page's figures and
that check use the catalog the app reads, described next.
Each later batch starts with the candidate that stopped the one before. These
are design arithmetic on catalog data, not measurements.

**In the catalog the app reads since 2026-12-23** the first batches of all three
openings are the same, and later ones change where lines came back: Alekhine
Defense batch 3 is 962 (4), 969 (4), 970 (3) and 971 (3), 14 in all; Caro-Kann
Defense batch 2 is 1122 (6), 1135 (3) and 1138 (3), 12 in all, and lines 1128 and
1130 are left out because 1122 plays another third move against `3.e5`. The app
suggested these on 2026-12-23; `backend/tests/test_learning_batches.py` asserts both
batches. In the Alekhine Defense the suggestion also leaves out 966 (`2...Ne4`) and
997 (`3...b5`), next to the four lines after `4.Nf3`. The later Caro-Kann batches:

| Batch | Candidates in walk order (new own moves) | Total |
|---|---|---|
| 3 | 1141 (7), 1145 (3), 1147 (2), 1152 (3), as before | 15 |
| 4 | 1154 (1); joining branch `3.Nc3 dxe4 4.Nxe4` (1); 1092 Accelerated Panov Attack, Open Variation, `2.c4 e5` (9) | 11 |
| 5 | 1095 Apocalypse Attack (7); 1100 Endgame (4) | 11 |
| 6 | 1097 (6), 1103 (4), 1109 (3), as before | 13 |
| 7 | 1105 (8), as before | 8 |

The same happens elsewhere, because at a split the walk takes the lowest line ID
first and a line that came back can have a lower one. For a new player who takes every batch as suggested, the
72 earlier openings gave 348 lines and give 370 now; 21 of the 348, in 10
openings, are no longer among them. A player can still add them by hand. Counted
on 2026-12-23 with `Opening.suggest` in `backend/batches.py` on both catalogs and
their walks.

**Alekhine Defense** (Black; main line 1005, Modern Variation, Flohr
Variation, `1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.Nf3 Bg4 5.Be2 c6`).

| Walk order | Line | New own moves |
|---|---|---|
| 1 | 1005 Modern, Flohr (main line) | 5 |
| 2 | 1008 Modern, Vitolins Attack (`5.c4`) | 1 |
| – | 1000 Keres, 1001 Larsen, 1002 Larsen-Haakert, 1003 Schmid | skipped in default suggestion: they play another 4th move where batch 1 suggests `4...Bg4` |
| 3 | 985 Exchange, Karpov (`4.c4 Nb6 5.exd6 cxd6 6.Nc3 g6 7.h3`) | 7 |
| 4 | 986 Exchange, Voronezh (`7.Be3`) | 2 |
| | **Batch 1** | **5 + 1 + 7 + 2 = 15** |

- The Voronezh adds 2, not 5: its own moves up to `6...g6` are already in the
  Karpov; `7...Bg7` counts again because after `7.Be3` it is played on another
  board than after `7.h3`.
- The next candidate in walk order is the Cambridge Gambit (988,
  `4.c4 Nb6 5.f4 g5`, 1 new own move): 15 + 1 = 16 would go over, so the
  suggestion stops at 15. Adding it anyway makes 16 of 15, with the warning
  of section 4.
- Batch 2: 988 Cambridge Gambit 1, 996 Alekhine Gambit 1 (`4.c4 Nb6 5.Nf3
  Bg4`; it ends on the Vitolins Attack's final board), 958 Hunt, Matsukevich
  Gambit 4, 959 Hunt, Mikenas Gambit 3, 960 Kmoch 3 = 12 (the next, 970
  Scandinavian, Myers Gambit, 4, would make 16). Batch 3: 970 Scandinavian,
  Myers Gambit 4, 971 Spielmann Gambit 3 = 7.

**Caro-Kann Defense** (Black; main line 1193, Classical Variation, Lobron
System, through `3.Nd2 dxe4 4.Nxe4 Bf5`).

| Batch | Candidates in walk order (new own moves) | Total |
|---|---|---|
| 1 | 1193 Classical, Lobron System, main line (12); 1191 Martian Gambit, `5.Ng5` (2) | 14 |
| 2 | 1128 Advance, Van der Wiel Attack, `3.e5 Bf5 4.Nc3` (4); 1130 Advance, Short, `4.c3` (2); 1135 Maróczy Gambit, `3.f3` (3); 1138 Mieses Attack, Landau Gambit, `3.Bd3` (3) | 12 |
| 3 | 1141 Ulysses Gambit, `3.Nf3` (7); 1145 Exchange, `3.exd5` (3); 1147 Exchange, Rubinstein (2); 1152 Panov Attack, Modern Defense, Carlsbad Line (3) | 15 |
| 4 | 1154 Panov Attack, Modern Defense, Mieses Line (1); joining branch `3.Nc3 dxe4 4.Nxe4` (1); 1093 Accelerated Panov Attack, Pseudo-Scandinavian, `2.c4` (9); joining branch `2.c4 d5 3.cxd5 cxd5 4.exd5` (1) | 12 |
| 5 | 1095 Apocalypse Attack, `2.Nf3` (6); 1100 Endgame (5) | 11 |
| 6 | 1097 Breyer, Stein Attack, `2.d3` (6); 1103 Hector Gambit, `2.Nc3` (4); 1109 Scorpion-Horus Gambit (3) | 13 |
| 7 | 1105 Hillbilly Attack, Schaeffer Gambit, `2.Bc4` (8) | 8 |

- Batch 1 stops at 14: the next candidate, 1128 (4 new own moves), would
  make 18.
- In basic depth-first catalog order, the walk takes White's third moves as
  `3.Nd2` (main line), `3.e5`, `3.f3`, `3.Bd3`, `3.Nf3`, `3.exd5`, `3.Nc3`,
  and White's second moves as `2.d4` (main line), `2.c4`, `2.Nf3`, `2.d3`,
  `2.Nc3`, `2.Bc4`.
- With the joining branch (section 3), `3.Nc3 dxe4 4.Nxe4` costs 1 new own
  move (`3...dxe4`) and comes last of White's six other third moves, in batch 4.
  The second joining branch, `2.c4 d5 3.cxd5 cxd5 4.exd5` (1 new own move,
  `3...cxd5`), reaches the board of 1093 after `3.exd5 cxd5 4.cxd5`.

**Ruy Lopez** (White; main line 2854, Closed, Chigorin Defense, Panov
System; 86 learnable lines), recomputed on 2026-12-10 the same way.

| Walk order | Line | New own moves |
|---|---|---|
| 1 | 2854 Closed, Chigorin Defense, Panov System (main line) | 13 |
| 2 | 2851 Closed, Chigorin, Yugoslav System | 2 |
| | **Batch 1** | **13 + 2 = 15** |

- The next candidate in walk order is 2853, Closed, Chigorin Defense, 1 new
  own move: 16 would go over, so the suggestion stops at 15.
