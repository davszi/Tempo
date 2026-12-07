# Catalog rebuild analysis

The scripts, cached masters counts and outputs behind the numbers in the
[catalog rebuild proposal](../../../../open/catalog-rebuild.md). They read the
seed catalog without changing it and write only into this folder. This is
analysis evidence for a proposal, not the catalog import tool; that tool is
proposed in the same record and not built.

## Files

| File | What it is |
|---|---|
| `board.py` | Replays UCI moves: move names in short notation (no check signs) and position keys |
| `findings.py` → `findings.json` | Counts of short and redundant lines in the current catalog |
| `rebuild.py` → `cards.json`, `rebuild.json`, `trees.json` | Trim, merge, position parents and new headings for all 82 families; the lines left, the counts, and the Caro-Kann and Scotch trees before and after as data |
| `masters.py`, `masters.json` | Lichess masters-explorer counts, cached; fetches a missing position once |
| `classify.py` → `decisions.csv`, `classify.json` | Keep, extend or drop for every line left, from its masters count |
| `extend.py` → `natural.csv`, `final.csv`, `extend.json` | The natural-stop test, the hybrid extension and the final line list with counts |
| `transpositions.py` → `transpositions.json` | The 228 lines whose end another line reaches by a different move order, split by whose moves differ (added 2026-12-03) |
| `split_cards.py` → `cards_split.json`; then `classify.py` and `extend.py` with the suffix `_split` → `decisions_split.csv`, `classify_split.json`, `natural_split.csv`, `final_split.csv`, `extend_split.json` | The lines left after trim and merge with the case split of CR6, and the master-games steps on them (added 2026-12-03) |

A position key is the piece placement and the side to move. Castling rights
and en-passant squares are ignored; two positions that differ only in those
would count as one. Move names of stored lines are built by `board.py`, not by
a chess library, and carry no check signs. The moves added by extension
(`extension` in `final.csv`, `natural_extension` in `natural.csv`) are named
by the masters explorer and do carry them, as in `6.Bb5+`.

## Reproduce

From the repository root, with Python 3.14.0 and no packages beyond the
standard library:

```
python docs/topics/catalog-data/evidence/rebuild-analysis/findings.py backend/tempo_demo.sqlite
python docs/topics/catalog-data/evidence/rebuild-analysis/rebuild.py backend/tempo_demo.sqlite
python docs/topics/catalog-data/evidence/rebuild-analysis/classify.py
python docs/topics/catalog-data/evidence/rebuild-analysis/extend.py
python docs/topics/catalog-data/evidence/rebuild-analysis/transpositions.py backend/tempo_demo.sqlite
python docs/topics/catalog-data/evidence/rebuild-analysis/split_cards.py backend/tempo_demo.sqlite
python docs/topics/catalog-data/evidence/rebuild-analysis/classify.py cards_split.json _split
python docs/topics/catalog-data/evidence/rebuild-analysis/extend.py cards_split.json _split
```

`python docs/topics/catalog-data/evidence/rebuild-analysis/masters.py` fills
the cache for every line in `cards.json`; `classify.py` and `extend.py` fetch
any position they need that the cache lacks, one request per second. With the
committed cache the commands above make no network request.

## Inputs and identities

- Seed catalog: `backend/tempo_demo.sqlite`, SHA-256
  `5eb848f110d5f3634344b854038a4482a16c7d2ecc7da782b01c2b326188eaa0`, read
  with `mode=ro` at `5f3bd85`. The same seed as the catalog record's
  [catalog shape and figures](../../catalog-data.md#catalog-shape-and-figures-2026-11-25).
- Masters counts: `https://explorer.lichess.ovh/masters`, fetched on
  2026-12-01 (2,422 positions) and 2026-12-02 (3 positions). `masters.json`
  SHA-256 after the 2026-12-02 run:
  `2e077b411ab1e39fc25b724db9e660a1ef171b06584fef12eea0bcf9878ad18d`. The
  run with the case split fetched 42 more positions on 2026-12-03, for the
  restored lines and their extensions; the cache then holds 2,470 positions,
  SHA-256 `4f884c0dd50397623383d68a29bc29d2866e3c48641cc6eea325647d49051a82`.
  It adds positions only, and the original `classify.py` and `extend.py`
  outputs are byte for byte the same with it. The
  masters database changes slowly; a refetch may give slightly different
  counts. The explorer's online-games database answered 401 without a token on
  2026-12-01, so no online counts were used.

## Runs

2026-12-02, Windows 11, Python 3.14.0: the four commands above ran from the
repository root on the inputs above. `rebuild.py` gave identical
`cards.json`, `trees.json` and `rebuild.json` under `PYTHONHASHSEED` 1, 2
and 3. The numbers the proposal quotes are in the JSON files.

Earlier scratch runs of 2026-11-30 and 2026-12-01, reported in chat and not
kept, broke ties between move orders through Python's set ordering. Their
counts after trim and merge varied by one or two lines between runs (1,383 in
the run reported), and they counted 148 positions reached by two move orders
because lines later merged still added edges to the tree. `rebuild.py` breaks
ties alphabetically and decides merges before it builds the tree, longest line
first; its counts are 1,384 and 110. The final learnable count, 1,211, is the
same in both.

## Transpositions by whose moves differ (2026-12-03)

Asked by the owner on 2026-12-03: how the 228 lines of `findings.json` whose
end position another line reaches by a different move order split by whose
moves differ. `transpositions.py` reads the seed catalog untrimmed, as
`findings.py` does, so it measures the lines as stored, before the
proposal's trim and merge. It reruns nothing else and changes no earlier
number.

**Method.** A route is a line's first moves up to a position. For each of
the 228 lines, every other route in the catalog to its end position is
paired with it; a pair is put in one case from the line's family side (the
player):

