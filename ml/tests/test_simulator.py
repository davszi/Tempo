"""Simulator: clients, recall, grading, the catalog reader and the generator.

Client tests run in memory; generator tests write only to pytest's tmp dir.
The ``Line`` objects below are test fixtures, not opening data."""

import math
import sqlite3

import numpy as np
import pytest

import csv
import json

from tempo_ml.catalog import DEFAULT_CATALOG_DB, load_opening_lines
from tempo_ml.simulator.generate import GenerationConfig, generate
from tempo_ml.simulator import (
    CSV_COLUMNS,
    SessionRecord,
    calculate_session_grade,
    mistake_limit,
    play_move,
    time_band,
    ARCHETYPES,
    ClientTraits,
    FSRSMemory,
    Line,
    SyntheticClient,
    TraitDistribution,
    build_population,
    cognitive_strain,
    next_reps,
    practice_multiplier,
    retrievability,
)

LINE = Line("Test Opening: Line A", num_moves=6)


# ------------------------------------------------------------------ formulas

def test_F_matches_definition():
    t = ARCHETYPES["balanced"]
    assert t.F == pytest.approx(0.9 ** (-1 / t.C) - 1)


def test_strain_and_practice_boundaries():
    assert cognitive_strain(2.2, 1.0) == 1.0
    assert cognitive_strain(1.0, 0.0) == pytest.approx(math.e)
    assert practice_multiplier(0.25, 0) == 1.0
    assert practice_multiplier(0.25, 10_000) < 1e-3


def test_trait_validation():
    with pytest.raises(ValueError):
        ClientTraits(baseline_ms=100, mu=0, sigma=0.4, beta=1, alpha=0.25, C=0.5)
    with pytest.raises(ValueError):
        ClientTraits(baseline_ms=300, mu=0, sigma=0.4, beta=1, alpha=0.9, C=0.5)


def test_archetypes_match_record_table():
    b, m, d = ARCHETYPES["blitzer"], ARCHETYPES["balanced"], ARCHETYPES["diligent"]
    assert (b.baseline_ms, b.mu, b.sigma, b.beta, b.alpha, b.C) == (220, -0.6, 0.45, 0.4, 0.35, 0.65)
    assert (m.baseline_ms, m.mu, m.sigma, m.beta, m.alpha, m.C) == (300, -0.2, 0.40, 1.0, 0.25, 0.50)
    assert (d.baseline_ms, d.mu, d.sigma, d.beta, d.alpha, d.C) == (380, 0.3, 0.35, 2.2, 0.20, 0.35)


# ------------------------------------------------------------------- grading


# Section 11.8 of docs/topics/session-grading/session-grading.md, without vector 14 (simulated players never
# press "I don't remember"). A move is a first-attempt time in ms (correct), "x" (wrong first attempt, then a
# correct retry, which does not count) or "xx" (the retry was wrong too, which ends the review).
GRADING_VECTORS = [
    (1, 5, [5000, 1000, 1200, 1100, 1300], 4),
    (2, 6, [900, 2000, 2500, 3000, 2600, 2400], 3),
    (3, 8, [900] + [9000] * 7, 2),
    (4, 8, [900, 30000] + [1000] * 6, 3),
    (5, 6, [900, 1000, "x", 1200, 1100, 1300], 2),
    (6, 8, [900, "x"] + [1000] * 6, 2),
    (7, 8, [900, "x", 1000, "x"], 1),
    (8, 10, [900, "x"] + [1000] * 8, 3),
    (9, 10, [900, "x"] + [4000] * 8, 2),
    (10, 10, [900, "x", "x"] + [1000] * 7, 2),
    (11, 10, [900, "x", "x", 1000, "x"], 1),
    (12, 13, [900, "x", "x"] + [2000] * 10, 2),
    (13, 9, [900, 1000, "xx"], 1),
    (15, 10, [3000, "x", 1000, 1000, 1000, 1000], 3),
]


def test_grading_follows_section_11_8_vectors():
    for number, num_moves, spec, expected in GRADING_VECTORS:
        # A wrong first attempt is graded from its first time only; the retry time is not part of the input.
        first_correct = [isinstance(t, (int, float)) for t in spec]
        first_times = [t if isinstance(t, (int, float)) else 1500 for t in spec]
        grade = calculate_session_grade(first_correct, first_times, num_moves, double_miss="xx" in spec)
        assert grade == expected, number


