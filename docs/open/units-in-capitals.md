# Open: 30 table header cells still show their unit in capitals

Status: open, waits for a kit release. The owner decided on 2026-12-01 that a
unit inside a header the theme sets in capitals is marked with
`<span class="keep-case">` and keeps its letters. Ten header cells are marked
since commit `6f29a03`. Thirty are not, and the owner asked on the same day
for the rest to be kept as an open item: the push of that commit, the kit
release and the upgrade.

## What is verified

A Playwright scan of all 67 built pages on 2026-12-01 listed every element set
in capitals that holds a unit outside a mark, code or a formula.

- **Marked, 10 cells.** "Move times (ms)" and the mean time "(ms)" on the
  session grading page and in its record; "< 7 d", "7–30 d" and "≥ 30 d" on
  the FSRS memory study page and in its record.
- **Not marked, 30 cells**, all on two automatically listed result files:
  - [`results/tables.md`](../../ml/experiments/2026-11-14-fsrs-memory/results/tables.md)
    of the FSRS memory experiment, written by `tables.py`: 12 cells,
    "< 7 d", "7–30 d" and "≥ 30 d" in four tables.
  - [`results/benchmark-data.md`](../../ml/experiments/2026-11-13-fsrs-synthetic-v2/results/benchmark-data.md)
    of the synthetic benchmark, written by `benchmark_data.py`: 18 cells,
    "Median error (d)", "Median abs. error (d)", "Mean error (d)",
    "Median true (d)", "Median predicted (d)" and "Beyond 180 d".
- **Why they are not marked.** Kit 6.4.0 drops every `class` from the raw
  HTML of an automatically listed file, so the mark builds as a plain
  `<span>` and the unit stays in capitals. The marking was tried there and
  taken back.

## What is open

- **The kit release.** The kit's commit `96aaa13` keeps the mark on listed
  pages. On 2026-12-01 it is not released. A trial build of this project
  with that commit showed the 12 cells of `results/tables.md` as "7–30 d".
- **After the release:** move the pin, write the mark into the two
  generators and their result files, and run the scan again; it must list no
  unit.
- **The push.** Commit `6f29a03` is local on 2026-12-01. It does not depend
  on the release and is pushed on the owner's word.

## Not part of this item

Names that the theme also sets in capitals stay as they are: commit hashes
and table names in headings, "ReLU", "v1" and "v2". Only units are marked.
