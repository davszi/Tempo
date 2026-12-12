"""The app-scheduler practice policy of ``tempo_ml.simulator.app_load``."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from types import SimpleNamespace

import numpy as np
import pytest

from tempo_ml.pass_chance import line_pass_chance, per_move_target, per_move_target_for
from tempo_ml.simulator.app_load import (
    EPOCH, GRADE_NAMES, limit_rule_from, load_app_engine, make_engine, simulate_client_app,
    to_datetime, to_day,
)
from tempo_ml.simulator.clients import ARCHETYPES, SyntheticClient
from tempo_ml.simulator.grading import AGAIN, calculate_session_grade, mistake_limit
from tempo_ml.simulator.practice import ClientPlan

SHIPPED = (0.212, 1.2931, 2.01454, 9.681611, 6.175234, 0.754793, 3.315901, 0.001, 1.598997, 0.163431,
           1.084093, 4.525247, 0.022574, 0.089338, 3.72068, 0.535142, 1.89156, 0.37429, 0.115077,
           0.061497, 0.119761)


@pytest.fixture(scope="module")
def app():
    return load_app_engine()


@dataclass
class _OpeningLine:
    line_id: str
    moves: int

    def as_line(self, side):
        return SimpleNamespace(line_id=self.line_id, opening_name=self.line_id, num_moves=self.moves)

    def moves_for(self, side):
        return self.moves


@dataclass
class _ScriptedClient:
    """Grades each line's reviews from a fixed sequence; records when it learned and reviewed."""

    grades: dict[str, list[int]]
    name: str = "scripted"
    archetype: str = "balanced"
    retry_chance: float = 0.5
    learned_at: dict[str, float] = field(default_factory=dict)

    def _out(self, grade):
        return SimpleNamespace(record=SimpleNamespace(grade=grade, total_time_ms=5000), moves=())

    def learn(self, spec, t):
        self.learned_at[spec.line_id] = t
        return self._out(3)

    def review(self, spec, t):
        seq = self.grades[spec.line_id]
        return self._out(seq.pop(0) if seq else 3)

    def true_retrievability(self, spec, day):
        return 0.95


def _plan(client, lines, budget=1000):
    return ClientPlan(client=client, side="white", repertoire=lines, p_active=1.0,
                      review_budget=budget, new_per_day=(len(lines), len(lines)))


def test_shipped_arm_runs_the_app_engine_unchanged(app):
    engine = make_engine(app, SHIPPED, target=0.9, limit_setting="shipped", assumed_retry=0.5)
    assert type(engine) is app.MLEngine
    variant = make_engine(app, SHIPPED, target=0.8, limit_setting="shipped", assumed_retry=0.5)
    assert type(variant) is not app.MLEngine and isinstance(variant, app.MLEngine)


def test_schedule_matches_the_app_engine_called_directly(app):
    """The check before any result: due dates equal MLEngine's own, and a line is reviewed at the
    first session once it is due."""
    lines = [_OpeningLine("five", 5), _OpeningLine("fourteen", 14)]
    script = {"five": [3, 3, 3, 1, 3, 3, 2, 3], "fourteen": [3, 3, 3, 3, 1, 3, 3, 3]}
    client = _ScriptedClient(grades={k: list(v) for k, v in script.items()})
    seen = []
    engine = make_engine(app, SHIPPED, target=0.9, limit_setting="shipped", assumed_retry=0.5)
    random.seed(7)
    simulate_client_app(_plan(client, lines), 120, engine, budget="unlimited",
                        rng=np.random.default_rng(3), on_review=lambda *a: seen.append(a))

    random.seed(7)  # same fuzz draws: the direct replay makes the same review_card calls in the same order
    direct = app.MLEngine(engine.scheduler)
    state, due = {}, {}
    for line in lines:
        due_at, state[line.line_id] = direct.initial_schedule(to_datetime(client.learned_at[line.line_id]))
        due[line.line_id] = to_day(due_at)
    for line_id, t, grade, got_due in seen:
        assert t >= due[line_id], "reviewed before it was due"
        assert t - due[line_id] < 1.4, "not reviewed at the first session once due"  # sessions at d+0.3..d+0.7
        moves = 5 if line_id == "five" else 14
        _, due_at, state[line_id] = direct.schedule_review(state[line_id], (), to_datetime(t), moves=moves,
                                                           grade=GRADE_NAMES[grade])
        due[line_id] = to_day(due_at)
        assert got_due == pytest.approx(due[line_id], abs=1e-9)
    assert sum(1 for s in seen if s[0] == "five") >= 8 and sum(1 for s in seen if s[0] == "fourteen") >= 8


