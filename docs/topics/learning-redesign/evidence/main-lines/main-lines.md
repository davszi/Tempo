# Main line per opening family

Evidence for the Learning redesign: which catalog line each opening
family teaches first (batch 1). Produced 2026-12-09 for the 72 families of the
catalog of 2026-12-08, and extended on 2026-12-23 to the 101 families the app has
since ([below](#the-catalog-of-2026-12-23)). The scripts read the
catalog and the shared masters cache without changing them and write only
into this folder.

## Question

For each family in the app's catalog, which learnable line is its
**main line**?

## Rule

Decided by the project member on 2026-12-09, in the words "Book, then masters":

| Rule used | When | Main line |
|---|---|---|
| `book` | References agree on a book main line and the catalog has it (status AGREE or PARTIAL) | The learnable line that follows the book line furthest, by board position, so transpositions count |
| `rival` | References name rival main lines (DISAGREE) | The rival masters play most, compared by the master games of each rival's move at the position where the rivals diverge; then its catalog line as for `book` |
| `masters` | No book line in the catalog (NOT_IN_CATALOG) or no book line at all (NONE) | From the family's first position, at each position where the learnable lines split, follow the move with the most master games at that position, until a learnable line ends |

Stored `master_games` of lines of different lengths are not compared: they
count games reaching each line's end and favour short lines.

Known weakness of the rule, as decided: the book references are dated and a
book line need not be what is played most today (see the Caro-Kann below).

## Sources and their limits

- English Wikipedia opening articles and the Lichess opening-name files
  (`github.com/lichess-org/chess-openings`). No access to MCO, NCO or ECO.
  URLs per family are in `book_lines.py`.
- Where Wikipedia names no main-line moves the book line is the deepest line
  it gives (for example the Benoni ECO line); `book_lines.py` notes this per
  family. Two families use move continuations that are standard but were not
  re-quoted from a fetched page (King's Indian 7.O-O Nc6 8.d5 Ne7; the
  Caro-Kann extension past 10.Qxd3 comes from the catalog, not a source).
- Master games: Lichess masters explorer. The shared cache
  `docs/topics/catalog-data/evidence/rebuild-analysis/masters.json` (fetched
  from 2026-12-01, top five moves per position) and `masters_extra.json` here
  (fetched 2026-12-09 from the public explorer without a token, up to 30
  moves per position, 186 positions: 166 for this rule, and 20 added the
  same day by `main_lines.py --fetch-splits` for the Batching walk's splits,
  which leave `main_lines.csv` unchanged). Counts change as the database grows.

## Method

`main_lines.py`:

1. Asserts its inputs: 101 families and 1,466 learnable lines since 2026-12-23
   (72 and 1,243 of 1,962 in the run of 2026-12-09), every
   family present in `book_lines.py`. Records the SHA-256 of the catalog and
   of the shared cache in `main_lines_summary.json`.
2. Replays every line with `minichess.py` (a small legal-move checker;
   python-chess is not installed here). Positions compare piece placement,
   side to move, castling rights and a capturable en-passant square.
3. `book` and `rival`: a line's coverage is the deepest book ply whose position
   the line reaches. Among the lines with the greatest coverage, the masters
   walk starts at that book position; a line ending exactly there wins at once.
   The script recomputes AGREE / PARTIAL / NOT_IN_CATALOG from the catalog and
   flags any difference from the research status (none differ).
4. `rival`: rivals are compared at the first position where they diverge,
   then again inside the winning group. For the Catalan Closed line and the
   Dutch Stonewall, rivals are compared in a common move order with the same
   final position (asserted), so the split is on the real choice.
5. Masters walk: at each split, the candidate move with the most master games
   wins. The explorer counts by position, so any move order reaching the
   position gives the key. The cache holds five moves per position; a
   candidate missing from them has at most the fifth count. If no candidate is
   listed or the position is missing, the public explorer is asked once (since
   2026-12-23 only with `--fetch`; curl, system certificates; Python's certificate bundle failed here) and the
   answer is kept in `masters_extra.json`. If that also fails, the split falls
   back to the stored `master_games` of the candidate lines and is flagged.
   The explorer writes castling as `e1h1`; the script reads it as `e1g1`.
6. Ties go to the first move by UCI and are flagged.

Reproduce from the repository root (no network once `masters_extra.json`
exists; two runs gave byte-identical `main_lines.csv`):

```
python docs/topics/learning-redesign/evidence/main-lines/main_lines.py
```

Output of the run on 2026-12-09, kept as `main_lines_2026-12-09.csv` and
`main_lines_summary_2026-12-09.json`:
`rules: {'book': 19, 'masters': 36, 'rival': 17} | network: {'fetched': 0, 'failed': 0} | flagged families: 38`

## The catalog of 2026-12-23

The app's catalog gained 29 families that day
([Catalog & Data](../../../catalog-data/catalog-data.md#catalog-shape-since-2026-12-23)).

- **The 72 earlier families keep their rows.** Their main lines are all still
  learnable with the same moves, so the script copies them. The switch does not
  change what an opening teaches first. This is the agent's choice.
- **The 29 new families are named by `masters`.** No reference was read for them;
  `book_lines.py` says `NOT_RESEARCHED`. 25 of them have one learnable line. The
  other four: Nimzo-Larsen Attack 153, Amazon Attack 582, Rat Defense 895 and Slav
  Indian 657.
- **One of them rests on a fallback.** For the Nimzo-Larsen Attack the counts after
  `1.b3` and after `1.b3 e5 2.Bb2 Nc6` are missing. Nothing was fetched, so the
  two splits compare the stored `master_games` of the lines, and the row is flagged.
- **Output:** `rules: {'book': 19, 'masters': 65, 'rival': 17}`, 39 families flagged,
  no network request. A second run gave the same `main_lines.csv`.

**The rule run again for every family is not used** (`--all`, tried on 2026-12-23
without network). It would change eight main lines; the owner decided the same day to
"Keep all as now" ([decision](../../../../open/catalog-rebuild.md#7-decisions)):

| Family | Main line kept | The rule on the new catalog |
|---|---|---|
| Bird Opening | 185 | 1223, which starts with 1.e4 |
| Polish Opening | 85 | 223, which starts with 1.Nf3 |
| Nimzowitsch Defense | 847 | 881 |
| Elephant Gambit | 2164 | 2162, on missing counts |
| Grob Opening | 26 | 33, on missing counts |
| Indian Defense | 666 | 3539, on missing counts |
| King's Pawn Opening | 1844 | 1842, on missing counts |
| Mikenas Defense | 526 | 525, on missing counts |

The run lacked 13 counts. For Bird and Polish the rule follows the move masters play
most from the first position, where a line now reaches the opening by another first
move; that is not what a player who picks "Bird Opening" expects.

## Results

The tables below are of the run of 2026-12-09.

| Rule used | Families |
|---|---|
| `book` | 19 (17 AGREE, 2 PARTIAL) |
| `rival` | 17 |
| `masters` | 36 (11 NOT_IN_CATALOG, 25 NONE) |

Full table: `main_lines.csv` (one row per family: rule, line id, name, moves,
own moves, book plies covered, flags, notes).

### Caro-Kann Defense (family 17, Black)

| Field | Value |
|---|---|
| Rule used | `book` (AGREE) |
| Book line | 1.e4 c6 2.d4 d5 3.Nc3 dxe4 4.Nxe4 Bf5 5.Ng3 Bg6 6.h4 h6 7.Nf3 Nd7 8.h5 Bh7 9.Bd3 Bxd3 10.Qxd3 |
| Main line | 1193, Caro-Kann Defense: Classical Variation, Lobron System |
| Moves | 1.e4 c6 2.d4 d5 3.Nd2 dxe4 4.Nxe4 Bf5 5.Ng3 Bg6 6.h4 h6 7.Nf3 Nd7 8.h5 Bh7 9.Bd3 Bxd3 10.Qxd3 e6 11.Bd2 Ngf6 12.O-O-O Be7 |
| Plies / own moves | 24 / 12 |
| Book plies covered | 19/19 |
| Flags | transposition (3.Nd2 instead of 3.Nc3, same position after 4.Nxe4); split at ply 20 decided by a fresh explorer answer |

### Alekhine Defense (family 1, Black)

| Field | Value |
|---|---|
| Rule used | `book` (AGREE) |
| Book line | 1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.Nf3 Bg4 5.Be2 |
| Main line | 1005, Alekhine Defense: Modern Variation, Flohr Variation |
| Moves | 1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.Nf3 Bg4 5.Be2 c6 |
| Plies / own moves | 10 / 5 |
| Book plies covered | 9/9 |
| Flags | none. Note: 5...c6 is the only catalog continuation; masters play 5...e6 more (1,899 against 1,069 games) |

## Flags

- Partial coverage: Benoni 20/21, Ponziani 9/12 (`book`); Dutch Leningrad 8/9,
  Scotch Mieses 11/15, King's Gambit Kieseritzky 10/24, Queen's Gambit
  Exchange 17/21 (`rival`).
- Transposition (the line reaches the book position by another move order):
  Caro-Kann 1193, Catalan 3528 (reaches the Closed Catalan from a Slav move order), Grünfeld 3472, Old Indian 681, Semi-Slav 3312,
  Queen's Gambit 3230.
- Stop with continuation: Catalan, the walk stopped at line 3528 although one
  learnable line continues from it.
- Tie: Bird Opening, after 1.f4 d5 2.e4 dxe4 3.Nc3 Nf6, 4.Qe2 and 4.Ne2 have equal master games; took 4.Qe2 (line 185, Williams Gambit).
- Cache miss decided by a fresh public explorer answer (not a fallback):
  34 families, listed per split in `main_lines.csv`. No split fell back to
  stored `master_games`.

## Known weaknesses

- Caro-Kann: Wikipedia also says the Advance became the most popular line in
  the 21st century; the book rule still picks the Classical.
- Alekhine: the catalog continues 4.Nf3 Bg4 5.Be2 only with 5...c6 (Flohr),
  the masters' second choice; 5...e6 is not in the catalog.
- Rival comparisons can be close: French Winawer 32,693 against Classical
  32,266 at 3.Nc3; Pirc Austrian 4.f4 5,246 against Classical 4.Nf3 4,752.
  The rivals compared are only those the research listed (for example the
  Sicilian list has no Sveshnikov).
- Comparing rivals by the move where they diverge means the Dutch is first
  decided on White's second move (2.c4 against 2.e4), then on Black's choice.
- Rival lines written only to a move (English 1...Nf6, Nimzowitsch 2.Nf3,
  Réti 2...d4) are covered fully by short trunks; the rest of the line is the
  masters walk.
- `notes` in `main_lines.csv` lists every step where the only catalog move is
  not the masters' first choice; these show where the catalog, not the rule,
  limits the main line.
- Shared-cache counts (2026-12-01) and fresh counts (2026-12-09) are mixed.

## Files

| File | What it is |
|---|---|
| `book_lines.py` | Book lines, rivals, sources and status per family, as data |
| `main_lines.py` | Applies the rule; writes the two outputs below |
| `minichess.py` | Legal moves and SAN/UCI conversion |
| `masters_extra.json` | Explorer answers for positions the shared cache lacks (castling as `e1g1`) |
| `main_lines.csv` | One row per family of the app's catalog; `backend/opening_walk.py` reads it |
| `main_lines_summary.json` | Input hashes and counts, counts per rule and status, flags |
| `main_lines_2026-12-09.csv`, `main_lines_summary_2026-12-09.json` | The same for the 72 families of the catalog of 2026-12-08, which the Learning pages show |