| Case | Player's moves | Opponent's moves |
|---|---|---|
| 1 | same, same order | differ |
| 2 | differ | same, same order |
| 3a | differ | differ; the routes part on a player's move, so the player reaches the other route only by choosing it |
| 3b | differ | differ; the routes part on an opponent's move, so the opponent can lead the player onto it |

A line counts under its highest case among its pairs, in the order 1, 2,
3a, 3b. Positions are keyed as in `board.py`.

**Results** (`transpositions.json`):

| | Lines | Case 1 | Case 2 | Case 3a | Case 3b |
|---|---:|---:|---:|---:|---:|
| All 228 lines | 228 | 52 | 46 | 43 | 87 |
| Of them learnable | 79 | 15 | 17 | 17 | 30 |
| Other route in the same family | 208 | 46 | 43 | 38 | 81 |
| Of them learnable | 68 | 13 | 15 | 13 | 27 |

- 351 pairs in all: 93 in case 1, 78 in case 2, 72 in 3a and 108 in 3b. In
  107 of the 108 pairs in 3b the player plays the same moves in another
  order; only the order differs.
- Seen from the other side, cases 1 and 2 swap and 3a and 3b swap: 44, 54,
  67 and 63 of the 228 lines.
- 2 pairs have routes of different lengths.
- Examples, learnable, other route in the same family: case 1, Pterodactyl
  Defense 1.d4 g6 2.e4 Bg7 3.Nc3 c5 4.d5 and 1.d4 g6 2.Nc3 Bg7 3.e4 c5 4.d5;
  case 2, Modern Defense 3…c6 4.Nf3 d6 and 3…d6 4.Nf3 c6; case 3a, Bishop's
  Opening 2.Bc4 and 2.Nc3; case 3b, French Defense 1.e4 e6 2.d4 d5 3.Nc3 Nf6
  4.exd5 exd5 5.Bg5 and 3.exd5 exd5 4.Nc3 Nf6 5.Bg5, where Black plays
  …exd5 before …Nf6.

**Limits.** The lines are untrimmed; after trimming (CR4) some ends move and
the pairs change; the next section measures the split after trimming. A route counts only when it is the start of a stored line, so
move orders that no line stores are not found. Castling and en-passant
rights are ignored, as in `board.py`.

**Run.** 2026-12-03, Windows 11, Python 3.13.5, from the repository root
on the seed identified above: identical `transpositions.json` (SHA-256
`e57f68fbf01342d014ba15f0cd41f6c60ec0399de80b4adb119173ec59f84ea4`) under
`PYTHONHASHSEED` 1, 2 and 3.

### After trimming (2026-12-03)

Asked by the owner on 2026-12-03: the same split after trimming. Added to
`transpositions.py` as `after_trim` in `transpositions.json`; the earlier
keys of that file are unchanged. It reruns no other script.

**Method.** `rebuild.py` trims every learnable line to end on an own move
and merges 505 of the 1,889; `cards.json` holds the 1,384 lines it keeps,
with their trimmed moves. For each merged line, every route along a kept
line of its family to the merged line's trimmed end position is compared
with the merged line's trimmed moves and given the best kind found, in the
order: the same moves, case 1, 2, 3a, 3b. A line whose only routes are in
case 3b is one that the case split of CR6 would keep.

**Results:**

| | Merged | Same moves | Case 1 | Case 2 | Case 3a | Only case 3b |
|---|---:|---:|---:|---:|---:|---:|
| Whole catalog | 505 | 403 | 27 | 27 | 20 | 28 |
| Caro-Kann Defense | 16 | 15 | 0 | 1 | 0 | 0 |
| Scotch Game | 6 | 4 | 1 | 0 | 1 | 0 |

- With the case split, 28 more lines stay: 1,412 lines after trim and merge
  instead of 1,384. The Caro-Kann keeps 41 and the Scotch 27, as without
  it. *Corrected on 2026-12-03 in the next section:* four of the 28 merge
  into others of the 28, so 24 stay and 1,408 lines are left.
- The 28 lines are in 16 families, 9 of them in the Queen's Gambit and 4 in
  the Semi-Slav Defense. Examples: French Defense, Exchange Variation,
  Svenonius Variation, 1.e4 e6 2.d4 d5 3.Nc3 Nf6 4.exd5 exd5, against
  3.exd5 exd5 4.Nc3 Nf6; Latvian Gambit, Corkscrew Countergambit, 3.Bc4
  fxe4 4.Nxe5 Nf6 against 3.Nxe5 Nf6 4.Bc4 fxe4; Queen's Gambit Declined,
  Lasker Defense, Bernstein Variation, which starts 1.d4 Nf6 2.c4 e6 3.Nc3
  d5 against the kept 1.d4 d5 2.c4 e6 3.Nc3 Nf6. `transpositions.json`
  lists all 28 with both routes.