def test_mistake_limits_and_time_bands():
    assert [mistake_limit(m) for m in (1, 5, 8, 9, 13, 18)] == [1, 1, 1, 2, 2, 2]
    assert [time_band(t) for t in (None, 1499, 1500, 3500, 3501, 8000, 8001)] == [
        "normal", "fast", "normal", "normal", "slow", "slow", "very_slow"]


def test_grading_boundaries_first_move_and_mistake_times():
    ok = [True] * 5
    assert calculate_session_grade(ok, [0, 1499, 1499, 1499, 1499], 5) == 4   # Fast
    assert calculate_session_grade(ok, [0, 1500, 1500, 1500, 1500], 5) == 3   # Normal starts at 1500
    assert calculate_session_grade(ok, [0, 8001, 8001, 8001, 8001], 5) == 2   # Very slow
    assert calculate_session_grade(ok, [60000, 1000, 1000, 1000, 1000], 5) == 4  # first move is never timed
    # a wrong move's time does not count: vector 5 with a huge time on the mistake
    assert calculate_session_grade([True, True, False, True, True, True], [900, 1000, 99999, 1200, 1100, 1300], 6) == 2
    # one mistake below the limit on a 9-move line: Slow gives Hard, Normal gives Good
    assert calculate_session_grade([True, False] + [True] * 7, [0, 0] + [3501] * 7, 9) == 2
    assert calculate_session_grade([True, False] + [True] * 7, [0, 0] + [3500] * 7, 9) == 3
    # the limit comes from the line: two mistakes in four moves of a 10-move line are not Again
    assert calculate_session_grade([True, False, False, True], [900, 0, 0, 1000], 10) == 2
    # a double miss is Again even within the limit
    assert calculate_session_grade([True, False, True], [900, 0, 1000], 10, double_miss=True) == 1
    with pytest.raises(ValueError):
        calculate_session_grade([], [], 5)
    with pytest.raises(ValueError):
        calculate_session_grade([True] * 6, [1000] * 6, 5)


def test_a_missed_move_gets_one_retry_right_with_the_retry_chance():
    rng = np.random.default_rng(0)
    events = [play_move(0, 0.0, 0, ARCHETYPES["balanced"], rng) for _ in range(4000)]
    assert all(not e.first_attempt_correct and len(e.attempt_times_ms) == 2 for e in events)
    assert sum(e.found for e in events) / len(events) == pytest.approx(0.5, abs=0.03)
    right = play_move(0, 1.0, 0, ARCHETYPES["balanced"], rng)
    assert right.first_attempt_correct and right.found and len(right.attempt_times_ms) == 1


# ------------------------------------------------------------------ sessions

def make(arch="balanced", seed=0, **kw):
    return SyntheticClient(name=f"synth_{arch}_01", traits=ARCHETYPES[arch], seed=seed, **kw)


def test_first_learn_is_new_then_learning():
    c = make()
    first = c.learn(LINE, day=0.0)
    assert first.record.review_status == "new"
    assert first.record.t_days == 0.0
    assert first.record.accuracy == 1.0
    assert first.stability_before is None
    w = make().memory_model.weights
    assert first.stability_after == pytest.approx(w[first.record.grade - 1])  # S0 = w[grade - 1]
    second = c.learn(LINE, day=1.0)
    assert second.record.review_status == "learning"
    assert second.record.t_days == 1.0


def test_review_requires_learned_line():
    with pytest.raises(ValueError):
        make().review(LINE, day=0.0)


def test_session_time_goes_backwards_rejected():
    c = make()
    c.learn(LINE, day=5.0)
    with pytest.raises(ValueError):
        c.review(LINE, day=4.0)


