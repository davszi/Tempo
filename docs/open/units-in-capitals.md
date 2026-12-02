# Open: the push of the unit marks waits for the owner

Status: open, waits for the owner's word to push. The owner decided on
2026-12-01 that a unit inside a header the theme sets in capitals is marked
with `<span class="keep-case">` and keeps its letters, and asked on the same
day for the push, the kit release and the upgrade to be kept as an open item.
The kit release and the upgrade are done; the push is what remains.

## What is done

- **All 40 header cells are marked.** Ten since commit `6f29a03` (2026-12-01),
  on the session grading page and the FSRS memory study page and in their
  records. Thirty on 2026-12-02, after the upgrade to kit 6.5.0, which keeps
  the mark on automatically listed files: 12 in
  [`results/tables.md`](../../ml/experiments/2026-11-14-fsrs-memory/results/tables.md)
  of the FSRS memory experiment and 18 in
  [`results/benchmark-data.md`](../../ml/experiments/2026-11-13-fsrs-synthetic-v2/results/benchmark-data.md)
  of the synthetic benchmark, with the mark written into their generators
  `tables.py` and `benchmark_data.py`. The [worklog](../worklog.md) holds the
  checks.

## What is open

- **The push.** Commit `6f29a03` and the commits after it on `main` are
  local on 2026-12-02. They are pushed on the owner's word; when they are,
  delete this file and its line in [open work](OPEN.md).

## Not part of this item

Names that the theme also sets in capitals stay as they are: commit hashes
and table names in headings, "ReLU", "v1" and "v2". Only units are marked.
