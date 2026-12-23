# An opening is a tree

This record holds how the lines of an opening form a tree, the two rules about
who chooses at a split, what counts as one position, the family side, the
catalog facts a learner meets, and extended lines with their tag. The
page [An opening is a tree](index.md) explains it for people. Terms are those
of the [Learning overview, section 2](../learning-why/learning-why.md#2-terms).

## 1. Status

**Accepted (2026-12-09), implemented since 2026-12-15** (`9fae912`), except
that the app still blocks a second own move at one position instead of
warning (section 3); acceptance, scope
and the list of differences are in the
[Learning overview, section 1](../learning-why/learning-why.md#1-status).
The catalog facts below (lines, `position`, family side) are implemented. The
tag for extended lines is in the app's source since 2026-12-22
([section 9](#9-extended-lines-and-their-tag)).

## 2. The tree

- The lines of one opening usually share a start and split where their moves
  differ. In 16 of the 67 openings with more than one line, the lines do not
  all begin with the same first move (counted on 2026-12-23).
  Each split is a position where one side chooses between moves.
- At a split where the family side is to move, the player chooses
  (rule 1). At a split where the other side is to move, the opponent chooses
  (rule 2).
- Each path from the start to the end of a learnable line is one line; the
  ends of the tree are the opening's lines.
- The tree's splits come from the catalog's lines, not from a chess engine
  or game database: a move no catalog line plays is not in the tree.
- **Example, Alekhine Defense** (Black), rebuilt catalog, verified on
  2026-12-10 by a read-only query of `backend/tempo_demo.sqlite`:
  - 20 learnable lines; all share the start `1.e4 Nf6`, where the first split
    is (`2.e5` or `2.Nc3`);
  - 12 splits: 9 where White chooses, 3 where the player (Black) chooses;
  - 9 lines go through `2.e5 Nd5 3.d4 d6 4.c4 Nb6`;
  - the main line, line 1005, goes through `4.Nf3`; it has 5 own moves in
    all (`1...Nf6`, `2...Nd5`, `3...d6`, `4...Bg4`, `5...c6`), 2 of them
    after `4.Nf3`.
- **Example of one board by two move orders, Caro-Kann Defense:**
  `3.Nd2 dxe4 4.Nxe4` and `3.Nc3 dxe4 4.Nxe4` reach the same board, where the
  player has one own move, `4...Bf5` (main line 1193); see
  [section 3](#3-rule-1-one-own-move-per-position).
- The fuller drawing with a label at every split (move number and who
  chooses) is an explanation; the screen the app shows is the repertoire's
  tree ([Batching, section 8](../learning-redesign/learning-redesign.md#8-adjusting-a-batch-on-the-tree), R10).

## 3. Rule 1: one own move per position

R2. **Strongly recommended, not a hard constraint** (updated 2026-12-16 by
Bogdan (owner)). In a batch suggestion, and as a strong recommendation for
everything the player learns from an opening, every position where the family
side is to move has one own move. If the player tries to add a second own move
in the same position, the app warns them rather than prohibiting it.

Reason for the recommendation: two own moves at one position create two "right"
answers in one place; in a game the player may hesitate, and Repeating needs to
disambiguate which line is being reviewed when both lines pass through that
position.

**A position is the board** (Priyaaaanshu, 2026-12-09, "The board"). Two move
orders that reach the same board are the same position:

- they share the recommended own move;
- that own move is learned once;
- it counts once toward the batch size
  ([Batching, section 4](../learning-redesign/learning-redesign.md#4-recommended-size)).

The board is compared as the catalog stores a position: FEN without the move
counters, which includes the side to move, castling rights and the en passant
square (`opening_lines.position`,
[catalog schema](../catalog-data/catalog-data.md#opening_lines-12-fields)).
This reading of "the board" is the record author's, consistent with the
catalog; it was not put to the member separately. The rule applies inside one
opening; boards shared between two openings are not covered
([plan, section 5](../../open/learning-repeating-redesign.md#5-not-agreed-yet)).

## 4. Rule 2: any number of opponent moves

R3. At a position where the opponent is to move, a batch, and the player's
learned lines, may cover any number of opponent moves. Each leads to a
different position with its own single own move, so rule 1 still holds.

Rules 1 and 2 together normally give every position the player can reach one
correct move; when a player overrides the recommendation and learns two own
moves in the same position, Repeating must tell the player which line is being
tested (or accept either learned move—to be decided when built).

## 5. Family side only

R24, dropped on 2026-12-07. An opening is always learned from its family
side ([catalog decision 1](../catalog-data/catalog-data.md#1-a-family-belongs-to-white-or-black)).
There is no side choice and no second repertoire for the other side.

**Consequence:** a player cannot yet prepare the other side of an opening.
For example, a White player who opens `1.e4` cannot learn answers to the
French Defense, because the French is a Black family and is learned only as
Black.

R25. The batch builder and the tree ("your move", "opponent's move") take the
family side. `player_lines` keeps one schedule per (player, line), as
[catalog decision 4](../catalog-data/catalog-data.md#4-progress-stays-per-line)
says, and stores no side.

## 6. Decisions

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-12-07 | Bogdan (owner) | "option B use family side only" | R24 dropped: family side only; R25 step 2 dropped | The other side of an opening cannot be prepared (section 5) |
| 2026-12-09 | Priyaaaanshu (team member) | "The board" | A position in rule 1 is the board, not the move order | The catalog stores a board only at line ends, so the batch builder must compute boards along every line (W2); boards shared between openings are not covered |
| 2026-12-16 | Bogdan (owner) | "This hard enposed rule should be changed ,just like the one with the 4 day timeframe:It should be strong suggestion , not a set rule" | One own move per position (R2) is a strong suggestion with a warning, not a hard constraint | Learning two own moves in one position requires Repeating to handle ambiguous positions during review |
| 2026-12-22 | Project member | "Extended +N moves" | Learning tags each extended line with the own moves the rebuild added, and an opening's card counts its extended lines ([section 9](#9-extended-lines-and-their-tag)) | The tag itself does not say when a line lost the move it is named after; only its explanation says that a move changed |
| 2026-12-23 | Owner | "Shorten it" | The page keeps its chapters on the tree and on who chooses; its five catalog chapters become one short chapter that links to the database and catalog pages | The catalog page is longer and more technical, so a reader who does not follow the links gets less detail |

## 7. Open items

Kept in the [plan, section 5](../../open/learning-repeating-redesign.md#5-not-agreed-yet):
how an opening with hundreds of lines stays readable on the tree (R10), and
boards shared between openings.

## 8. The catalog facts a learner meets

Written on 2026-12-22. Since 2026-12-23 the page keeps these facts and those of
section 9 as one short last chapter, because the database and catalog pages
explain them in full (Decisions, section 6); the examples are kept here. The [Catalog & Data record](../catalog-data/catalog-data.md) owns
the catalog and the [catalog rebuild](../../open/catalog-rebuild.md) owns the
rules. The page's counts of openings, sides and learnable lines, and the
lengths of lines, are in the
[catalog shape since 2026-12-23](../catalog-data/catalog-data.md#catalog-shape-since-2026-12-23);
this section keeps what Learning does with the catalog, and the
examples.

- **The drawn tree.** The Alekhine Defense has 25 learnable lines (20 until
  2026-12-23), which share only `1.e4 Nf6`. They split 15 times: 9 times White
  chooses, 6 times Black. White's second moves are `2.e5`, `2.Bc4` and `2.Nc3`;
  after `4.Nf3` the lines hold five answers of Black
  (`alekhine_tree` in `learning_figures.py`).
- **From the catalog to a line.** The catalog comes from the public Lichess
  list of named openings; the rebuild kept lines that are played enough for
  their length
  ([rebuild, section 3.5](../../open/catalog-rebuild.md#35-keep-extend-or-drop-by-master-games)).
- **Branch names.** A heading (`learnable = 0`) marks a place where lines
  part, and Learning lists learnable lines only (`buildFamilies` in
  `frontend/src/lib/catalog.ts`). Example: the Four Pawns Attack, `5.f4`, has
  6 learnable lines below it, which share 4 own moves, and two further
  headings, after `6.fxe5` and after `6...Nc6`. Some learnable lines do have
  lines below them
  ([catalog decision 8](../catalog-data/catalog-data.md#8-only-subvariations-can-be-learned));
  the page leaves that out.
- **Last move.** Every learnable line ends on an own move. Example: the
  source list's Panov Variation ends on White's `5.h3`; without it the line
  is the start of the Flohr Variation (1005) and the Vitolins Attack (1008)
  ([rebuild, sections 3.1 and 3.2](../../open/catalog-rebuild.md#31-trim-the-opponents-last-move)).
- **Move orders.** Example of one line: the French Rubinstein Variation,
  Capablanca Line (1705), through `3.Nc3`, holds the route of the Kasparov
  Attack, through `3.Nd2`; Black's moves are the same. Learning plays the
  line's own moves; Repeating plays its orders in turn (`review_orders` in
  `backend/practice_controller.py`). Example of two lines: the Vitolins Attack
  (1008), `4.Nf3 Bg4 5.c4 Nb6`, and the Alekhine Gambit (996),
  `4.c4 Nb6 5.Nf3 Bg4`, end on one board, but White decides which answer
  comes first.
- **Merged names.** Learning does not list a merged line, and its search reads
  only the names of openings and learnable lines
  (`frontend/src/components/LearnPage.tsx`, read on 2026-12-22, not run).

`catalog_counts` and `check_tree_facts` in
[`learning_figures.py`](../learning-redesign/learning_figures.py) compute these
counts and examples from the two catalog files and stop when one differs.

## 9. Extended lines and their tag

An **extended line** is a learnable line that the rebuild continued because its
named line was short ([rebuild, section 3.6](../../open/catalog-rebuild.md#36-extend-short-lines-hybrid-rule)).

**Status of the tag: wording decided and implemented on 2026-12-22**
(`ef8ea57`, `b1a09b3`). The built app has not been run with it yet. The
[App & Practice record](../app-practice/app-practice.md#screens-and-practice)
owns where each screen shows it.

- Text: "Extended +N moves", and "Extended +1 move" for one. N is the number
  of own moves the rebuild added: own moves of the line now, minus own moves
  of the line with the same `line_id` before the rebuild.
- Explanation: "The named line was short. We added the most-played moves from
  real games." When the named line's last move was replaced, it adds: "One
  original move also changed."
- Learning shows it on each extended line; the opening's card shows a count,
  such as "23 extended lines", because lines were extended one by one, not
  whole openings. The opening page's tree leaves the tag out at 640 px or
  narrower, where the line's panel shows it. Repeating does not show it.

**Counts**, computed on 2026-12-22 by `catalog_counts` in
[`learning_figures.py`](../learning-redesign/learning_figures.py), which
compared the catalog of 2026-12-08 with
`backend/catalog_data/source_catalog.sqlite`. Since 2026-12-23 it reads the app's
catalog, compares the lines of before the rebuild the same way, checks all against
the columns `own_moves_added` and `original_move_changed`, and stops when one differs.

Since 2026-12-23:

- 455 of the 1,466 learnable lines are extended, in 88 of the 101 openings; 241
  by 1 or 2 own moves, at most 9. Before, they had 1 to 4 own moves.
- In 61 of the 455 the last move of the named line was replaced.
- 225 of the 455 are lines the length filter had left out.

On 2026-12-08:

- 231 of the 1,243 learnable lines are extended, in 54 of the 72 openings;
  145 by 1 or 2 own moves, at most 7. Before, they had 3 or 4 own moves.
- In 55 of the 231 the last move of the named line, always the opponent's, was
  cut and the line went on with another move, so a line can lose the move it
  is named after.
- The rebuild record counts 238 grown lines and 57 with a different move; it
  counts them before the last merges, this section in the finished catalog.

**Examples** in the Alekhine Defense, which has 11 extended lines (6 until 2026-12-23):

| Line | Named line ended on | Added | Tag |
|---|---|---|---|
| 1003 Modern Variation, Schmid Variation | `4...Nb6` | `5.a4 a5 6.Bb5+ c6` | Extended +2 moves |
| 960 Kmoch Variation | `5.d3` | `5...Nc6` | Extended +1 move |
| 971 Spielmann Gambit | `4.e6`, cut | `4.d4 c5 5.f4 cxd4` | Extended +2 moves |

Each added move is the most-played one in the master games at its position
(`backend/catalog_data/masters.json`; checked by `check_tree_facts`).
