# Catalog rebuild analysis

The scripts, cached masters counts and outputs behind the numbers in the
[catalog rebuild proposal](../../../../open/catalog-rebuild.md). They read the
seed catalog without changing it and write only into this folder. This is
analysis evidence for a proposal, not the catalog import tool; that tool was
built on 2026-12-08 ([catalog rebuild, section 6](../../../../open/catalog-rebuild.md#6-the-import-tool)).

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
| `online.py`, `online.json` → `online_review.csv`, `online_review.json` | Lichess online-games counts for the 221 lines CR12 keeps for review, split by count, own moves and family (added 2026-12-07); `masters.py` gives it the shared `fetch()` |
| `mix.py` → `mix.csv`, `mix.json` | Per-move shares of masters and online counts, measured from each family's first position, for a CR12 rule that mixes both databases and allows for line length (added 2026-12-07; the share was rejected, see below) |
| `online_nobullet.py`, `online_nobullet.json` | Lichess online counts without bullet for the 1,384 lines after trim and merge and the 82 family roots (added 2026-12-07) |
| `mixed_rule.py` → `mixed_rule.csv`, `mixed_rule.json` | A proposed CR12 that mixes masters and online counts relative to line length, against today's outcomes (added 2026-12-07) |
| `extend_online.py` → `extend_online.csv`, `extend_online.json`; with argument `0.05` → `extend_online_floor0.05.*`; with `0.05 drop` → `extend_online_floor0.05_drop.*` | CR13 with a fallback to online moves where master games run out, on the lines `mixed_rule.py` extends (added 2026-12-07) |
| `build_final.py` → `cards_final.json`, `rebuild_final.json`, `trees_final.json`, `final_summary.json` | The accepted rules end to end on the case-split lines, then parents and headings recomputed by `rebuild.py` on the lines kept (added 2026-12-08) |
| `tool_summary.json` | The summary the import tool `backend/catalog_build.py` printed for the seed catalog, to compare with `final_summary_notraps.json` (added 2026-12-08) |
| `split_cards.py` → `cards_split.json`; then `classify.py` and `extend.py` with the suffix `_split` → `decisions_split.csv`, `classify_split.json`, `natural_split.csv`, `final_split.csv`, `extend_split.json` | The lines left after trim and merge with the case split of CR6, and the master-games steps on them (added 2026-12-03) |

A position key is the piece placement and the side to move. Castling rights
and en-passant squares are ignored; two positions that differ only in those
would count as one. Move names of stored lines are built by `board.py`, not by
a chess library, and carry no check signs. The moves added by extension
(`extension` in `final.csv`, `natural_extension` in `natural.csv`) are named
by the masters explorer and do carry them, as in `6.Bb5+`.

## Reproduce

Since 2026-12-08 `backend/tempo_demo.sqlite` holds the rebuilt catalog. The
seed catalog every run below read is kept, byte for byte (SHA-256
`5eb848f1...`), as `backend/catalog_data/source_catalog.sqlite`; give that
path wherever a run section names `backend/tempo_demo.sqlite`.
Rerun from it on 2026-12-08, `findings.py` and `rebuild.py` gave the same
outputs except the `source` field, which names the path given.

From the repository root, with Python 3.14.0 and no packages beyond the
standard library:

```
python docs/topics/catalog-data/evidence/rebuild-analysis/findings.py backend/catalog_data/source_catalog.sqlite
python docs/topics/catalog-data/evidence/rebuild-analysis/rebuild.py backend/catalog_data/source_catalog.sqlite
python docs/topics/catalog-data/evidence/rebuild-analysis/classify.py
python docs/topics/catalog-data/evidence/rebuild-analysis/extend.py
python docs/topics/catalog-data/evidence/rebuild-analysis/transpositions.py backend/catalog_data/source_catalog.sqlite
python docs/topics/catalog-data/evidence/rebuild-analysis/split_cards.py backend/catalog_data/source_catalog.sqlite
python docs/topics/catalog-data/evidence/rebuild-analysis/classify.py cards_split.json _split
python docs/topics/catalog-data/evidence/rebuild-analysis/extend.py cards_split.json _split
```

`python docs/topics/catalog-data/evidence/rebuild-analysis/masters.py` fills
the cache for every line in `cards.json`; `classify.py` and `extend.py` fetch
any position they need that the cache lacks, one request per second. With the
committed cache the commands above make no network request.
`python docs/topics/catalog-data/evidence/rebuild-analysis/online.py`
reads `final.csv` and the committed `online.json`; it needs a personal
Lichess token (`~/.lichess-token` or `LICHESS_TOKEN`) only for a position
the cache lacks.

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

## Online counts for the lines kept for review (2026-12-07)

**Question.** The owner decided on 2026-12-07 that CR12 must also check
general online games, and asked why the agent expected online counts to
settle many of the 221 lines CR12 keeps as rare among masters. The agent's
expectation, stated before the run: most of the 221 are gambit and trap
lines that club players play online, so many will have large online
counts; the deepest lines may stay rare online too. Exploratory
investigation; no figure planned; it informs how CR12 uses online counts.
Budget: one run of about 5 minutes, one request per second.

**Method.** `online.py` takes the 221 rows of `final.csv` with the decision
"review (rare at master level)" and, for each line's end position, asks
`https://explorer.lichess.ovh/lichess` for the number of games that reach
it, with the explorer's defaults: every speed, bullet included, and every
rating group. It splits the counts by own moves and by the six families
with the most lines. The cut points 100, 1,000 and 10,000 games are for
reading the spread, not proposed thresholds. `fetch()` moved from `get()`
in `masters.py` into a shared function; with it, `classify.py` and
`extend.py`, with and without `_split`, rewrote their committed outputs
unchanged.

**Results** (`online_review.json`, per line in `online_review.csv`):

| Own moves | Lines | Online games, quartiles | 100 or more | 1,000 or more | 10,000 or more |
|---|---:|---|---:|---:|---:|
| 5 or 6 | 100 | 1,287; 7,270; 83,532 | 90 | 77 | 49 |
| 7 or 8 | 59 | 216; 2,049; 24,720 | 48 | 35 | 19 |
| 9 or more | 62 | 27; 446; 2,954 | 38 | 25 | 7 |
| **All** | **221** | **211; 2,704; 26,534** | **176** | **137** | **75** |

- The expectation holds for the shallower lines and weakens with depth: the
  median online count falls from 7,270 games at 5 or 6 own moves to 446 at
  9 or more.
- The largest counts are gambits and traps: the Petrov Stafford Gambit
  Accepted lines (4,915,540 and 4,120,671 online games against 6 and 3
  master games), the Blackmar-Diemer Ryder Gambit (2,578,439) and the
  Zukertort Tennison Gambit, Brigg's Trap (1,734,889, 0 master games).
- 45 lines have fewer than 100 online games, among them deep 19th-century
  analysis such as the Evans Gambit, Mortimer-Evans Gambit (13 own moves, 1
  game) and the Ruy Lopez Open, Tarrasch Trap (13 own moves, 8 games). One
  line has none: the Scotch Sea-Cadet Mate (10 own moves).
- By family, lines with 100 or more online games: King's Gambit 27 of 40,
  Italian Game 26 of 32, Ruy Lopez 17 of 25, Queen's Gambit 12 of 17,
  Scotch Game 12 of 13, Blackmar-Diemer Gambit 8 of 8.

**Limits.** The online database is far larger than the masters database
(3.d4 in the Scotch alone is reached in 139,128,387 online games), so an
online threshold cannot reuse the masters thresholds. Counts include bullet
games, whose exclusion W1 of the Learning and Repeating plan suggests, and
every rating group; neither filter was tried. Only the 221 lines kept for
review were fetched, not the lines CR12 drops or extends. No CR12 outcome is
recomputed. Counts change as games are added.

**Run.** 2026-12-07, Windows 11, Python 3.13.5, from the repository root at
`ef87436` with uncommitted record edits; one probe request, then 221
positions in one run with three waits after HTTP 429; a second run read
only the cache and wrote the same outputs. SHA-256: `online.json`
`d071d947c1fb7c374fbd03cbe4a284adf0555f3e5fd17116cad82052ed58bacf`,
`online_review.csv`
`387eca0ae7ab7534c24f108bcebbe373d6d21ef10e94ef36e7e8b3c0c8acafbc`,
`online_review.json`
`d1d9ddc0e155a817b595bc70e9a3da3169dbb4add165350acc5ffdcf198739b0`.

Total after attempt 1: 1 attempt, 1 usable result, 91 lines of supporting
code (`online.py`) and no tests, about 3 minutes of the person's time (creating and
storing the token).

## Mixing masters and online counts with line length (2026-12-07)

**Question.** The owner asked on 2026-12-07 for a CR12 drop rule that
mixes online and masters counts and allows for longer lines being played
less, "simply because it is unlikely that everyone plays well".
Exploratory; no figure planned; it informs the CR12 rule.

**Attempt 1, per-move share (rejected).** `mix.py` fetched the 82 family
roots of `cards.json` online (and the 16 missing from `masters.json`) and
the 168 lines CR12 drops, then computed for every line (games at its end /
games at its family's first position) ^ (1 / plies between them), with a
count of 0 taken as 0.5. Deciles in `mix.json`: median masters share 0.516
for kept lines, 0.32 for lines kept for review, 0.172 for dropped lines.
Rejected because it forgives depth far too much: the Scotch Sea-Cadet Mate
(0 master and 0 online games, 15 plies) scores 0.42 in masters, above most
dropped lines, and the Center Game Hall Variation (1,202,244 online games,
4 own moves) scores only 0.25 online. 12 dropped lines and 2 kept for review
end on their family's first position, so they have no share.

**Attempt 2, a threshold relative to lines of the same length (masters
only).** Median master games of the 1,080 kept and kept-for-review lines
rise from 149 at 5 own moves to 278.5 at 7, then fall: 188 at 8, 78 at 9,
62 at 10, 45.5 at 11 and 29 at 12 or more. A threshold of 5% of the median
of all lines with the same own moves (6.2 games at 5 own moves, 1.5 at 12
or more) keeps 853 of the 859 kept lines and passes 29 of the 221 kept for
review on masters counts alone. The same threshold on online counts needs
online counts for all lines, which are not fetched; the online counts of
the 221 and the 168 are not a fair sample of the catalog.

**Run.** 2026-12-07, Windows 11, Python 3.13.5, `mix.py` from the
repository root; the two checks of attempt 2 ran as one-off commands on
`mix.csv` and are not kept as a script. Three waits after HTTP 429. SHA-256:
`online.json` `849f87239754e02d34d2f505e610dc4862e2d368ca274b6c2cfcfd5ce6ab8ded`
(now with the roots and dropped lines), `masters.json`
`fd8334e9207968ea88deaa7e6b3803a25d458fae0014295b398d016e5c013158`,
`mix.csv` `c252f6ab82db63de338d9839fee5b1006373f48e5eefc92b468f97b2d50b3c8f`,
`mix.json` `71c84e1015a191371641e0d76760b46900975c7620c750e80a4e04ffb22101fc`.

Total after attempt 2: 2 attempts, 1 usable result, 90 lines of supporting
code (`mix.py`) and no tests, no further time of the person's.

### Attempt 3: the whole catalog, without bullet (2026-12-07)

The owner asked to fetch online counts for every line and to leave bullet
out. `online_nobullet.py` fetched, for the 1,384 lines of `decisions.csv`
at the end CR12 judges and the 82 family roots, 1,424 positions with speeds
blitz, rapid, classical and correspondence, in one run of about an hour
with a wait after HTTP 429 about every 50 requests. Without bullet the
Scotch after 3.d4 has 103,269,652 online games instead of 139,128,387.

`mixed_rule.py` applies the agent's proposed rule, not accepted: a line
passes a database when its count is at least a share of the median count
of all 1,384 lines with the same own moves (12 or more pooled); it is
played enough when it passes masters or online; joke names need a higher
share; then trap keep, joke not played enough drop, under 5 own moves
extend or drop, otherwise keep or drop, with no "kept for review". Median
online games without bullet by own moves: 74,197 at 5, 45,081.5 at 6,
23,639.5 at 7, 17,124 at 8, 6,754 at 9, 5,091 at 10, 3,667 at 11 and 781
at 12 or more; masters: 124, 192, 275.5, 175, 78, 62, 41 and 29.

With jokes at 50% (`mixed_rule.json`, `shares`):

| Share | Keep | Extend | Drop | Kept for review today: kept; dropped | Dropped today: kept; extended | Kept today: dropped |
|---|---:|---:|---:|---|---|---:|
| 2% | 1,029 | 240 | 115 | 163; 58 | 7; 104 | 0 |
| 5% | 992 | 235 | 157 | 128; 93 | 7; 99 | 2 |
| 10% | 963 | 231 | 190 | 107; 114 | 7; 95 | 10 |

Of the 70 joke-named lines at share 5% (`jokes_at_share_0.05`), a joke
share of 5% drops 21, 10% drops 28, 25% drops 35 and 50% drops 40.

- The first run let the `trap` column of `decisions.csv` decide the
  protected traps; that column marks the 13 named traps and mates, so the
  four protected traps were extended. The script now takes them from the
  decision "keep (protected: online trap)"; the numbers above are from the
  corrected run.
- 99 lines dropped today as rare short lines would now be extended, 46 of
  them with fewer than 10 master games at their end. CR13 extends along
  masters moves only while 10 or more master games reach the position, so
  those 46 cannot take a step as CR13 stands, and would stay learnable
  under 5 own moves. Extension along online moves is not designed or run.
- The extension, merge and heading steps after CR12 are not rerun.

**Run.** 2026-12-07, Windows 11, Python 3.13.5, from the repository root.
SHA-256: `online_nobullet.json` `32b989cd70e3856502573be211b6d3042ee0820172e323070adcf08a9865947f`,
`mixed_rule.csv` `d0aaa9708f38a041e8538a24d84ff8300c77b72abd9501e8391da0d2d4902854`, `mixed_rule.json`
`95a00bf27ccec8dd9b1b2cccbf179ae51f40c3d092b7d9684b51b1ac65e2a814`.

Total after attempt 3: 3 attempts, 2 usable results, 332 lines of
supporting code (`online.py`, `mix.py`, `online_nobullet.py`,
`mixed_rule.py`) and no tests, about 3 minutes of the person's time.

### Attempt 4: extending along online moves (2026-12-07)

The owner chose on 2026-12-07 to extend along online moves where master
games run out, rather than drop the 46 short lines CR13 could not extend.
`extend_online.py` takes the lines `mixed_rule.py` marks at share 5% with
joke share 10% (column `joke_0.1`; the joke share is the agent's
recommendation, not decided) and runs CR13's hybrid rule, except that a
step whose masters position has too few games follows the online moves
without bullet. The extended line then merges into a learnable line it
reaches, as in `extend.py`.

**Variant 1** (no argument): the online bar is the masters bar times the
ratio of typical online to typical masters games for the line's own moves
(about 1,443 at 4 own moves, so 14,433 online games below the floor). Of
240 lines extended, 46 used online moves and 6 merged after extension;
1,233 lines are learnable, median 6 own moves, but 28 are under 5 own
moves: the 4 protected traps and 24 extended lines that stopped at once.
Their online counts at the end are often above the bar, but the position
after the opponent's next move is not, so the step is undone.

**Variant 2** (argument `0.05`): below the floor, the online bar is the
CR12 pass bar, 5% of the typical online count for the line's own moves
(5,340 games at 4 own moves). 63 extended lines used online moves; 1,233
learnable, median 6, and 11 under 5 own moves: the 4 protected traps and 7
lines that passed CR12 on masters counts of 8 to 14 games but whose next
positions have fewer than the masters floor of 10 and too few online games,
such as the English Opening, Porcupine Variation (13 master, 1,700 online).
Caro-Kann: 24 kept, 15 extended, 1 merged, 1 dropped; Scotch: 23 kept, 2
extended, 2 dropped.

Example, variant 1: the Caro-Kann Ulysses Gambit (3 own moves, 7 master
games) grows along online moves alone to 9 own moves and stops at a rare
position.

**Limits.** Headings and merges between extended lines and lines merged at
trim are not recomputed; the CR13 masters values are unchanged.

**Run.** 2026-12-07, Windows 11, Python 3.13.5, from the repository root;
variant 1 fetched 287 online and 349 masters positions, variant 2 24 and 24.
SHA-256: `online_nobullet.json`
`1b7e38fe1d62427a1b711f1a3c5f33565d03344915e84bd63bc3c3ddd036329b`,
`masters.json` `b79d3f9fcfb9f5d0420716d3f64297f5683524971b02adbcb087c05f86f93dd9`,
`extend_online.csv` `13f5e42151ff873359eabbcad7a18792a5aafba3921161f2ccc20578799c6fad`,
`extend_online.json` `fcada4d5d7fa065a1999e32815aa4d3477fed114688a89502c2019368207501f`,
`extend_online_floor0.05.csv`
`5d6c48e0aafc8fc7543c5594485dc3b93eb4e0876ed3ae5bd9a335c7abfd63d9`,
`extend_online_floor0.05.json`
`8f21e682e48525500c7393f33d77145aa60ed40dc452501192eaa9e3aafef90c`. The two
JSON hashes are those written on 2026-12-08, after `extend_online.py`
gained the keys `drop_short` and `dropped_short`; the CSVs are byte for
byte the same.

Total after attempt 4: 4 attempts, 3 usable results, 495 lines of
supporting code (`online.py`, `mix.py`, `online_nobullet.py`,
`mixed_rule.py`, `extend_online.py`) and no tests, about 3 minutes of the
person's time.

### Attempt 5: dropping lines that cannot reach 5 own moves (2026-12-08)

The owner decided on 2026-12-08 to drop the 7 lines of variant 2 that
cannot be extended to 5 own moves. `extend_online.py 0.05 drop` marks an
extended line that stays under the floor "drop (cannot reach the floor)"
before merges are checked. Result (`extend_online_floor0.05_drop.json`):
7 dropped, 233 extended, 6 of them merged after extension, 63 using online
moves; 1,226 learnable lines, median 6 own moves, and only the 4 protected
traps under 5 own moves. Learnable lines by own moves: 3: 1, 4: 3, 5: 349,
6: 274, 7: 205, 8: 137, 9: 107, 10: 89, 11: 26, 12: 15, 13: 14, 14: 5,
18: 1. The Caro-Kann and the Scotch are unchanged from variant 2. The run
fetched nothing; `extend_online.py` with no argument and with `0.05`
rewrote their CSVs unchanged.

**Run.** 2026-12-08, Windows 11, Python 3.13.5, from the repository root.
SHA-256: `extend_online_floor0.05_drop.csv`
`97a66bb217c3263266f8d0e7ee78c8ea34bbb534a9e924d87f4b5adf8a7fb7c5`,
`extend_online_floor0.05_drop.json`
`de927d9f6f9607f5f132446d7e6455e99dce0da2a4cf7d26ee2bc627f0fc9dae`.

Total after attempt 5: 5 attempts, 4 usable results, 501 lines of
supporting code and no tests, about 3 minutes of the person's time.

## The full rebuild with the accepted rules (2026-12-08)

The owner asked on 2026-12-08 to run the full rebuild with the accepted
rules. Steps, from the repository root:

```
python docs/topics/catalog-data/evidence/rebuild-analysis/mixed_rule.py _split
python docs/topics/catalog-data/evidence/rebuild-analysis/extend_online.py 0.05 drop _split
python docs/topics/catalog-data/evidence/rebuild-analysis/build_final.py backend/tempo_demo.sqlite
```

`mixed_rule.py`, `extend_online.py` and `rebuild.py` gained optional
suffix arguments; with their earlier arguments they rewrote their outputs
byte for byte. `mixed_rule.py _split` applies the mixed CR12 to the 1,408
lines of `decisions_split.csv` (it fetched the online counts of the 24
restored lines). Typical counts of its 1,408 lines by own moves: 3: 177 master and 433,893 online, 4: 77 master and 106,796 online, 5: 124 master and 74,197 online, 6: 195 master and 46,821 online, 7: 283.5 master and 24,590.5 online, 8: 191 master and 17,743.5 online, 9: 81 master and 6,777 online, 10: 80 master and 5,091 online, 11: 45.5 master and 4,250.5 online, 12 or more: 31 master and 760 online games. Its summary counts 1,012 kept, 238 extended and 158 dropped at a joke share of 50%; an earlier version of this entry gave them as the counts at 10%, which was wrong. At the accepted 10%, `final_summary.json` gives 4 protected, 1,015 kept, 243 extended and 146 dropped. `extend_online.py 0.05 drop _split`: 236 extended, 64 using
online moves, 7 merged after extension, 7 dropped as unable to reach 5 own
moves; **1,248 learnable lines**, median 6 own moves, 4 under 5 (the
protected traps). Caro-Kann 39 learnable, Scotch 25.

`build_final.py` writes those 1,248 lines, with their extended moves, and
the 733 seed heading rows whose moves start at least one of them into a
temporary catalog, then runs `rebuild.py` on it with the suffix `_final`
and a new option `split`, under which its merge step leaves case-3b
transpositions alone. Result (`rebuild_final.json`): 364 new headings, 108
positions reached by two move orders, 1,227 learnable lines; Caro-Kann 39
lines and 14 new headings, Scotch 25 and 5.

**Findings that the accepted rules do not settle:**

- *Case 3b against position parents.* The tree step still merges 21
  lines: 3 through the same moves or cases 1, 2 and 3a, which CR6 merges,
  and 18 case-3b lines, which CR6 keeps. Of the 18, 2 end on the same
  position as another learnable line, and 16 end on a position inside a
  longer learnable line's route, such as Queen's Gambit Declined,
  Cambridge Springs Defense, Bogoljubow Variation, and Semi-Slav Defense,
  Chigorin Defense. With parents by position (CR9), such a line's end is
  an inner node of the tree, and decision 8 makes inner nodes unlearnable.
  The earlier "with the case split" counts added the 3b lines without
  building a tree, so they did not meet this. If the 18 stay learnable,
  the catalog has 1,245 learnable lines.
- *The same moves in two families.* Trimming inside each family (CR2)
  leaves four pairs of rows of different families with identical moves,
  which CR16's unique `moves_uci` forbids: King's Indian Attack, with Bf5
  (248) and Réti Opening, Anglo-Slav Variation, with g3 (311); English
  Opening, Symmetrical Variation (464) and Queen's Gambit Declined,
  Semi-Tarrasch Defense (3260); Benoni Defense, King's Pawn Line, with Bg5
  (728) and King's Indian Defense, Steiner Attack (3816); and the learnable
  Vienna Gambit, with Max Lange Defense, Hamppe-Muzio Gambit (1913) with
  the heading Vienna Game, Hamppe-Muzio Gambit (1928). The first three
  pairs are already in `cards.json` and `cards_split.json`. The temporary
  catalog drops the uniqueness constraint.
- *Families with no learnable line.* Ten families keep no line: Amar
  Opening, Barnes Opening, Dresden Opening, Hungarian Opening, Kádas
  Opening, Mexican Defense, Nimzo-Larsen Attack, Sodium Attack, Van't
  Kruijs Opening and Ware Opening. The temporary catalog leaves them out.

**Limits.** The drawn trees and the database page are not redrawn from
`trees_final.json`; new headings' names are generated, as accepted.

**Run.** 2026-12-08, Windows 11, Python 3.13.5, at `ef87436` with
uncommitted changes. SHA-256: `mixed_rule_split.csv`
`bf6e5051a086baf7ab57991428f0943f345129d49ba961e98e5dbf100ddaccad`,
`mixed_rule_split.json`
`38dc699773aa3146fe1bd362b79b236c9093fc3abe9e20138336fb404e333cf4`,
`extend_online_floor0.05_drop_split.csv`
`17a11ee8d8d2f633f1ed3cac435d53a5b4430432d8095453439e7e19528bcc65`,
`extend_online_floor0.05_drop_split.json`
`e87492e4946b6e97b0f876c0ba2726a02b6d59ed45ae1aae8c536935e0708767`,
`cards_final.json` and `rebuild_final.json`: see the next section, which
supersedes them,
`trees_final.json`
`1260533618ef8525d35d4463f67678f1b6bb3e55f098ca691b849427bd1b11f8`,
`online_nobullet.json`
`5be9ceebe8acc7d9f52f0722bc623ebf8308a5e39d869f8c433bd230fa8dcba5`,
`masters.json`
`2cfc28828c769f1b39918747187a001b070e9ad88d6a28b7f6374f6cac5e1912`.

Total after attempt 6: 6 attempts, 5 usable results, 614 lines of new
supporting code (`online.py`, `mix.py`, `online_nobullet.py`,
`mixed_rule.py`, `extend_online.py`, `build_final.py`) besides the options
added to `rebuild.py`, and no tests; about 3 minutes of the person's time.

### Case-3b lines kept learnable (2026-12-08)

The owner decided on 2026-12-08 to keep the 18 case-3b lines learnable
("Keep them learnable"). `build_final.py` now adds them back to
`cards_final.json` after the tree step, each with
`inner_transposition`, the line whose route reaches its end. Result:
**1,245 learnable lines**, median 6 own moves, 4 under 5 (the protected
traps); Caro-Kann 39, Scotch 25. The tree, the 364 new headings and the 108
positions reached by two move orders are unchanged. `build_final.py` also
replaces the temporary catalog's path in `rebuild_final.json` with a fixed
text, so two runs give identical files.

**Run.** 2026-12-08, Windows 11, Python 3.13.5; two runs identical.
SHA-256: `cards_final.json`
`c6d64d08827c1396a9eb798417f317386552552783de93c1ce1759244a3b511e`,
`rebuild_final.json`
`9f9c564b4f078199dd2d919b2141e486088bf857546f741e527a6101618d71f6`,
`trees_final.json`
`1260533618ef8525d35d4463f67678f1b6bb3e55f098ca691b849427bd1b11f8`.

`build_final.py` then gained `final_summary.json`: every count from
today's catalog to the rebuilt one, for the catalog, the Caro-Kann and the
Scotch, with checks that the counts add up; the proposal's section 4 is
written from it. SHA-256 `2c7bd912f9ad03949d0b0924d27d9af5060c6ae89934ddd36483d49df387d753`;
the three files above are unchanged by it.

Per family, from `mixed_rule_split.csv` and
`extend_online_floor0.05_drop_split.csv`: in the Caro-Kann the only line
CR12 drops is the joke-named Spike Variation, Scorpion-Grob Gambit; the
Martian and Alien Gambits, dropped by the masters-only rule, are kept, and 4
of its 16 extended lines use online moves. In the Scotch, of the 13 lines
the masters-only rule kept for review, 11 are kept and 2 dropped: the
Horwitz Attack, Blackburne Variation and the Sea-Cadet Mate.

Total after attempt 7: 7 attempts, 6 usable results, 735 lines of new
supporting code and no tests, about 3 minutes of the person's time.

## Without the trap protection (2026-12-08)

The owner asked on 2026-12-08 to lengthen the four protected traps to at
least 5 own moves, "perhaps by eliminating the protection as we now have
online games loaded". `mixed_rule.py` gained a second argument `notraps`,
`extend_online.py` a fourth argument that picks that variant, and
`build_final.py` a second argument for it; without them each script
writes what it wrote before. Commands, from the repository root:

```
python docs/topics/catalog-data/evidence/rebuild-analysis/mixed_rule.py _split notraps
python docs/topics/catalog-data/evidence/rebuild-analysis/extend_online.py 0.05 drop _split _notraps
python docs/topics/catalog-data/evidence/rebuild-analysis/build_final.py backend/tempo_demo.sqlite _notraps
```

**Result** (`final_summary_notraps.json`): the four traps go through CR12
like any line, are played enough online and are extended: Englund Gambit,
Stockholm Variation from 3 to 5 own moves (4.Nc3 Nxe5 5.Nd5 Nxf3+, online
moves); Italian Game, Jerome Gambit from 4 to 7 (4…Kxf7 5.Nxe5+ Nxe5
6.Qh5+ Ng6 7.Qxc5, online moves); Latvian Gambit Accepted, Foltys Variation
from 4 to 5 (5.Nc3 Qf7, master moves); Ruy Lopez, Halloween Attack from 4
to 5 (4…Nxe5 5.d4, online moves). 247 lines are extended instead of 243,
67 of them using online moves instead of 64; no learnable line is under 5
own moves. The learnable count (1,245), the 72 families, the 364 new
headings and the Caro-Kann and Scotch trees (`trees_final_notraps.json`
is byte for byte `trees_final.json`) do not change. Learnable lines by own
moves: 5: 357, 6: 276, 7: 210, 8: 139, 9: 108, 10: 92, 11: 27, 12: 16,
13: 14, 14: 5, 18: 1.

The run fetched 13 online and 16 masters positions along the new
extensions. Rerunning the earlier commands of the full run rewrote their
outputs byte for byte, except `extend_online_floor0.05_drop_split.json`,
whose `fetched_now` and `masters_fetched_now` are now 0 instead of 2 and 2
because the positions are cached; its SHA-256 is now
`ce6eeea4ca2da9d9f1747c2f853ee5c8b6eddd234ac83783a3ed2c8ee3c429a2`.

**Run.** 2026-12-08, Windows 11, Python 3.13.5. SHA-256:
`mixed_rule_split_notraps.csv`
`819852596ccc7542face75a48a533fc70984062ec9d6d6b4284f08595ade8b25`,
`mixed_rule_split_notraps.json`
`e98ffd6cba157059fd339d2d45e81dee52a87c19e1c4ec2042a4d8edfbaa5372`,
`extend_online_floor0.05_drop_split_notraps.csv`
`1046ff9a8e8dccb3024d2a3452c2b8f4218013b691d82e9cb77a8637537a50dc`,
`extend_online_floor0.05_drop_split_notraps.json`
`20d8accb7918c71e167e9895022ca0a1d229cc1212d451a8572db0fce6e271b1`,
`cards_final_notraps.json`
`3d46c6cd3623b3897023ba8c4375bf29e36356300ac8e4d14c6164076a2a2d92`,
`rebuild_final_notraps.json`
`f62411b5affd9be31a431197b627a6b6b21e5a8b2dbc2e0221d40e98f7bbfb45`,
`final_summary_notraps.json`
`c757f84087bb540c60b1635fef6bae66dd2e28954261fa0eab94568af753af9a`,
`online_nobullet.json`
`2e04b79c6dd8f167e8ad3d327a6d8191faa1c8d27a1fad16ffc63bfc73241169`,
`masters.json`
`401c21c9c85358dc7a8c6a082d1edafb3eafd9e757c844444a787a31d58051ef`.

Total after attempt 8: 8 attempts, 7 usable results, 727 lines of new
supporting code and no tests, about 3 minutes of the person's time.

## The import tool against this analysis (2026-12-08)

The import tool `backend/catalog_build.py`, built on 2026-12-08, implements
the accepted rules on its own code, with the `chess` package for moves and
positions. It ran on the seed catalog with counts files copied from
`masters.json` and `online_nobullet.json`, after fetching the counts of one
line the analysis never looked up:

```
python -m backend.catalog_build --source backend/tempo_demo.sqlite --out <new file> --summary docs/topics/catalog-data/evidence/rebuild-analysis/tool_summary.json
```

Against `final_summary_notraps.json`: 72 families with the same ten
dropped; 1,406 lines after trim and merge against 1,408; 1,243 learnable
against 1,245, median 6 own moves, none under 5; the same drops and merges
after extension; 362 new headings against 364; 16 learnable lines with
lines below them. The tool applies the case split of CR6 in its first
merge, while this analysis merged every case and restored the case-3b lines
afterwards, so a few lines merge differently. This is a comparison of two
implementations on the same inputs, not a new measurement.

**Run.** 2026-12-08, Windows 11, Python 3.13.5, `chess` 1.11.2. SHA-256:
`tool_summary.json`
`74ccdf5ca00e392f7a2f30529b63dd535b6b04bf88c3cb96f8d54f3215c55104`,
`backend/catalog_data/masters.json`
`3b767c7aa2753e1e372af6424957db1fe64dddf1e6f7411a67261d3c95f7d787`,
`backend/catalog_data/online.json`
`960e83deb0f8ab31f72d926db8d479146e75f0322c12b60e44faa2a49ceba6d4`.