**Limits.** A line kept by the split could in turn absorb a shorter line
that `rebuild.py` merged elsewhere; that second-order effect is not
computed here. The next section merges the 28 among themselves and reruns
the master-games steps (CR11 to CR14) on them.

**Run.** 2026-12-03, Windows 11, Python 3.13.5, from the repository root
on the seed identified above and `cards.json` (SHA-256
`9a4d027ef51c06ec0eba654480065c923b4e160d6e41a04512892f3b7c89c8dd`):
identical `transpositions.json` (SHA-256
`792fcb01bc1c37c8278cbfd79d45ea148f3b481ba235fe4e916d0f583711fe14`) under
`PYTHONHASHSEED` 1, 2 and 3.

### Master-games steps with the case split (2026-12-03)

Asked by the owner on 2026-12-03: rerun the master-games steps with the 28
lines. Nothing earlier is rerun or changed; `classify.py` and `extend.py`
take an optional input file and output suffix, and with no arguments write
their earlier outputs byte for byte.

**Method.** `split_cards.py` adds the 28 lines of `after_trim.only_3b` to
`cards.json` with their trimmed moves, as `rebuild.py` would have kept them,
and removes their names from the alternative names of the lines they had
merged into. It first merges the 28 among themselves as CR5 to CR7 say:
longest first, ties alphabetically first, a line merges into one of the 28
whose route reaches its end position by the same moves or in case 1, 2 or
3a. `classify.py` and `extend.py` then run on `cards_split.json` with the
same rules and thresholds.

**Results** (`extend_split.json`, `final_split.csv`):

- Four of the 28 merge into others of the 28: Semi-Slav Defense, Normal
  Variation into the Chigorin Defense; Queen's Gambit Declined, Cambridge
  Springs Defense, Rubinstein Variation into the Bogoljubow Variation; the
  Tartakower Defense into the Lasker Defense, Bernstein Variation; and
  Grünfeld Defense, Modern Exchange Variation, Kramnik's Line, whose
  trimmed moves equal those of the Modern Exchange Variation. 24 lines are
  restored, and 1,408 lines are left after trim and merge.
- Of the 24, the master-games steps keep 21, extend 2 and drop 1. Réti
  Opening, Anglo-Slav Variation, with g3 (877 master games) grows from 4
  to 10 own moves and stops at the cap; French Defense, Exchange Variation,
  Svenonius Variation (466) grows by 5.Bg5 Be7 to 5 and stops where theory
  splits; Latvian Gambit, Corkscrew Countergambit (0) is a rare short line
  and is dropped. None of the 24 is kept for review.
- No earlier line changes its decision; 21 earlier lines lose the restored
  names from their alternative names.

| | Without the split | With the split |
|---|---:|---:|
| Lines after trim and merge | 1,384 | 1,408 |
| Extended | 131 | 133 |
| Dropped | 168 | 169 |
| Merged after extension | 5 | 5 |
| Kept for review | 221 | 221 |
| **Learnable lines after** | **1,211** | **1,234** |
| Median own moves; learnable lines under 5 own moves | 7; 4 | 7; 4 |
| Learnable lines over 10 own moves | 68 | 70 |

The Caro-Kann and the Scotch are unchanged. Learnable lines by own moves
with the split: 3: 1, 4: 3, 5: 296, 6: 286, 7: 222, 8: 144, 9: 111, 10: 101,
11: 29, 12: 17, 13: 17, 14: 6, 18: 1.

**Limits.** The tree, the headings and the second-order effect on lines
`rebuild.py` merged into other lines are not recomputed; neither are
`trees.json` and the drawn Caro-Kann and Scotch trees, which this split does
not change.

**Run.** 2026-12-03, Windows 11, Python 3.13.5, from the repository root,
the three commands of [Reproduce](#reproduce) after `transpositions.py`;
identical outputs under `PYTHONHASHSEED` 1, 2 and 3. SHA-256:
`cards_split.json` `4dc3628e4b8ef5ded8e87f73bb962f64ec2e253f01b55481216a465bdfde5505`,
`decisions_split.csv` `d9c5968ee817810a04cc17b2d2842a2717e60e536d8e8454e38fb7a85ba01f81`,
`classify_split.json` `c590ddc6ba01f4d4b63f0013da19dee4d2ac019261239512bfde3c756bb13b53`,
`natural_split.csv` `67b4737bcedff411bf3c6ef42e189027a45bdc727de77b1b04ee6d8edeff32d3`,
`final_split.csv` `ffcdf9b8a3b929b39355e98566f6b08907eaeccc169248973b11aac02dfedee6`,
`extend_split.json` `c08c56fefdc2f2996fac8bd0a05cbe681fb6ca5938d3ecc2052e187d5bd79991`.
