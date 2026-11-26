# Capability map

`docs/site/site.toml` declares `tooling_roots = ["docs/site/checks/"]` since
2026-11-26, for the browser check below. Source inspection on 2026-11-15 found
no other dedicated reusable supporting-tooling tree: `backend/`
and `frontend/` implement the app, `ml/tempo_ml/` implements the domain's
simulator/trainer/evaluation, and scripts under dated experiment folders serve
their own runs. The shared documentation tools are supplied by `.docs-kit`.

Read [Name the need first](../.docs-kit/rules/engineering/code.md#name-the-need-first)
before adding supporting tooling. This inventory is not authorization to build
a new harness or move existing domain source.

## Capabilities

| Need | Code | State | Imported by |
|---|---|---|---|
| Check every slide face and the text size of one built page at 1600 and 390 px and capture its faces; run by hand against a loopback server with Node 22 and Playwright, which the project does not install | [`browser_checks.cjs`](site/checks/browser_checks.cjs) | exists | not scanned: no Python code |

## Seen but not built

| Need | Seen | Decision |
|---|---|---|
| Run a batch of jobs on the university Slurm cluster and collect their output | 2026-11-16, [move-recall experiment](../ml/experiments/2026-11-16-move-recall/PLAN.md) | 2026-11-16, the person: build the minimum inside the experiment (`run.sbatch`); no shared tool |
