"""Simulate synthetic players under the app's own scheduler; record daily load and readiness.

    python -m tempo_ml.simulator.app_load --config <config.json> --arm <name> --r2 <x>
        --budget unlimited|player --session random|fixed --seed N --out <dir> [--catalog <sqlite>]

Players, repertoires, active days and new lines a day come from ``build_plans``
with the config's ``generation`` settings, as in ``generate``; the session start
window and gap come from its ``app_policy``. What differs is
the practice policy: instead of the data-collection policy of ``practice.py``,
each line is scheduled by the app's ``MLEngine`` (``backend/ml_engine.py``),
loaded from its file and driven with the simulated grade. A learned line is
first due at the start of the player's next day and gets no memory from
Learning, as in the app; the line due longest is reviewed next, picked
anew after each review as ``MLEngine.select_line`` picks it, and scheduled at
the time the review ends. A baseline arm (target 0.9, shipped
mistake limit, assumed retry chance 0.5) runs ``MLEngine`` unchanged; other
arms override only ``target_recall``.

The world's true retry chance r2 (``--r2``) sets the players' retries; the
app keeps assuming ``app_assumed_retry``. With ``--budget player`` a player
reviews at most their ``review_budget`` lines a day; with ``unlimited`` every
due line. py-fsrs fuzzes intervals with Python's ``random``; the run reseeds it for
each player (``player_fuzz_seed``), so players stay paired across arms.

Outputs in ``<dir>``:

- ``days.csv``: one row per player and day: whether the player practised,
  reviews and Again grades (all, first reviews of a line, Again under the
  shipped limit whatever the arm's, and by player moves 2-8, 9-12, 13+); for
  reviews after a line's first, their number, the sum of the pass chances the
  app predicted and how many passed (``pred_*``); whether the player's budget
  stopped the session with lines still due (``budget_hit``); reviews after which the target asked for less than one
  day (py-fsrs schedules whole days, at least one: ``short_interval``), review
  time, learned lines, overdue lines (due before the day began and still not
  reviewed at its end: missed for at least a whole day), reviews, line-days
  and summed true pass chance by the line's age (days since learned: 0-29,
  30-89, 90-179, 180+), and readiness:
  the mean over learned lines of the true chance to pass the line under the
  shipped rule (true recall, true r2, shipped L(M)) at the end of the day.
- ``clients.csv``: who the players are.
- ``manifest.json``: settings, counts, SHA-256 of the outputs, environment.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import importlib.util
import json
import platform
import random
import subprocess
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

import numpy as np

from ..catalog import DEFAULT_CATALOG_DB, load_opening_lines
from ..pass_chance import line_pass_chance, per_move_target_for
from .grading import mistake_limit
from .practice import ClientPlan, GenerationConfig, build_plans

REPO_ROOT = Path(__file__).resolve().parents[3]
APP_ENGINE_PATH = REPO_ROOT / "backend" / "ml_engine.py"

# Day 0 starts at the app's day rollover (DAY_STARTS_AT_HOUR) in UTC, the players' zone here,
# so simulated day boundaries fall where the app's do.
EPOCH = datetime(2026, 1, 1, 4, 0, tzinfo=timezone.utc)
GRADE_NAMES = {1: "Again", 2: "Hard", 3: "Good", 4: "Easy"}
BUCKETS = (("2_8", 2, 8), ("9_12", 9, 12), ("13", 13, 10**9))
BUDGETS = ("unlimited", "player")
SESSIONS = ("random", "fixed")
# Age of a line, days since it was learned: reviews and readiness by age do not depend on the horizon.
AGES = (("0", 0, 30), ("30", 30, 90), ("90", 90, 180), ("180", 180, 10**9))

DAY_COLUMNS = (
    "agent_name", "archetype", "day", "active", "reviews", "again", "first_reviews", "first_again",
    "short_interval", "again_shipped", "pred_n", "pred_sum", "pred_passed", "budget_hit", "review_ms",
    *[f"{kind}_{name}" for name, _, _ in BUCKETS for kind in ("reviews", "again")],
    *[f"{kind}_age{name}" for name, _, _ in AGES for kind in ("reviews", "linedays", "ready")],
    "learned", "overdue", "readiness",
)


def load_app_engine(path: Path = APP_ENGINE_PATH):
    """The app's ``ml_engine`` module, loaded from its file (it imports only the standard library)."""
    spec = importlib.util.spec_from_file_location("tempo_app_ml_engine", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def to_datetime(day: float) -> datetime:
    return EPOCH + timedelta(days=day)


def to_day(moment: datetime) -> float:
    return (moment - EPOCH).total_seconds() / 86400.0


def limit_rule_from(setting: str | dict) -> Callable[[int], int]:
    """``"shipped"``, or ``{"plus_one_from": M0}``: one more mistake allowed for lines of M0 or more moves."""
    if setting == "shipped":
        return mistake_limit
    if isinstance(setting, dict) and set(setting) == {"plus_one_from"}:
        m0 = int(setting["plus_one_from"])
        return lambda m: mistake_limit(m) + (1 if m >= m0 else 0)
    raise ValueError(f"unknown mistake limit setting {setting!r}")


def load_weights(app, spec: str, base: Path) -> tuple[float, ...]:
    """Weights from a ``fitted_global.csv``-style file (read by the app's own loader) or a trainer's JSON."""
    path = (base / spec).resolve()
    if path.suffix == ".csv":
        return tuple(app.MLEngine.from_weights_file(path).scheduler.parameters)
    return tuple(float(x) for x in json.loads(path.read_text(encoding="utf-8"))["parameters"])


def target_interval_days(engine, stability: float, moves: int) -> float:
    """Days until per-move recall falls from 1 to R*(moves) at ``stability``, before py-fsrs rounds
    the interval to whole days of at least one: the inverse of ``MLEngine.recall_after``."""
    decay = -engine.decay
    factor = 0.9 ** (1 / decay) - 1
    return stability / factor * (engine.target_recall(moves) ** (1 / decay) - 1)


def make_engine(app, weights, *, target: float, limit_setting, assumed_retry: float):
    """The app's engine for these weights; unchanged when the arm is the shipped rule."""
    from fsrs import Scheduler

    scheduler = Scheduler(parameters=weights, learning_steps=(), relearning_steps=())
    if tuple(scheduler.parameters) != tuple(weights):
        raise ValueError("FSRS adjusted the supplied weights")
    if target == app.TARGET_PASS and limit_setting == "shipped" and assumed_retry == app.RETRY_CHANCE:
        return app.MLEngine(scheduler)
    rule = limit_rule_from(limit_setting)

    class VariantEngine(app.MLEngine):
        """The app's engine with another target, mistake limit or assumed retry chance."""

        @staticmethod
        def target_recall(moves):
            return per_move_target_for(moves, target=target, limit=rule(moves), retry=assumed_retry)

    return VariantEngine(scheduler)


@dataclass
class _Line:
    spec: object
    moves: int
    learned_day: float
    line_id: str
    due_day: float = 0.0
    state: str = ""
    reviews: int = 0


def _age(days: float) -> str:
    for name, lo, hi in AGES:
        if lo <= days < hi:
            return name
    raise ValueError(f"no age group for {days} days")


def player_fuzz_seed(seed: int, index: int) -> int:
    """Seed of Python's ``random`` (py-fsrs's interval fuzz) for one player: each player's fuzz is
    its own, so an arm that changes one player's reviews leaves every other player unchanged."""
    return int(np.random.SeedSequence([seed, 3, index]).generate_state(1)[0])


def _bucket(moves: int) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= moves <= hi:
            return name
    raise ValueError(f"no bucket for {moves} moves")


def simulate_client_app(plan: ClientPlan, horizon_days: int, engine, *, budget: str,
                        rng: np.random.Generator, session_start: tuple[float, float] = (0.3, 0.7),
                        gap_minutes: float = 1.0, session: str = "random",
                        session_rng: np.random.Generator | None = None,
                        limit_rule: Callable[[int], int] = mistake_limit, assumed_retry: float = 0.5,
                        on_review: Callable | None = None) -> list[dict]:
    """One player's days under the app's scheduler. Returns one ``DAY_COLUMNS`` row per day.

    ``on_review(line_id, day, grade, due_day)``, when given, sees every review with the due
    day the engine set; the tests use it to check the schedule against the engine.

    ``session``: ``random`` starts each day's session at a new uniform time within
    ``session_start``, as in ``practice.py``; ``fixed`` draws one such time per player, from
    ``session_rng`` when given so the other draws stay as in ``random``, and keeps it every day. ``gap_minutes`` separate sessions. ``limit_rule`` and ``assumed_retry`` are the
    app's rule for this arm; they give the pass chance the app predicts at each review (``pred_*``).
    """
    gap = gap_minutes / 1440.0
    if budget not in BUDGETS:
        raise ValueError(f"budget must be one of {BUDGETS}")
    if session not in SESSIONS:
        raise ValueError(f"session must be one of {SESSIONS}")
    own_time = (float((session_rng or rng).uniform(*session_start)) if session == "fixed" else None)
    c = plan.client
    queue = list(plan.repertoire)
    learned: list[_Line] = []
    rows = []
    for day in range(horizon_days):
        row = {k: 0 for k in DAY_COLUMNS}
        row.update(agent_name=c.name, archetype=c.archetype, day=day)
        if rng.random() <= plan.p_active:
            row["active"] = 1
            drawn = float(rng.uniform(*session_start))  # drawn in both worlds, so other draws stay aligned
            t = day + (own_time if own_time is not None else drawn)
            done = 0
            # As in the app, the next line is picked anew after each review (MLEngine.select_line),
            # so a line that falls due during the session is served in it.
            while budget == "unlimited" or done < plan.review_budget:
                due = [l for l in learned if l.due_day <= t]
                if not due:
                    break
                line = min(due, key=lambda l: (l.due_day, l.learned_day, l.line_id))
                _, app_recall = engine.memory(line.state, to_datetime(t))
                out = c.review(line.spec, t)
                grade = out.record.grade
                if app_recall is not None:  # the app has no memory of a line before its first review
                    row["pred_n"] += 1
                    row["pred_sum"] += line_pass_chance(app_recall, line.moves, limit_rule(line.moves),
                                                        assumed_retry)
                    row["pred_passed"] += grade != 1
                mistakes = sum(not m.first_attempt_correct for m in out.moves)
                if any(not m.found for m in out.moves) or mistakes > mistake_limit(line.moves):
                    row["again_shipped"] += 1  # Again under the shipped limit, whatever the arm's
                t += out.record.total_time_ms / 86_400_000.0
                # The app schedules when the review ends (practice_controller._end_review).
                _, due_at, line.state = engine.schedule_review(
                    line.state, (), to_datetime(t), moves=line.moves, grade=GRADE_NAMES[grade])
                line.due_day = to_day(due_at)
                if target_interval_days(engine, engine.stability_days(line.state), line.moves) < 1.0:
                    row["short_interval"] += 1
                if on_review is not None:
                    on_review(line.line_id, t, grade, line.due_day)
                b = _bucket(line.moves)
                row[f"reviews_age{_age(day + 1.0 - line.learned_day)}"] += 1  # the age of the day, as line-days
                row["reviews"] += 1
                row[f"reviews_{b}"] += 1
                if line.reviews == 0:
                    row["first_reviews"] += 1
                if grade == 1:
                    row["again"] += 1
                    row[f"again_{b}"] += 1
                    if line.reviews == 0:
                        row["first_again"] += 1
                line.reviews += 1
                row["review_ms"] += out.record.total_time_ms
                done += 1
                t += gap
            if budget == "player" and done == plan.review_budget and any(l.due_day <= t for l in learned):
                row["budget_hit"] = 1

            n_new = int(rng.integers(plan.new_per_day[0], plan.new_per_day[1] + 1))
            for _ in range(min(n_new, len(queue))):
                ol = queue.pop(0)
                spec = ol.as_line(plan.side)
                out = c.learn(spec, t)
                due_at, state = engine.initial_schedule(to_datetime(t))
                learned.append(_Line(spec=spec, moves=ol.moves_for(plan.side), learned_day=t,
                                     line_id=ol.line_id, due_day=to_day(due_at), state=state))
                t += out.record.total_time_ms / 86_400_000.0 + gap

        end = day + 1.0
        row["learned"] = len(learned)
        row["overdue"] = sum(1 for l in learned if l.due_day < day)  # due before this day began, still not reviewed
        row["pred_sum"] = round(row["pred_sum"], 6)
        ready = [line_pass_chance(c.true_retrievability(l.spec, end), l.moves, mistake_limit(l.moves),
                                  c.retry_chance) for l in learned]
        for l, r in zip(learned, ready):
            a = _age(end - l.learned_day)
            row[f"linedays_age{a}"] += 1
            row[f"ready_age{a}"] += r
        for name, _, _ in AGES:
            row[f"ready_age{name}"] = round(row[f"ready_age{name}"], 6)
        row["readiness"] = round(float(np.mean(ready)), 6) if learned else ""
        rows.append(row)
    return rows


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git_commit(start: Path) -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=start, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return None


def run(config_path: Path, arm: str, r2: float, budget: str, seed: int, out_dir: Path,
        catalog_db: Path = DEFAULT_CATALOG_DB, session: str = "random") -> dict:
    """One run of one arm in one world. Every setting comes from the config; the
    arguments only pick one of the arms, r2 worlds, budgets and seeds it lists."""
    started = time.time()
    config_path = Path(config_path)
    cfg_all = json.loads(config_path.read_text(encoding="utf-8"))
    if arm not in cfg_all["arms"]:
        raise ValueError(f"arm {arm!r} is not in the config")
    if (r2 not in cfg_all["r2_worlds"] or budget not in cfg_all["budgets"] or seed not in cfg_all["seeds"]
            or session not in cfg_all["session_worlds"]):
        raise ValueError("r2, budget, seed and session must be values the config lists")
    arm_cfg = cfg_all["arms"][arm]
    policy = cfg_all["app_policy"]
    gen = {k: tuple(v) if isinstance(v, list) else v for k, v in cfg_all["generation"].items()}
    gen["seed"] = seed
    cfg = GenerationConfig(**gen)

    app = load_app_engine()
    weights = load_weights(app, cfg_all["weights"][arm_cfg["weights"]], config_path.parent)
    engine = make_engine(app, weights, target=arm_cfg["target"], limit_setting=arm_cfg["limit"],
                         assumed_retry=cfg_all["app_assumed_retry"])
    limit_rule = limit_rule_from(arm_cfg["limit"])

    lines = load_opening_lines(catalog_db)
    plans = build_plans(lines, cfg)
    for plan in plans:
        plan.client.retry_chance = r2
        plan.client.limit_rule = limit_rule
    sched_seq = np.random.SeedSequence([seed, 1]).spawn(len(plans))

    out_dir.mkdir(parents=True, exist_ok=True)
    counts = {"player_days": 0, "active_days": 0, "reviews": 0, "again": 0}
    with (out_dir / "days.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=DAY_COLUMNS)
        w.writeheader()
        for i, (plan, seq) in enumerate(zip(plans, sched_seq)):
            random.seed(player_fuzz_seed(seed, i))  # py-fsrs interval fuzz, one stream per player
            for row in simulate_client_app(plan, cfg.horizon_days, engine, budget=budget,
                                           rng=np.random.default_rng(seq),
                                           session_start=tuple(policy["session_start"]),
                                           gap_minutes=policy["session_gap_minutes"], session=session,
                                           session_rng=np.random.default_rng(
                                               np.random.SeedSequence([seed, 4, i])),
                                           limit_rule=limit_rule,
                                           assumed_retry=cfg_all["app_assumed_retry"]):
                w.writerow(row)
                counts["player_days"] += 1
                counts["active_days"] += row["active"]
                counts["reviews"] += row["reviews"]
                counts["again"] += row["again"]

    with (out_dir / "clients.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["agent_name", "archetype", "side", "C", "repertoire_size", "p_active", "review_budget"])
        for p in plans:
            w.writerow([p.client.name, p.client.archetype, p.side, round(p.client.traits.C, 6),
                        len(p.repertoire), round(p.p_active, 4), p.review_budget])

    manifest = {
        "generator": "tempo_ml.simulator.app_load",
        "config": str(config_path), "config_sha256": _sha256(config_path),
        "arm": arm, "arm_settings": arm_cfg, "weights": list(weights),
        "r2": r2, "app_assumed_retry": cfg_all["app_assumed_retry"], "budget": budget, "seed": seed,
        "session": session,
        "engine": {"file": str(APP_ENGINE_PATH.relative_to(REPO_ROOT)), "class": type(engine).__name__,
                   "sha256": _sha256(APP_ENGINE_PATH)},
        "counts": {**counts, "players": len(plans)},
        "outputs": {p.name: _sha256(p) for p in sorted(out_dir.glob("*.csv"))},
        "environment": {"python": platform.python_version(), "numpy": np.__version__,
                        "fsrs": importlib.metadata.version("fsrs"), "platform": platform.platform()},
        "source_commit": _git_commit(Path(__file__).parent),
        "seconds": round(time.time() - started, 1),
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--arm", required=True)
    ap.add_argument("--r2", type=float, required=True)
    ap.add_argument("--budget", choices=BUDGETS, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--session", choices=SESSIONS, required=True)
    ap.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG_DB)
    a = ap.parse_args(argv)
    m = run(a.config, a.arm, a.r2, a.budget, a.seed, a.out, a.catalog, a.session)
    print(json.dumps(m["counts"]), f"{m['engine']['class']} in {m['seconds']} s")


if __name__ == "__main__":
    main()
