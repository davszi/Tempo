# Historical opening-library provenance

## Scope

This record owns TEMPO's opening library: the list of real named lines that
synthetic clients study, how each line is classified, and how the side
(White or Black) of each opening family was decided and checked. The
simulator that uses the library is described in
[FSRS training on synthetic clients](../fsrs-training/fsrs-training.md).

Status: implemented in `ml/ml_1000bots/openings/` until 2026-11-14, when that
folder was removed; its files and scripts are retrievable at commit `825e9d8`.
The app's catalog is `backend/tempo_demo.sqlite`
([opening catalog structure](catalog-data.md)). The side labels are a proposal
from the ML work; the team has not accepted them yet (see
[open questions](#open-questions)), except that on 2026-12-23 the owner accepted
those of the openings the app gained that day
([sides](catalog-data.md#unfiltered-source-not-adopted-2026-12-23)).

The source, classifier, side evidence and checks below describe the retired
library build, not runnable tools in the current checkout. Read those files
at commit `825e9d8` under `ml/ml_1000bots/openings/`. The backend
catalog had 2,719 lines in 82 families after the regrouping at `d2e5903`;
from the rebuild of 2026-12-08 it had 1,962 lines in 72 families, 1,243 of
them learnable, and since 2026-12-23 it has 2,262 lines in 101 families, 1,466
of them learnable. Its schema and implemented side choices belong to the linked catalog record.

## Source

| Item | Value |
|---|---|
| Source | [lichess-org/chess-openings](https://github.com/lichess-org/chess-openings), files `a.tsv` to `e.tsv` from `master`, fetched 2026-11-11 |
| Licence | CC0 (public domain) |
| Historical local copy (commit `825e9d8`) | `ml/ml_1000bots/openings/lichess_openings.tsv`, 3,865 lines plus header, sha256 `ea20307b7d5edba152ca69f2f9c8f92cb2260169d53e3596ea6fadbeca916b18` |
| Columns | `eco`, `name`, `pgn` (no side information) |

Opening names and moves are used as Lichess publishes them; they were not
checked against other opening references.

## Classification

In that historical checkout, `python ml/ml_1000bots/openings/classify.py` wrote
`ml/ml_1000bots/openings/lichess_openings_classified.csv` (sha256
`c0e7abf9b5eb39d5f20f5ef213887cd3280e8ed2ccf39beee4f4c7f9b2591d28`, the committed file and the output of `classify.py`; the value `f6c311…` recorded at commit `5cbe0a6` does not match the committed bytes).
The classifier kept `white_moves >= 4` (at least seven plies) and removed
1,146 lines from the source. The output and the backend catalog at the time
each contained 2,719 lines across 91 opening families. That filter did not
modify the original TSV or the existing `tempo_v1` training dataset.

The column meanings are documented at the top of `classify.py`. In short:

- **Hierarchy**: ECO letter (A–E) → family (name before `:`, 140 families
  after folding `", with …"` suffixes into a `family_qualifier` column) →
  variation → subvariation.
- **Length**: `plies`, `white_moves`, `black_moves`, `last_mover`.
- **Side**: `base_opening`, `family_side`, and the game evidence columns
  `side_in_games`, `side_ratio`, `n_games`.
- `name` and `pgn` are unchanged from Lichess. In the source TSV, 688 names occur with more than
  one move order (transpositions); no move sequence occurs twice. A name is
  therefore not a unique line key.

### Side of a family

`family_side` is the side whose repertoire choice the family is, set by hand
for every base opening in `classify.py`:

- Sicilian Defense → black, Ruy Lopez → white.
- Catch-all families follow their first named move: Queen's Pawn Game →
  white (1.d4), Indian Defense → black (1...Nf6).
- `Accepted` / `Declined` families take the side of their base gambit, i.e.
  the gambit player: King's Gambit Accepted → white, Latvian Gambit Accepted
  → black.
- `both` only for the Four Knights Game, which needs 3.Nc3 from White and
  3...Nf6 from Black.

Historical hand-label result over the 140 source families: 69 white,
70 black and 1 both family. These are not the current backend family counts.

**Rejected alternatives:**

- *Side of the last move of the family's shortest line.* It differs from
  `family_side` for 21 families: 12 Accepted/Declined families and 9 others
  where the last move does not name the opening (Amsterdam Attack, Colle
  System, Creepy Crawly Formation, Four Knights Game, King's Indian Defense,
  Lion Defense, Old Indian Defense, Pterodactyl Defense, Rat Defense). For
  example, the shortest King's Indian Defense line ends with White's 3.Nc3.
- *Accepted/Declined belong to the responder.* Real games contradicted this
  for 9 of 9 families with clear evidence, for example King's Gambit Accepted
  (side ratio 3.18 towards White). The base-gambit rule agreed with all of
  them.

**Evidence from real games.** `ml/ml_1000bots/openings/side_evidence.py` measures
which side's players keep returning to a family. For each family and colour,
it takes P(a player's next game with that colour is the same family) divided
by the family's overall share. `side_ratio` = white value / black value:
≥ 2 means white, ≤ 0.5 means black, and anything in between means both. A
verdict needs ≥ 100 game pairs on each side.

| Input | Value |
|---|---|
| Dataset | [Lichess/standard-chess-games](https://huggingface.co/datasets/Lichess/standard-chess-games) on Hugging Face |
| Files | `year=2025/month=06/train-00000-of-00065.parquet` (sha256 `63b42b6d…19be8a7`) and `year=2024/month=01/train-0000{0..5}-of-00421.parquet` |
| Games | 2,806,195 after dropping bot games; days 2024-01-01 and 2025-06-01 |
| Renamed opening | "Russian Game" (2024 name) read as "Petrov's Defense" |

Results (in `family_side_evidence.csv` and the classified CSV):

- 93 families have a clear verdict; 92 agree with `family_side`.
- 29 families are played regularly by both sides (e.g. Slav Defense,
  King's Indian Defense, Italian Game).
- 18 families (26 lines) have too few games and rely on the hand label only;
  each was checked by hand.
- The two days were also scored separately. The clear verdicts agreed with
  `family_side` on each day, and no family flipped between white and black.
  Seven borderline families moved between a side and `both`.

The one disagreement is **Benko Gambit Declined** (6 lines, label black, games
white with ratio 2.34 from 142 pairs). White chooses how to decline, and the
Benko player must know those lines too.

**Historical suggested app filter (not implemented by the current catalog)**:
for a player practising side X, show lines where
`family_side == X` or `side_in_games` is X or `both`.

### Checks

Run on 2026-11-11 with Python 3.13.3 and python-chess 1.11.2:

- All 3,865 lines replayed legally with python-chess. `plies`,
  `white_moves`, `black_moves` and `last_mover` match the replay (0 problems).
- `family` + `family_qualifier` + `variation` + `subvariation` rebuild every
  original name (0 mismatches).
- The white and black hand lists do not overlap; `classify.py` asserts this,
  and that every base opening has a side.
- Row order, names, moves and ECO codes are identical to the source TSV.

## Open questions

- The team should confirm the side labels. Most worth a second look:
  - the 9 hand-labelled families listed under rejected alternatives;
  - Queen's Gambit Declined and Accepted, which are labelled white by the
    base-gambit rule although opening books call them Black's defences;
  - Benko Gambit Declined.
- Whether the app uses `family_side` alone or with `side_in_games`, as in
  the suggested filter above.

A catalog design review on 2026-11-13 answered these questions for the
backend catalog, pending team confirmation: Queen's Gambit white, Benko Gambit
black, Four Knights Game white, Accepted/Declined merged into their gambit,
and `family_side` alone, with `side_in_games` removed from the backend
database. The backend implements this; the library files and scripts here are
unchanged. [Opening catalog structure](catalog-data.md#decisions)
owns those decisions and their rationale.


## Provenance boundary after consolidation

This file is supporting historical evidence for [Catalog and data](catalog-data.md), not an independent current topic. The earlier schema linked a Hugging Face dataset, but the retained import evidence above identifies the GitHub TSV files and their dated hash. When this was written no importer was in the checkout, and upstream freshness and a reproducible rebuild were not verified.

From 2026-12-08 [`backend/catalog_build.py`](../../open/catalog-rebuild.md#6-the-import-tool) rebuilt the catalog
from the stored one, not from the Lichess list. Since 2026-12-23 the list is back in the tree as
`backend/catalog_data/lichess_openings.tsv`, with the hash above, and
`backend.catalog_build` builds the app's catalog from it, without the length filter
([unfiltered source](catalog-data.md#unfiltered-source-not-adopted-2026-12-23)).
Upstream freshness is still not verified.
