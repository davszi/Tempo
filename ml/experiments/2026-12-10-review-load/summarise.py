"""Measures, tables and the seven planned figures of the review-load experiment.

    python experiments/2026-12-10-review-load/summarise.py <config.json> <data dir> <results dir>

Reads ``<data dir>/seed-<s>/<budget>/<session>/r2-<r2>/<arm>/days.csv`` for every run the config
lists. Each measure is taken per player over the whole run (and per block of ``block_days``),
then averaged over players with equal weight; the interval is a 95% percentile bootstrap over
players. Arms of one seed and world share the same players, so differences against the shipped
arm are taken per player before averaging.

Per player:
- total reviews; load: reviews per active day; minutes: review time per active day;
- readiness: mean daily readiness (true pass chance of a learned line under the shipped rule);
- pass: 1 - Again / reviews under the arm's own grade; pass (shipped rule): the same with Again
  counted under the shipped limit; pass at a line's first review and at later ones;
- short: share of reviews after which the target asked for an interval under one day;
- calibration: at reviews after a line's first, observed pass minus the pass chance the app
  predicted;
- overdue on active days; budget hit: share of active days the budget stopped a session with
  lines still due;
- by line age (days since learned: 0-29, 30-89, 90-179, 180+): reviews per line per 30 days and
  readiness; the first three groups do not depend on the horizon.

Against the shipped arm: the change in total reviews is the ratio of the players' summed totals
minus one, and the change in readiness the mean of per-player differences, both bootstrapped over
players resampled in pairs; the same for each line-age group and each block. Active days and
line-days are the same in every arm of one seed and world, so a ratio of reviews is a ratio of
rates.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BUCKETS = ("2_8", "9_12", "13")
BUCKET_LABELS = {"2_8": "2–8 moves", "9_12": "9–12 moves", "13": "13+ moves"}
AGES = ("0", "30", "90", "180")
AGE_LABELS = {"0": "0–29 days", "30": "30–89 days", "90": "90–179 days", "180": "180+ days"}


def _rate(num: pd.Series, den: pd.Series) -> pd.Series:
    return num / den.replace(0, np.nan)


def per_player(days: pd.DataFrame) -> pd.DataFrame:
    g = days.groupby("agent_name")
    act = g["active"].sum()
    a = days[days["active"] == 1].groupby("agent_name")
    out = pd.DataFrame({
        "archetype": g["archetype"].first(),
        "total_reviews": g["reviews"].sum(),
        "load": _rate(g["reviews"].sum(), act),
        "minutes": _rate(g["review_ms"].sum() / 60000.0, act),
        "readiness": g["readiness"].mean(),
        "pass": 1.0 - _rate(g["again"].sum(), g["reviews"].sum()),
        "pass_shipped": 1.0 - _rate(g["again_shipped"].sum(), g["reviews"].sum()),
        "pass_first": 1.0 - _rate(g["first_again"].sum(), g["first_reviews"].sum()),
        "pass_later": 1.0 - _rate(g["again"].sum() - g["first_again"].sum(),
                                  g["reviews"].sum() - g["first_reviews"].sum()),
        "short": _rate(g["short_interval"].sum(), g["reviews"].sum()),
        "calibration": _rate(g["pred_passed"].sum() - g["pred_sum"].sum(), g["pred_n"].sum()),
        "overdue_active": a["overdue"].mean(),
        "budget_hit": _rate(g["budget_hit"].sum(), act),
    })
    for b in BUCKETS:
        out[f"load_{b}"] = _rate(g[f"reviews_{b}"].sum(), act)
    for a in AGES:
        out[f"age_reviews_{a}"] = 30.0 * _rate(g[f"reviews_age{a}"].sum(), g[f"linedays_age{a}"].sum())
        out[f"age_ready_{a}"] = _rate(g[f"ready_age{a}"].sum(), g[f"linedays_age{a}"].sum())
        out[f"age_n_{a}"] = g[f"reviews_age{a}"].sum()
    return out


def per_block(days: pd.DataFrame, block: int) -> pd.DataFrame:
    """Per player and block: reviews per active day and mean readiness."""
    d = days.assign(block=days["day"] // block)
    g = d.groupby(["agent_name", "block"])
    return pd.DataFrame({"load": _rate(g["reviews"].sum(), g["active"].sum()),
                         "readiness": g["readiness"].mean(), "reviews": g["reviews"].sum()})


def boot(values, resamples: int, rng: np.random.Generator) -> dict:
    v = np.asarray(values, dtype=float)
    v = v[np.isfinite(v)]
    if len(v) == 0:
        return {"mean": float("nan"), "lo": float("nan"), "hi": float("nan"), "players": 0}
    means = v[rng.integers(0, len(v), size=(resamples, len(v)))].mean(axis=1)
    return {"mean": float(v.mean()), "lo": float(np.percentile(means, 2.5)),
            "hi": float(np.percentile(means, 97.5)), "players": int(len(v))}


MEASURES = ["total_reviews", "load", "minutes", "readiness", "pass", "pass_shipped", "pass_first",
            "pass_later", "short", "calibration", "overdue_active", "budget_hit",
            *[f"load_{b}" for b in BUCKETS], *[f"age_reviews_{a}" for a in AGES],
            *[f"age_ready_{a}" for a in AGES]]


def boot_ratio(arm: pd.Series, base: pd.Series, resamples: int, rng: np.random.Generator) -> dict:
    """100 × (Σ arm / Σ base − 1) over the same players, resampled in pairs."""
    a, b = arm.to_numpy(dtype=float), base.loc[arm.index].to_numpy(dtype=float)
    if b.sum() == 0:
        return {"mean": float("nan"), "lo": float("nan"), "hi": float("nan"), "players": int(len(a))}
    idx = rng.integers(0, len(a), size=(resamples, len(a)))
    sa, sb = a[idx].sum(axis=1), b[idx].sum(axis=1)
    r = 100.0 * (sa[sb > 0] / sb[sb > 0] - 1.0)  # a resample with no base reviews has no ratio
    return {"mean": float(100.0 * (a.sum() / b.sum() - 1.0)), "lo": float(np.percentile(r, 2.5)),
            "hi": float(np.percentile(r, 97.5)), "players": int(len(a))}


def main(config_path: str, data_dir: str, results_dir: str) -> None:
    cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
    data, out = Path(data_dir), Path(results_dir)
    fig_dir = out / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    rs, block = cfg["bootstrap"]["resamples"], cfg["block_days"]
    arms, seeds = list(cfg["arms"]), cfg["seeds"]
    budgets, sessions, worlds = cfg["budgets"], cfg["session_worlds"], cfg["r2_worlds"]

    rows, overdue_daily = [], {}
    for seed in seeds:
        for budget in budgets:
            for session in sessions:
                for r2 in worlds:
                    players, blocks = {}, {}
                    for arm in arms:
                        days = pd.read_csv(data / f"seed-{seed}" / budget / session / f"r2-{r2}" / arm / "days.csv")
                        players[arm], blocks[arm] = per_player(days), per_block(days, block)
                        if arm in ("shipped", "target-0.8"):
                            act = days[days["active"] == 1]
                            overdue_daily[(seed, budget, session, r2, arm)] = act.groupby("day")["overdue"].mean()
                    for arm in arms:
                        # One generator per run, seeded from the config and the run's position in its lists.
                        rng = np.random.default_rng([cfg["bootstrap"]["seed"], seed, int(round(10 * r2)),
                                                     budgets.index(budget), sessions.index(session),
                                                     arms.index(arm)])
                        p, base = players[arm], players["shipped"]
                        rec = {"seed": seed, "budget": budget, "session": session, "r2": r2, "arm": arm}
                        for m in MEASURES:
                            rec[m] = boot(p[m], rs, rng)
                        # Paired with the shipped arm: same players, same world.
                        assert p.index.equals(base.index), "arms must share their players"
                        rec["d_total_reviews_pct"] = boot_ratio(p["total_reviews"], base["total_reviews"], rs, rng)
                        rec["d_readiness_pts"] = boot(100 * (p["readiness"] - base["readiness"]), rs, rng)
                        for a in AGES:
                            rec[f"d_age_reviews_pct_{a}"] = boot_ratio(p[f"age_n_{a}"], base[f"age_n_{a}"], rs, rng)
                            rec[f"d_age_ready_pts_{a}"] = boot(100 * (p[f"age_ready_{a}"] - base[f"age_ready_{a}"]),
                                                               rs, rng)
                        rec["calibration_by_archetype"] = {a: boot(q["calibration"], rs, rng)
                                                           for a, q in p.groupby("archetype")}
                        bl = blocks[arm]
                        bb = blocks["shipped"]
                        assert bl.index.equals(bb.index), "arms must share their players and blocks"
                        rec["blocks"] = {
                            int(b): {"load": boot(q["load"], rs, rng), "readiness": boot(q["readiness"], rs, rng),
                                     "d_reviews_pct": boot_ratio(q["reviews"], bb.loc[q.index, "reviews"], rs, rng),
                                     "d_readiness_pts": boot(100 * (q["readiness"] - bb.loc[q.index, "readiness"]),
                                                             rs, rng)}
                            for b, q in bl.groupby(level="block")}
                        rows.append(rec)
    (out / "summary.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")

    def pick(seed, budget, session, r2, arm):
        return next(r for r in rows
                    if (r["seed"], r["budget"], r["session"], r["r2"], r["arm"]) == (seed, budget, session, r2, arm))

    def fmt(x, unit=""):
        if x["players"] == 0:
            return "—"
        if unit == "%":
            return f"{100 * x['mean']:.1f}% ({100 * x['lo']:.1f}–{100 * x['hi']:.1f})"
        if unit == "pts":
            return f"{x['mean']:+.1f} ({x['lo']:+.1f} to {x['hi']:+.1f})"
        if unit == "pct":
            return f"{x['mean']:+.1f}% ({x['lo']:+.1f} to {x['hi']:+.1f})"
        return f"{x['mean']:.2f} ({x['lo']:.2f}–{x['hi']:.2f})"

    def pts(x):  # a share as points
        return {**x, "mean": 100 * x["mean"], "lo": 100 * x["lo"], "hi": 100 * x["hi"]}

    days_n = cfg["generation"]["horizon_days"]
    L = ["# Tables (written by summarise.py)", "",
         f"Mean over players of each player's value over the whole run of {days_n} days unless a table "
         f"says otherwise; 95% bootstrap interval over players in brackets ({rs} resamples).", ""]
    L += ["## Against the shipped arm, per player: total reviews and readiness, no daily budget", "",
          "Change in a player's total reviews over the run (%), and in their mean readiness (points), "
          "against the same player under the shipped arm.", "",
          "| session time | true r2 | arm | seed | total reviews, % | readiness, points |", "|---|---|---|---|---|---|"]
    for session in sessions:
        for r2 in worlds:
            for arm in arms[1:]:
                for seed in seeds:
                    r = pick(seed, "unlimited", session, r2, arm)
                    L.append(f"| {session} | {r2} | {arm} | {seed} | {fmt(r['d_total_reviews_pct'], 'pts')} | "
                             f"{fmt(r['d_readiness_pts'], 'pts')} |")
    L.append("")
    for budget in budgets:
        for session in sessions:
            for r2 in worlds:
                L += [f"## Budget {budget}, session time {session}, true r2 = {r2}", "",
                      "| arm | seed | total reviews | reviews per active day | minutes per active day | readiness "
                      "| pass, arm's grade | pass, shipped limit | reviews followed by a target under a day |",
                      "|---|---|---|---|---|---|---|---|---|"]
                for arm in arms:
                    for seed in seeds:
                        r = pick(seed, budget, session, r2, arm)
                        L.append(f"| {arm} | {seed} | {fmt(r['total_reviews'])} | {fmt(r['load'])} | "
                                 f"{fmt(r['minutes'])} | {fmt(r['readiness'], '%')} | {fmt(r['pass'], '%')} | "
                                 f"{fmt(r['pass_shipped'], '%')} | {fmt(r['short'], '%')} |")
                L.append("")
    nb = days_n // block
    L += [f"## Reviews per active day by block of {block} days, no daily budget, true r2 = 0.5", ""]
    for session in sessions:
        L += [f"Session time {session}.", "", "| arm | seed | " + " | ".join(
            f"days {b * block}–{b * block + block - 1}" for b in range(nb)) + " |", "|---|---|" + "---|" * nb]
        for arm in arms:
            for seed in seeds:
                r = pick(seed, "unlimited", session, 0.5, arm)
                L.append(f"| {arm} | {seed} | " + " | ".join(f"{r['blocks'][b]['load']['mean']:.2f}"
                                                            for b in range(nb)) + " |")
        L.append("")
    L += [f"## Readiness by block of {block} days, no daily budget, true r2 = 0.5", ""]
    for session in sessions:
        L += [f"Session time {session}.", "", "| arm | seed | " + " | ".join(
            f"days {b * block}–{b * block + block - 1}" for b in range(nb)) + " |", "|---|---|" + "---|" * nb]
        for arm in arms:
            for seed in seeds:
                r = pick(seed, "unlimited", session, 0.5, arm)
                L.append(f"| {arm} | {seed} | " + " | ".join(f"{100 * r['blocks'][b]['readiness']['mean']:.1f}%"
                                                            for b in range(nb)) + " |")
        L.append("")
    L += ["## By line age (days since learned): reviews per line per 30 days and readiness, no daily budget, "
          "true r2 = 0.5", "", "| session time | arm | seed | " + " | ".join(
              f"reviews {AGE_LABELS[a]}" for a in AGES) + " | " + " | ".join(
              f"readiness {AGE_LABELS[a]}" for a in AGES) + " |", "|---|---|---|" + "---|" * (2 * len(AGES))]
    for session in sessions:
        for arm in arms:
            for seed in seeds:
                r = pick(seed, "unlimited", session, 0.5, arm)
                L.append(f"| {session} | {arm} | {seed} | " + " | ".join(fmt(r[f"age_reviews_{a}"]) for a in AGES)
                         + " | " + " | ".join(fmt(r[f"age_ready_{a}"], "%") for a in AGES) + " |")
    L.append("")
    L += ["## Against shipped, same players, by line age and by block: change in reviews (%) and in "
          "readiness (points), no daily budget, true r2 = 0.5", ""]
    for session in sessions:
        L += [f"Session time {session}, by line age.", "", "| arm | seed | " + " | ".join(
            f"reviews {AGE_LABELS[a]}" for a in AGES) + " | " + " | ".join(
            f"readiness {AGE_LABELS[a]}" for a in AGES) + " |", "|---|---|" + "---|" * (2 * len(AGES))]
        for arm in arms[1:]:
            for seed in seeds:
                r = pick(seed, "unlimited", session, 0.5, arm)
                L.append(f"| {arm} | {seed} | " + " | ".join(fmt(r[f"d_age_reviews_pct_{a}"], "pct") for a in AGES)
                         + " | " + " | ".join(fmt(r[f"d_age_ready_pts_{a}"], "pts") for a in AGES) + " |")
        L += ["", f"Session time {session}, by block of {block} days: change in reviews.", "",
              "| arm | seed | " + " | ".join(f"days {b * block}–{b * block + block - 1}" for b in range(nb)) + " |",
              "|---|---|" + "---|" * nb]
        for arm in arms[1:]:
            for seed in seeds:
                r = pick(seed, "unlimited", session, 0.5, arm)["blocks"]
                L.append(f"| {arm} | {seed} | " + " | ".join(fmt(r[b]["d_reviews_pct"], "pct") for b in range(nb)) + " |")
        L.append("")
    arche = sorted(pick(seeds[0], "unlimited", sessions[0], 0.5, "shipped")["calibration_by_archetype"])
    L += ["## Calibration: observed minus predicted pass at reviews after a line's first, points, "
          "no daily budget, true r2 = 0.5", "", "| session time | arm | seed | all | " + " | ".join(arche) + " |",
          "|---|---|---|---|" + "---|" * len(arche)]
    for session in sessions:
        for arm in arms:
            for seed in seeds:
                r = pick(seed, "unlimited", session, 0.5, arm)
                L.append(f"| {session} | {arm} | {seed} | {fmt(pts(r['calibration']), 'pts')} | "
                         + " | ".join(fmt(pts(r["calibration_by_archetype"][a]), "pts") for a in arche) + " |")
    L += ["", "## Pass at a line's first review and at later ones, no daily budget, true r2 = 0.5", "",
          "| session time | arm | seed | first review | later reviews |", "|---|---|---|---|---|"]
    for session in sessions:
        for arm in arms:
            for seed in seeds:
                r = pick(seed, "unlimited", session, 0.5, arm)
                L.append(f"| {session} | {arm} | {seed} | {fmt(r['pass_first'], '%')} | {fmt(r['pass_later'], '%')} |")
    L += ["", "## The daily budget: how often it stops a session, and overdue lines on active days, true r2 = 0.5", "",
          "| session time | arm | seed | budget stopped a session (share of active days) "
          "| overdue lines on active days, player budget |", "|---|---|---|---|---|"]
    for session in sessions:
        for arm in arms:
            for seed in seeds:
                rp = pick(seed, "player", session, 0.5, arm)
                L.append(f"| {session} | {arm} | {seed} | {fmt(rp['budget_hit'], '%')} | "
                         f"{fmt(rp['overdue_active'])} |")
    L += ["", "## Reviews per active day by line length, no daily budget, true r2 = 0.5", "",
          "| session time | arm | seed | " + " | ".join(BUCKET_LABELS[b] for b in BUCKETS) + " |",
          "|---|---|---|" + "---|" * len(BUCKETS)]
    for session in sessions:
        for arm in arms:
            for seed in seeds:
                r = pick(seed, "unlimited", session, 0.5, arm)
                L.append(f"| {session} | {arm} | {seed} | " + " | ".join(fmt(r[f"load_{b}"]) for b in BUCKETS) + " |")
    (out / "tables.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    colors = dict(zip(arms, ["#1f77b4", "#ff7f0e", "#d62728", "#2ca02c", "#9467bd"]))
    markers = dict(zip(seeds, ["o", "s"]))

    def scatter(ax, session, r2):
        """Each arm against the shipped arm, the same players: change in total reviews and readiness."""
        for arm in arms[1:]:
            for seed in seeds:
                r = pick(seed, "unlimited", session, r2, arm)
                x, y = r["d_total_reviews_pct"], r["d_readiness_pts"]
                ax.errorbar(x["mean"], y["mean"], xerr=[[x["mean"] - x["lo"]], [x["hi"] - x["mean"]]],
                            yerr=[[y["mean"] - y["lo"]], [y["hi"] - y["mean"]]],
                            fmt=markers[seed], color=colors[arm], ms=6, capsize=2,
                            label=arm if seed == seeds[0] else None)
        ax.axhline(0, color="black", lw=0.8)
        ax.axvline(0, color="black", lw=0.8)
        ax.set_xlabel("change in total reviews against shipped, %")
        ax.set_ylabel("change in readiness, points")
        ax.grid(alpha=0.3)

    # Figure 1: load against readiness over the whole run, r2 = 0.5, no budget, random session time.
    fig, ax = plt.subplots(figsize=(7, 5))
    scatter(ax, "random", 0.5)
    ax.set_title(f"Each arm against shipped, same players, {days_n} days\n(true r2 = 0.5, no daily budget, "
                 "random session time;\ncircles and squares: the two seeds; shipped is the origin)", fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig1-change-against-shipped.png", dpi=150)
    plt.close(fig)

    # Figure 2: the same for every r2 world (columns) and session time (rows).
    fig, axes = plt.subplots(len(sessions), len(worlds), figsize=(15, 4.6 * len(sessions)), sharey=True,
                             squeeze=False)
    for i, session in enumerate(sessions):
        for j, r2 in enumerate(worlds):
            scatter(axes[i][j], session, r2)
            axes[i][j].set_title(f"session time {session}, true r2 = {r2} (app assumes {cfg['app_assumed_retry']})",
                                 fontsize=10)
    axes[0][0].legend(fontsize=8)
    fig.suptitle("Each arm against shipped, same players (no daily budget; circles and squares: the two seeds; "
                 "shared y axis, each panel its own x axis)", fontsize=10)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig2-change-against-shipped-by-world.png", dpi=150)
    plt.close(fig)

    # Figure 3: calibration by archetype, shipped and refit, r2 = 0.5, no budget, random session time.
    fig, ax = plt.subplots(figsize=(8, 4.8))
    width, k = 0.2, 0
    for arm in ("shipped", "refit"):
        for seed in seeds:
            c = pick(seed, "unlimited", "random", 0.5, arm)["calibration_by_archetype"]
            means = [100 * c[a]["mean"] for a in arche]
            err = [[100 * (c[a]["mean"] - c[a]["lo"]) for a in arche], [100 * (c[a]["hi"] - c[a]["mean"]) for a in arche]]
            ax.bar(np.arange(len(arche)) + (k - 1.5) * width, means, width, yerr=err, capsize=2, color=colors[arm],
                   alpha=1.0 if seed == seeds[0] else 0.55, label=f"{arm}, seed {seed}")
            k += 1
    ax.axhline(0, color="black", lw=1)
    ax.set_xticks(np.arange(len(arche)), arche)
    ax.set_ylabel("observed minus predicted pass, points")
    ax.set_title("Does the app predict each kind of player's pass chance?\n(reviews after a line's first; "
                 "true r2 = 0.5, no daily budget, random session time;\nabove zero: the app predicted too low)",
                 fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig3-calibration-by-archetype.png", dpi=150)
    plt.close(fig)

    # Figure 4: overdue lines on active days, player budget against no budget, shipped and target-0.8.
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for arm in ("shipped", "target-0.8"):
        for budget, ls in (("player", "-"), ("unlimited", ":")):
            s = overdue_daily[(seeds[0], budget, "random", 0.5, arm)]
            ax.plot(s.index, s.values, ls, color=colors[arm], lw=1, label=f"{arm}, {budget} budget")
    ax.set_xlabel("day")
    ax.set_ylabel("overdue lines on active days, mean over players")
    ax.set_ylim(bottom=0)
    ax.set_title(f"Lines missed for a whole day, on days the player practises\n(seed {seeds[0]}, true r2 = 0.5, "
                 "random session time; dotted: no budget, zero by construction,\nsince a session reviews every "
                 "line due when it starts: what remains is the budget's backlog)", fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig4-overdue.png", dpi=150)
    plt.close(fig)

    # Figure 5: load by line length, shipped arm, stacked from zero, both session times.
    fig, ax = plt.subplots(figsize=(7, 4.8))
    xs, labels = 0, []
    for session in sessions:
        for seed in seeds:
            r = pick(seed, "unlimited", session, 0.5, "shipped")
            bottom = 0.0
            for b, c in zip(BUCKETS, ["#9ecae1", "#4292c6", "#08519c"]):
                ax.bar(xs, r[f"load_{b}"]["mean"], 0.6, bottom=bottom, color=c,
                       label=BUCKET_LABELS[b] if xs == 0 else None)
                bottom += r[f"load_{b}"]["mean"]
            ax.errorbar(xs, r["load"]["mean"], yerr=[[r["load"]["mean"] - r["load"]["lo"]],
                                                     [r["load"]["hi"] - r["load"]["mean"]]],
                        fmt="none", ecolor="black", capsize=4, label="all lengths: 95% interval" if xs == 0 else None)
            labels.append(f"{session}\nseed {seed}")
            xs += 1
    ax.set_xticks(range(xs), labels, fontsize=8)
    ax.set_ylabel("reviews per active day, whole run")
    ax.set_title("Shipped arm: reviews per active day by line length\n(true r2 = 0.5, no daily budget)", fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig5-load-by-length.png", dpi=150)
    plt.close(fig)

    # Figure 6: load per block of days, every arm, r2 = 0.5, no budget, one panel per session time.
    fig, axes = plt.subplots(1, len(sessions), figsize=(13, 4.8), sharey=True, squeeze=False)
    for ax, session in zip(axes[0], sessions):
        for arm in arms:
            for seed in seeds:
                r = pick(seed, "unlimited", session, 0.5, arm)["blocks"]
                bs = sorted(r)
                x = [b * block + block / 2 for b in bs]
                y = [r[b]["load"]["mean"] for b in bs]
                e = [[r[b]["load"]["mean"] - r[b]["load"]["lo"] for b in bs],
                     [r[b]["load"]["hi"] - r[b]["load"]["mean"] for b in bs]]
                ax.errorbar(x, y, yerr=e, fmt=("-" if seed == seeds[0] else "--") + markers[seed], ms=3,
                            color=colors[arm], capsize=2, lw=1, label=arm if seed == seeds[0] else None)
        ax.set_ylim(bottom=0)
        ax.set_xlabel("day (middle of each block)")
        ax.set_title(f"session time {session}", fontsize=10)
        ax.grid(alpha=0.3)
    axes[0][0].set_ylabel(f"reviews per active day, per {block}-day block")
    axes[0][0].legend(fontsize=8)
    fig.suptitle("Load over time (true r2 = 0.5, no daily budget; solid and dashed: the two seeds)", fontsize=10)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig6-load-over-time.png", dpi=150)
    plt.close(fig)
    # Figure 7: by line age, each arm against shipped, same players; r2 = 0.5, no budget, random session.
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    xpos = np.arange(len(AGES))
    for k, arm in enumerate(arms[1:]):
        for seed in seeds:
            r = pick(seed, "unlimited", "random", 0.5, arm)
            for ax, key in ((axes[0], "d_age_reviews_pct_"), (axes[1], "d_age_ready_pts_")):
                m = [r[key + a]["mean"] for a in AGES]
                e = [[r[key + a]["mean"] - r[key + a]["lo"] for a in AGES],
                     [r[key + a]["hi"] - r[key + a]["mean"] for a in AGES]]
                off = -0.15 + 0.1 * k + (0.04 if seed == seeds[1] else 0)
                ax.errorbar(xpos + off, m, yerr=e, fmt=markers[seed], ms=5, capsize=2, color=colors[arm],
                            label=arm if seed == seeds[0] else None)
    for ax in axes:
        ax.axhline(0, color="black", lw=0.8)
        ax.set_xticks(xpos, [AGE_LABELS[a] for a in AGES])
        ax.set_xlabel("age of the line, days since learned (180+ depends on the horizon)")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("change in reviews per line against shipped, %")
    axes[1].set_ylabel("change in readiness against shipped, points")
    axes[0].legend(fontsize=8)
    fig.suptitle("Each arm against shipped by the age of a line, same players (true r2 = 0.5, no daily budget, "
                 "random session time;\ncircles and squares: the two seeds; shipped is the zero line)", fontsize=10)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig7-by-line-age.png", dpi=150)
    plt.close(fig)
    print(f"wrote {out / 'summary.json'}, {out / 'tables.md'} and 7 figures")


if __name__ == "__main__":
    main(*sys.argv[1:4])