def test_record_fields_consistent():
    c = make(seed=3)
    c.learn(LINE, day=0.0)
    out = c.review(LINE, day=2.0)
    r = out.record
    assert isinstance(r, SessionRecord)
    assert set(r.to_row()) == set(CSV_COLUMNS)
    assert r.agent_name == "synth_balanced_01"
    assert r.t_days == 2.0
    assert r.total_time_ms == round(sum(m.time_ms for m in out.moves))
    assert r.accuracy == (len(out.moves) - out.blunder_count) / len(out.moves)
    assert 0.0 < out.retrievability < 1.0
    assert out.stability_before is not None
    expected_grade = calculate_session_grade(
        [m.first_attempt_correct for m in out.moves], [m.attempt_times_ms[0] for m in out.moves],
        LINE.num_moves, double_miss=any(not m.found for m in out.moves),
    )
    assert r.grade == expected_grade
    assert all(t >= 300 for m in out.moves for t in m.attempt_times_ms)


def test_again_lapses_relearning_and_penalty():
    # Force a lapse: tiny initial stability, long gap -> R near 0.
    tiny = FSRSMemory(weights=(0.01, 0.01, 0.01, 0.01) + make().memory_model.weights[4:])
    c = make(seed=1, memory_model=tiny)
    c.learn(LINE, 0.0)
    c.learn(LINE, 0.0)
    c.learn(LINE, 0.0)
    reps_before = c.memory(LINE).reps
    out = c.review(LINE, day=10_000.0)
    assert out.blunder_count > 0
    assert out.record.grade == 1
    assert out.record.accuracy < 1.0
    assert out.reps_after == max(0, reps_before - 2)
    assert out.stability_after <= out.stability_before
    assert any(len(m.attempt_times_ms) > 1 for m in out.moves)
    # R near 0: the review ends early, on a second miss or on a second mistake (6 moves allow one)
    assert len(out.moves) < LINE.num_moves
    assert all(len(m.attempt_times_ms) <= 2 for m in out.moves)
    nxt = c.review(LINE, day=10_000.0)
    assert nxt.record.review_status == "relearning"


def test_clean_review_grows_stability_and_reps():
    c = make(seed=2)
    c.learn(LINE, 0.0)
    out = c.review(LINE, day=0.0)  # R = 1 -> always clean
    assert out.blunder_count == 0
    assert out.record.review_status == "review"
    assert out.reps_after == out.reps_before + 1
    assert out.stability_after > out.stability_before


def test_determinism_same_seed():
    def run(seed):
        c = make(seed=seed)
        c.learn(LINE, 0.0)
        return [c.review(LINE, d).record for d in (1.0, 3.0, 9.0)]

    assert run(42) == run(42)
    assert run(42) != run(43)


def test_practice_drives_latency_toward_baseline():
    t = ARCHETYPES["diligent"]
    rng = np.random.default_rng(0)
    from tempo_ml.simulator import sample_move_time_ms

    fresh = np.mean([sample_move_time_ms(t, 1.0, 0, rng) for _ in range(2000)])
    drilled = np.mean([sample_move_time_ms(t, 1.0, 500, rng) for _ in range(2000)])
    assert drilled < fresh
    assert drilled - t.baseline_ms < 0.05 * (fresh - t.baseline_ms)


def test_low_R_increases_latency_for_high_effort():
    t = ARCHETYPES["diligent"]
    rng = np.random.default_rng(0)
    from tempo_ml.simulator import sample_move_time_ms

    high = np.median([sample_move_time_ms(t, 1.0, 0, rng) for _ in range(3000)])
    low = np.median([sample_move_time_ms(t, 0.2, 0, rng) for _ in range(3000)])
    assert low > high


# ---------------------------------------------------------------- population


def test_build_population_names_and_traits():
    pop = build_population({"blitzer": 2, "diligent": 3}, seed=7)
    assert [c.name for c in pop] == [
        "synth_blitzer_01",
        "synth_blitzer_02",
        "synth_diligent_01",
        "synth_diligent_02",
        "synth_diligent_03",
    ]
    assert all(c.traits == ARCHETYPES[c.archetype] for c in pop)


def test_population_reproducible_and_streams_differ():
    a = build_population({"balanced": 2}, seed=1)
    b = build_population({"balanced": 2}, seed=1)
    for c in a + b:
        c.learn(LINE, 0.0)
    ra = [c.review(LINE, 3.0).record.total_time_ms for c in a]
    rb = [c.review(LINE, 3.0).record.total_time_ms for c in b]
    assert ra == rb
    assert ra[0] != ra[1]


