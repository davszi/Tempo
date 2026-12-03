# Open choice: progress per line, or per line and side

Status: unresolved, under discussion. Recorded on 2026-12-03 at the owner's
request: "record the conflict, we still need to discuss it". Earlier that
day the owner said "let's lean into the redesign"; no option below is
accepted in words yet.

Owner: this document holds the conflict, the options and what waits on the
answer. The accepted rule stays
[decision 4 of the Catalog & Data record](../topics/catalog-data/catalog-data.md#4-progress-stays-per-line)
until the answer is recorded there.

## 1. The conflict

Three documents disagree on whether a player's progress depends on the side
they play.

| Document | What it says | Date |
|---|---|---|
| [Catalog & Data, decision 4](../topics/catalog-data/catalog-data.md#4-progress-stays-per-line) (accepted) | `player_lines` keeps one review schedule per (player, line); keying it on (player, line, side) is rejected. Drilling the other side is a learning aid, not a second repertoire item. | Recorded 2026-11-13 (`3dfa8d9`) |
| [Learning and Repeating redesign](learning-repeating-redesign.md#24-side), R24, R25 and W2 (proposal) | The player chooses a side when starting an opening; the other side is a separate repertoire with separate learned lines and schedules. W2 is done when "`player_lines` and study attempts carry the side". | 2026-11-30 and 2026-12-01 |
| [Catalog rebuild](catalog-rebuild.md#5-proposed-schema-additions) (proposal) | "The practice tables, `practice_events` and `player_lines`, keep their schema." Rules 3.1 and 3.2 trim and merge lines from the family's side. The owner decided on 2026-12-01 that one side per family stays. | 2026-12-01 and 2026-12-02 |

None of the three refers to the others on this point.

## 2. Why decision 4's premise does not hold under the redesign

Decision 4 assumes the side does not change what the player remembers. The
redesign's Rule 1 (R2) gives the player one own move at each of their turns
and any number of opponent moves. As Black in the Sicilian the player commits
to one Black move per position and prepares for many White moves; as White
facing the Sicilian it is the other way round. The same catalog line is a
different set of moves to recall from each side, and the two sides give
different repertoires, batches and R11 gates. One FSRS card per (player,
line) cannot hold both schedules.

## 3. Knock-on effect on the catalog rebuild

Rules 3.1 (trim the opponent's last move) and 3.2 (merge covered lines) are
applied from the family's side and change the stored moves. That removes
exactly the lines the other side needs. The rebuild's own example: the
Caro-Kann Bayonet (4.g4), Tal (4.h4), Prins (4.b4), Bronstein (4.Ne2) and
Short (4.Nf3) lines are trimmed and their names attach to one heading at
3…Bf5. For Black they test the same moves; for a White player facing the
Caro-Kann, those five 4th moves are their own choices.

## 4. Options

**A. Progress per line and side, catalog kept whole (recommended by the
agent).**

- `player_lines` is keyed on (player_id, line_id, side), side `white` or
  `black`. Decision 4 is replaced by "progress is per line and side".
- The catalog keeps full lines. The side-neutral rebuild rules stay: merging
  lines that end on the same position, parents by position, headings, the
  masters-based keep or drop, extension. Trimming and "covered by another
  line" become a per-side view, computed when the catalog is built, for
  example a table `opening_line_sides (line_id, side, end_ply, own_moves,
  covered_by)`. A line is learnable from a side when no line extends it
  (decision 8) and it is not covered from that side.
- The redesign's other storage needs (batches, the lines of a batch, and the
  batch, session number and phase on each study attempt) follow the same
  key.
- It lands with the rebuild, which already clears `player_lines` and
  `practice_events`, so nothing is migrated. R25 step 1 stores the family
  side only; step 2 changes the interface, not the schema.
- Strongest case against: the owner said on 2026-12-01 that judging a family
  from both sides "would complicate the app too much". A adds a per-side
  catalog view and per-side rules to the import tool, keeps more lines than
  the rebuild's measured 1,211 (that count assumed trimming and must be
  rerun), and a player who learns both sides of an opening has two sets of
  reviews. Whether players want the "you face it" side has not been
  measured.

**B. Keep decision 4; the redesign uses the family side only.**

- R25 step 2 (the side choice and separate repertoires) is dropped; the side
  is always the family side. The rebuild stays as proposed.
- Strongest case against: the redesign's repertoire pages already show the
  side choice, and a White player cannot build a repertoire against the
  Sicilian or the Caro-Kann.

**C. Progress per line and side, catalog trimmed as proposed.**

- `player_lines` gains the side, but rules 3.1 and 3.2 (CR4 to CR6) stay as they are.
- Strongest case against: the other side gets lines that end on its
  opponent's move and loses lines that differ only in its own moves, as in
  section 3, so its repertoire is incomplete.

## 5. What waits on the answer

- The rebuild's rules 3.1 and 3.2 (CR4 to CR6) and the design of its import tool.
- The `player_lines` key and the storage design of workstream W2.
- R25 step 2 of the redesign.
- Decision 4 of the Catalog & Data record.

When the owner answers, record the answer in the documents above and delete
this document, with approval.