def test_first_review_is_the_next_day_and_not_overdue_on_the_learning_day(app):
    client = _ScriptedClient(grades={"a": []})
    engine = make_engine(app, SHIPPED, target=0.9, limit_setting="shipped", assumed_retry=0.5)
    rows = simulate_client_app(_plan(client, [_OpeningLine("a", 6)]), 2, engine, budget="unlimited",
                               rng=np.random.default_rng(0))
    assert rows[0]["learned"] == 1 and rows[0]["overdue"] == 0 and rows[0]["reviews"] == 0
    assert rows[1]["reviews"] == 1
    assert rows[0]["readiness"] == pytest.approx(line_pass_chance(0.95, 6, 1, 0.5))


def test_player_budget_caps_reviews_and_leaves_the_rest_overdue(app):
    lines = [_OpeningLine(f"l{i}", 5) for i in range(6)]
    client = _ScriptedClient(grades={l.line_id: [] for l in lines})
    engine = make_engine(app, SHIPPED, target=0.9, limit_setting="shipped", assumed_retry=0.5)
    rows = simulate_client_app(_plan(client, lines, budget=1), 3, engine, budget="player",
                               rng=np.random.default_rng(0))
    # All six are first due when day 1 begins; one review a day. Overdue counts lines missed for a whole day.
    assert [r["reviews"] for r in rows] == [0, 1, 1]
    assert [r["overdue"] for r in rows] == [0, 0, 4]


def test_variant_target_and_limit_reach_the_engine(app):
    engine = make_engine(app, SHIPPED, target=0.8, limit_setting={"plus_one_from": 13}, assumed_retry=0.5)
    assert engine.target_recall(14) == pytest.approx(per_move_target_for(14, target=0.8, limit=3))
    assert engine.target_recall(5) == pytest.approx(per_move_target_for(5, target=0.8, limit=1))
    assert engine.scheduler_for(14).desired_retention == pytest.approx(engine.target_recall(14))


def test_general_target_matches_the_shipped_one():
    for m in (2, 5, 8, 9, 14, 20):
        assert per_move_target_for(m) == pytest.approx(per_move_target(m), abs=1e-12)


def test_limit_plus_one_rule():
    rule = limit_rule_from({"plus_one_from": 13})
    assert [rule(m) for m in (8, 9, 12, 13, 20)] == [1, 2, 2, 3, 3]
    assert limit_rule_from("shipped") is mistake_limit
    with pytest.raises(ValueError):
        limit_rule_from({"plus_two_from": 13})


def test_epoch_is_the_app_day_rollover(app):
    assert EPOCH.hour == app.DAY_STARTS_AT_HOUR
    learned = to_datetime(10.6)
    assert to_day(app.first_review_due(learned)) == pytest.approx(11.0)


def test_client_retry_chance_and_limit_rule_are_used():
    line = SimpleNamespace(line_id="x", opening_name="x", num_moves=6)
    sure = SyntheticClient(name="a", traits=ARCHETYPES["balanced"], seed=1, retry_chance=1.0)
    sure.learn(line, 0.0)
    outs = [sure.review(line, 40.0 + 30 * i) for i in range(20)]
    assert all(m.found for o in outs for m in o.moves)
    never = SyntheticClient(name="b", traits=ARCHETYPES["balanced"], seed=1, retry_chance=0.0)
    never.learn(line, 0.0)
    outs = [never.review(line, 40.0 + 30 * i) for i in range(20)]
    assert all(m.found == m.first_attempt_correct for o in outs for m in o.moves)
    # One mistake on a 6-move line: Hard under the shipped limit 1, Again under a limit of 0.
    first_correct, times = [True, False, True, True, True, True], [900, 0, 1000, 1000, 1000, 1000]
    assert calculate_session_grade(first_correct, times, 6) == 2
    assert calculate_session_grade(first_correct, times, 6, limit=0) == AGAIN