def test_trait_distribution_sampling_clamps():
    dist = TraitDistribution.diagonal(ARCHETYPES["balanced"], {"baseline_ms": 400, "alpha": 1.0})
    pop = build_population({"balanced": 50}, seed=0, distributions={"balanced": dist})
    assert len({c.traits for c in pop}) > 1
    assert all(150 <= c.traits.baseline_ms <= 500 for c in pop)
    assert all(0.1 <= c.traits.alpha <= 0.5 for c in pop)


def test_unknown_archetype_rejected():
    with pytest.raises(KeyError):
        build_population({"grandmaster": 1}, seed=0)


def test_memory_keyed_by_line_id_not_name():
    c = make(seed=5)
    a = Line("Same Name", num_moves=4, line_id="X-1")
    b = Line("Same Name", num_moves=6, line_id="X-2")
    c.learn(a, 0.0)
    assert c.knows(a) and not c.knows(b)


# ------------------------------------------------------------------ catalog and generator

def test_tiny_catalog_fields(tiny_catalog):
    lines = load_opening_lines(tiny_catalog)
    assert len(lines) == 12
    first = lines[0]
    assert first.line_id == "100" and first.family == "Italian Game" and first.family_side == "white"
    assert (first.plies, first.white_moves, first.black_moves) == (7, 4, 3)
    assert first.as_line("black").num_moves == first.black_moves
    assert lines[2].playable_by("white") and not lines[2].playable_by("black")


def test_backend_catalog_loads():
    if not DEFAULT_CATALOG_DB.exists():
        pytest.skip("backend catalog not present")
    lines = load_opening_lines()
    assert len({l.line_id for l in lines}) == len(lines) > 0
    assert min(l.white_moves for l in lines) >= 4  # cleaned catalog: at least four White moves


def test_catalog_skips_heading_rows(tiny_catalog):
    """A catalog with the learnable column yields only its learnable lines."""
    con = sqlite3.connect(tiny_catalog)
    con.execute("ALTER TABLE opening_lines ADD COLUMN learnable INTEGER NOT NULL DEFAULT 1")
    con.execute("UPDATE opening_lines SET learnable = 0 WHERE line_id IN (100, 105)")
    con.commit()
    con.close()
    ids = {l.line_id for l in load_opening_lines(tiny_catalog)}
    assert len(ids) == 10 and not ids & {"100", "105"}


def test_catalog_without_learnable_column_reads_every_line(tiny_catalog):
    assert len(load_opening_lines(tiny_catalog)) == 12


def test_generate_tiny_dataset(tmp_path, tiny_catalog):
    cfg = GenerationConfig(seed=3, clients_per_archetype=2, horizon_days=20)
    m = generate(tmp_path / "out", cfg, tiny_catalog)
    assert m["counts"]["clients"] == 6
    assert m["inputs"]["opening_catalog"]["lines"] == 12
    with open(tmp_path / "out" / "sessions.csv") as f:
        rows = list(csv.DictReader(f))
    assert tuple(rows[0]) == CSV_COLUMNS
    assert len(rows) == m["counts"]["sessions"]
    # (agent, opening_name) starts with a "new" session
    first = {}
    for r in rows:
        first.setdefault((r["agent_name"], r["opening_name"]), r["review_status"])
    assert set(first.values()) == {"new"}
    # reproducible
    m2 = generate(tmp_path / "again", cfg, tiny_catalog)
    assert m2["outputs"]["sessions.csv"] == m["outputs"]["sessions.csv"]
    json.dumps(m)


def test_mistake_within_limit_is_a_pass_not_a_lapse():
    """A review with one retried mistake on a 6-move line passes (Hard): no relearning, reps grow."""
    c = make(seed=0)
    c.learn(LINE, 0.0)
    for seed in range(200):
        c = make(seed=seed)
        c.learn(LINE, 0.0)
        reps = c.memory(LINE).reps
        out = c.review(LINE, day=4.0)
        if out.blunder_count == 1 and all(m.found for m in out.moves):
            assert out.record.grade == 2
            assert out.reps_after == reps + 1
            assert c.review(LINE, day=8.0).record.review_status == "review"
            return
    pytest.fail("no review with exactly one mistake in 200 seeds")
