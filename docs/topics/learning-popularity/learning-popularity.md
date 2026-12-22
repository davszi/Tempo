# How popularity is measured

This record holds the share and reach of a line, the popularity option of the
batch order, and the game counts it needs (workstream W1). The optional
setting section of [Batching](../learning-redesign/index.md#popularity)
explains it for people. Terms are those
of the [Learning overview, section 2](../learning-why/learning-why.md#2-terms).

## 1. Status

**Accepted future specification (2026-12-09), not implemented.** The app
suggests batches in the default order only (checked in the source at `7808557`
on 2026-12-22); acceptance and scope are in the
[Learning overview, section 1](../learning-why/learning-why.md#1-status).
The popularity option cannot be offered until the counts of section 5 exist.
The default batch order needs none of this
([Batching, section 6](../learning-redesign/learning-redesign.md#6-batch-order-default-depth-first)).

## 2. Share

share(m) is the fraction of games at m's position in which the opponent move
m is played. The denominator is every game at the position, including moves
too rare to be in the catalog, so the shares at one position add up to at
most 1 and each line keeps its true chance of coming up.

## 3. Reach

R6. reach(p) is the product of share(m) over the opponent moves m on the way
from the opening's start to position p.

- Own moves count as 1: the player always plays them.
- The family's total game count is not divided instead, because the games
  that reach a line's end leave out players who chose a different own move on
  the way; that does not make the line rarer for this player.

## 4. The popularity option

R8, option: a player setting, off by default. Needs the counts of section 5.

1. Batch 1 starts with the main line, as in the default
   ([Batching, section 5](../learning-redesign/learning-redesign.md#5-main-line)).
2. Then candidates ([Batching, section 6](../learning-redesign/learning-redesign.md#6-batch-order-default-depth-first), R7)
   inside the **main branch**, the subtree of the main line's first opponent
   move, highest reach first, until every remaining candidate there has reach
   below `MAIN_BRANCH_THRESHOLD` (starting value 5%, tunable).
3. Then all candidates of the opening by reach.

A candidate's own moves, where the player has chosen none, are those of the
line it belongs to, the most popular own move under this option. Every batch
is filled up to about `BATCH_CAP` new own moves, as in the default.

## 5. Game counts (W1)

Workstream W1, owned by the data team:

- a count of games for every position of the catalog tree, and the share of
  each move at its position;
- over all ratings together; separate rating bands could come later (not
  decided);
- positions matched by the sequence of moves that led to them, as the
  catalog's lines are written;
- source, date range, speeds counted and minimum-count rule recorded in the
  [Catalog & Data record](../catalog-data/catalog-data.md).

The catalog's `master_games` and `online_games` (Lichess online without
bullet) count the games at a line's last position only
([catalog schema](../catalog-data/catalog-data.md#opening_lines-10-fields)),
so they do not give the share at every split; W1 is still needed. This is a
reading of the schema, not a measurement.

## 6. Example counts

The pages use these counts as an example. They are external numbers, not the
counts the app would use. Source: the
[365chess opening explorer](https://www.365chess.com/opening.php), read in
November 2026.

| Position | Games | White's next move and share |
|---|---|---|
| After `1.e4 c6` | 147,559 | `2.d4` 79.2%, `2.Nc3` 7.7%, `2.Nf3` 4.8%, `2.c4` 4.1% |
| After `2.d4 d5` | 113,391 | `3.e5` 29.9%, `3.Nc3` 29.3%, `3.exd5` 26.5%, `3.Nd2` 12.6% |

Reach after `1.e4 c6`, design arithmetic from the table: Advance `3.e5`
0.792 × 0.299 ≈ 23.7%; Classical `3.Nc3` 0.792 × 0.293 ≈ 23.2%; Exchange
`3.exd5` 0.792 × 0.265 ≈ 21.0%; `3.Nd2` 0.792 × 0.126 ≈ 10.0%; `2.Nc3` 7.7%.
So the three common third moves come before `2.Nc3` under the option, though
`2.Nc3` is a move earlier.

## 7. Decisions

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-12-07 | Bogdan (owner) | "leave the popularity version as an option for the user" | Popularity is a player setting, off by default | Unusable until W1 exists |
| 2026-12-09 | Priyaaaanshu (team member) | "The board" | A position in rule 1 is the board ([Opening tree, section 3](../learning-opening-tree/learning-opening-tree.md#3-rule-1-one-own-move-per-position)) | W1 matches positions by move order, so a board reached two ways has two counts; how reach treats it is open |

## 8. Open items

Kept in the [plan, section 5](../../open/learning-repeating-redesign.md#5-not-agreed-yet):
the W1 counts themselves and their source; whether bullet games are left out
(suggested, not decided); reach at a board reached by two move orders.
