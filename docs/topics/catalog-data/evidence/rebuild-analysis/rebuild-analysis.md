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

**Limits.** The lines are untrimmed; after rule 3.1 some ends move and the
pairs change. A route counts only when it is the start of a stored line, so
move orders that no line stores are not found. Castling and en-passant
rights are ignored, as in `board.py`.

**Run.** 2026-12-03, Windows 11, Python 3.13.5, from the repository root
on the seed identified above: identical `transpositions.json` (SHA-256
`e57f68fbf01342d014ba15f0cd41f6c60ec0399de80b4adb119173ec59f84ea4`) under
`PYTHONHASHSEED` 1, 2 and 3.