def test_a_line_falling_due_during_the_session_is_served_in_it(app):
    """select_line is asked again after each review, at the current time."""
    base = make_engine(app, SHIPPED, target=0.9, limit_setting="shipped", assumed_retry=0.5)

    class SecondLineDueMidSession(app.MLEngine):
        calls = 0

        def initial_schedule(self, now, zone=None):
            due, state = super().initial_schedule(now)
            SecondLineDueMidSession.calls += 1
            return (to_datetime(1.55) if SecondLineDueMidSession.calls == 2 else due), state

    engine = SecondLineDueMidSession(base.scheduler)
    client = _ScriptedClient(grades={"a": [3], "b": [3]})
    client._out = lambda grade: SimpleNamespace(record=SimpleNamespace(grade=grade, total_time_ms=8_640_000),
                                                moves=())
    seen = []
    # Sessions start at mid-day (1.5 on day 1); "a" is due at 1.0, "b" at 1.55, and a review lasts 0.1 day.
    simulate_client_app(_plan(client, [_OpeningLine("a", 5), _OpeningLine("b", 5)]), 2, engine,
                        budget="unlimited", rng=np.random.default_rng(0), session_start=(0.5, 0.5),
                        on_review=lambda *a: seen.append(a))
    assert [s[0] for s in seen] == ["a", "b"]
    assert seen[0][1] == pytest.approx(1.6)  # scheduled when the review of "a" ends


def test_kinder_limit_changes_the_label_not_the_memory():
    from tempo_ml.simulator.memory.state import retrievability

    line = SimpleNamespace(line_id="x", opening_name="x", num_moves=14)
    lenient = SyntheticClient(name="a", traits=ARCHETYPES["balanced"], seed=3, retry_chance=1.0,
                              limit_rule=lambda m: 99)
    lenient.learn(line, 0.0)
    for day in (300.0, 900.0, 2000.0):
        mem = lenient.memory(line)
        s, d, t_days = mem.stability, mem.difficulty, mem.elapsed(day)
        R = retrievability(t_days, s, lenient.traits.C)
        out = lenient.review(line, day)
        mistakes = sum(not m.first_attempt_correct for m in out.moves)
        if mistakes > mistake_limit(14):
            assert out.record.grade != AGAIN  # the app's label under the kinder limit
            assert out.stability_after == pytest.approx(lenient.memory_model.update(s, d, t_days, R, AGAIN)[0])
            return
    pytest.fail("no review exceeded the shipped limit; pick longer gaps")


def test_target_interval_is_where_the_app_recall_reaches_the_target(app):
    from tempo_ml.simulator.app_load import target_interval_days

    engine = make_engine(app, SHIPPED, target=0.9, limit_setting="shipped", assumed_retry=0.5)
    for stability, moves in ((0.4, 14), (10.0, 5), (10.0, 14), (50.0, 9)):
        days = target_interval_days(engine, stability, moves)
        assert engine.recall_after(stability, days) == pytest.approx(engine.target_recall(moves), abs=1e-12)
    # At stability 10 a 14-move line asks for 0.95 days, as the 2026-12-09 table gives.
    assert target_interval_days(engine, 10.0, 14) == pytest.approx(0.95, abs=0.005)


def test_short_intervals_are_counted(app):
    client = _ScriptedClient(grades={"long": [3, 3, 3]})
    engine = make_engine(app, SHIPPED, target=0.9, limit_setting="shipped", assumed_retry=0.5)
    rows = simulate_client_app(_plan(client, [_OpeningLine("long", 14)]), 3, engine, budget="unlimited",
                               rng=np.random.default_rng(0))
    # A first Good review of a 14-move line gives stability w2 = 2.01 days; the target then asks for
    # well under a day, so py-fsrs's one-day minimum binds.
    assert rows[1]["reviews"] == 1 and rows[1]["short_interval"] == 1


def test_fixed_session_time_keeps_one_time_per_player(app):
    client = _ScriptedClient(grades={"a": []})
    engine = make_engine(app, SHIPPED, target=0.9, limit_setting="shipped", assumed_retry=0.5)
    seen = []
    simulate_client_app(_plan(client, [_OpeningLine("a", 2)]), 40, engine, budget="unlimited",
                        rng=np.random.default_rng(5), session="fixed", on_review=lambda *a: seen.append(a))
    starts = {round(t - np.floor(t), 9) for _, t, _, _ in seen}  # each review is the first of its session
    assert len(seen) >= 3 and len(starts) == 1
    with pytest.raises(ValueError):
        simulate_client_app(_plan(client, []), 1, engine, budget="unlimited", rng=np.random.default_rng(0),
                            session="evening")


