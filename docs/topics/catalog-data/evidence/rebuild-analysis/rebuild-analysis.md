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
```

`python docs/topics/catalog-data/evidence/rebuild-analysis/masters.py` fills
the cache for every line in `cards.json`; `classify.py` and `extend.py` fetch
any position they need that the cache lacks, one request per second. With the
committed cache the four commands above make no network request.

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
