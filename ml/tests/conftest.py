"""Shared test fixtures: a tiny opening catalog and a tiny generated dataset.

The ``Line`` rows below are test fixtures, not opening data."""

import sqlite3

import pytest

from tempo_ml.simulator.generate import GenerationConfig, generate

MOVES = "e2e4 e7e5 g1f3 b8c6 f1c4 f8c5 c2c3 g8f6 d2d4"


def write_tiny_catalog(db):
    """A catalog with the backend schema: 3 families, 12 lines."""
    con = sqlite3.connect(db)
    con.executescript("""
        CREATE TABLE opening_families (family_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE,
                                       family_side TEXT);
        CREATE TABLE opening_lines (line_id INTEGER PRIMARY KEY, family_id INTEGER NOT NULL,
                                    name TEXT NOT NULL, eco TEXT NOT NULL,
                                    moves_uci TEXT NOT NULL UNIQUE);
    """)
    con.executemany("INSERT INTO opening_families VALUES (?, ?, ?)",
                    [(1, "Italian Game", "white"), (2, "Sicilian Defense", "black"), (3, "Queen's Pawn", "white")])
    rows = []
    for i in range(12):
        plies = 7 + i % 3
        moves = " ".join(MOVES.split()[:plies - 1] + [f"x{i}"])  # unique move strings
        rows.append((100 + i, 1 + i % 3, f"Line {i}", "C50", moves))
    con.executemany("INSERT INTO opening_lines VALUES (?, ?, ?, ?, ?)", rows)
    con.commit()
    con.close()
    return db


@pytest.fixture
def tiny_catalog(tmp_path):
    return write_tiny_catalog(tmp_path / "catalog.sqlite")


@pytest.fixture(scope="session")
def tiny_dataset(tmp_path_factory):
    """A generated dataset of 30 clients over 120 days (10 per archetype): test split 6, fit 21.

    Sparse, noisy practice raises the failure count (49 Again grades of about
    1,200 sessions) so every split part has failed reviews, and the fit clients
    have more than the 512 review-state reviews below which py-fsrs's
    ``Optimizer`` returns its defaults unchanged. Generation takes well under a
    second. Shared by the evaluation and trainer tests."""
    root = tmp_path_factory.mktemp("tiny")
    catalog = write_tiny_catalog(root / "catalog.sqlite")
    out = root / "data"
    generate(out, GenerationConfig(seed=5, clients_per_archetype=10, horizon_days=120, interval_noise_sigma=1.0,
                                   active_day_prob=(0.1, 0.3), daily_review_budget=(2, 4)), catalog)
    return out