def test_predicted_pass_and_shipped_again_are_recorded(app):
    """The app's predicted pass chance is summed over reviews after a line's first; Again under the
    shipped limit is counted from the moves whatever limit the arm grades with."""
    line = _OpeningLine("x", 14)
    client = SyntheticClient(name="p", traits=ARCHETYPES["balanced"], seed=11, retry_chance=1.0,
                             limit_rule=lambda m: 99)
    plan = ClientPlan(client=client, side="white", repertoire=[line], p_active=1.0, review_budget=100,
                      new_per_day=(1, 1))
    # A low target leaves long gaps, so reviews with more than two mistakes occur.
    engine = make_engine(app, SHIPPED, target=0.2, limit_setting={"plus_one_from": 13}, assumed_retry=0.5)
    rule = limit_rule_from({"plus_one_from": 13})
    rows = simulate_client_app(plan, 200, engine, budget="unlimited", rng=np.random.default_rng(2),
                               limit_rule=rule)
    reviews = sum(r["reviews"] for r in rows)
    assert sum(r["pred_n"] for r in rows) == reviews - 1
    assert 0 < sum(r["pred_sum"] for r in rows) < reviews
    # Under a limit of 99 no review is Again for mistakes, but the shipped limit of 2 still counts them.
    assert sum(r["again"] for r in rows) == 0
    assert sum(r["again_shipped"] for r in rows) > 0


def test_players_an_arm_cannot_affect_stay_identical(tiny_catalog, tmp_path):
    """Limit-plus-one changes only players who review a line of 13 or more moves. Two long lines
    are added to the tiny catalog so that some players have one and others not: the others' days
    must equal the shipped arm's, which needs each player's own fuzz stream (with one stream for
    the run, a changed player shifts the fuzz of every later one)."""
    import csv
    import json
    import sqlite3

    from tempo_ml.simulator.app_load import run

    con = sqlite3.connect(tiny_catalog)
    for k in range(2):
        con.execute("INSERT INTO opening_lines VALUES (?, 1, ?, 'C50', ?)",
                    (200 + k, f"Long line {k}", " ".join(f"m{k}_{j}" for j in range(28))))
    con.commit()
    con.close()
    weights = tmp_path / "w.csv"
    weights.write_text(",".join(f"w{i}" for i in range(21)) + "\n" + ",".join(str(w) for w in SHIPPED) + "\n")
    cfg = {"generation": {"clients_per_archetype": 6, "horizon_days": 120, "min_moves": 2},
           "app_policy": {"session_start": [0.3, 0.7], "session_gap_minutes": 1.0},
           "seeds": [5], "weights": {"shipped": str(weights)},
           "arms": {"shipped": {"target": 0.9, "limit": "shipped", "weights": "shipped"},
                    "limit-plus-one": {"target": 0.9, "limit": {"plus_one_from": 13}, "weights": "shipped"}},
           "app_assumed_retry": 0.5, "r2_worlds": [0.5], "budgets": ["unlimited"],
           "session_worlds": ["random", "fixed"]}
    config = tmp_path / "config.json"
    config.write_text(json.dumps(cfg))

    def rows(path):
        with open(path) as f:
            return list(csv.DictReader(f))

    out = {}
    for arm in cfg["arms"]:
        m = run(config, arm, 0.5, "unlimited", 5, tmp_path / arm, tiny_catalog)
        assert m["counts"]["reviews"] > 0 and m["environment"]["fsrs"]
        out[arm] = rows(tmp_path / arm / "days.csv")
    by_player = {arm: {} for arm in out}
    for arm, rs in out.items():
        for r in rs:
            by_player[arm].setdefault(r["agent_name"], []).append(r)
    long_players = {n for n, rs in by_player["shipped"].items() if any(int(r["reviews_13"]) for r in rs)}
    others = set(by_player["shipped"]) - long_players
    assert long_players and others, "the test needs players with and without a long line"
    assert any(by_player["shipped"][n] != by_player["limit-plus-one"][n] for n in long_players)
    for n in others:
        assert by_player["shipped"][n] == by_player["limit-plus-one"][n], n
    # The fixed session time is drawn from its own stream: active days stay as in the random world.
    run(config, "shipped", 0.5, "unlimited", 5, tmp_path / "fixed", tiny_catalog, session="fixed")
    def active(rs):
        return [(r["agent_name"], r["day"], r["active"]) for r in rs]
    assert active(out["shipped"]) == active(rows(tmp_path / "fixed" / "days.csv"))


def test_line_age_counts_add_up(app):
    lines = [_OpeningLine("a", 5), _OpeningLine("b", 9)]
    client = _ScriptedClient(grades={"a": [], "b": []})
    engine = make_engine(app, SHIPPED, target=0.9, limit_setting="shipped", assumed_retry=0.5)
    rows = simulate_client_app(_plan(client, lines), 200, engine, budget="unlimited", rng=np.random.default_rng(1))
    for r in rows:
        assert sum(r[f"reviews_age{a}"] for a in ("0", "30", "90", "180")) == r["reviews"]
        assert sum(r[f"linedays_age{a}"] for a in ("0", "30", "90", "180")) == r["learned"]
    assert rows[-1]["linedays_age180"] == 2
