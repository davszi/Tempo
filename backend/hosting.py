"""Initialize the hosted database and build the production WSGI app."""

import logging
import os
from contextlib import closing
from pathlib import Path
from sqlite3 import connect

from .demo_repertoire import seed_demo_repertoire
from .store import Store
from .web import BACKEND, create_app


def fill_extensions(db, catalog):
    """Copy which lines the rebuild extended from the shipped catalog to a database that already has lines.

    Only a line with the same ID and moves is changed, and only when its values differ.
    """
    db.executemany(
        """UPDATE opening_lines SET own_moves_added = ?1, original_move_changed = ?2
           WHERE line_id = ?3 AND moves_uci = ?4 AND (own_moves_added != ?1 OR original_move_changed != ?2)""",
        catalog.execute("SELECT own_moves_added, original_move_changed, line_id, moves_uci FROM opening_lines"),
    )


def hosted_app():
    database = Path(os.environ["TEMPO_DATABASE"])
    store = Store(database)
    with store.transaction(write=True) as db:
        seed = (BACKEND / "tempo_demo.sqlite").as_uri() + "?mode=ro"
        with closing(connect(seed, uri=True)) as catalog:
            if db.execute("SELECT 1 FROM opening_lines LIMIT 1").fetchone():
                fill_extensions(db, catalog)
            else:
                db.execute("PRAGMA defer_foreign_keys = ON")
                db.executemany(
                    "INSERT INTO opening_families (family_id, name, family_side) VALUES (?, ?, ?)",
                    catalog.execute("SELECT family_id, name, family_side FROM opening_families"),
                )
                columns = ("line_id, family_id, parent_line_id, name, eco, moves_uci, position, master_games, "
                           "online_games, learnable, own_moves_added, original_move_changed")
                db.executemany(
                    f"INSERT INTO opening_lines ({columns}) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    catalog.execute(f"SELECT {columns} FROM opening_lines"),
                )
                db.executemany(
                    "INSERT INTO opening_line_routes (family_id, moves_uci, line_id, name, eco) VALUES (?, ?, ?, ?, ?)",
                    catalog.execute("SELECT family_id, moves_uci, line_id, name, eco FROM opening_line_routes"),
                )

    weights = BACKEND / "fitted_global.csv"
    app = create_app(database, weights, os.getenv("TEMPO_GOOGLE_CLIENT_ID"), secure_cookies=True)
    demo_email = os.getenv("TEMPO_DEMO_REPERTOIRE_EMAIL")
    if demo_email:
        logger = logging.getLogger("gunicorn.error")
        added = seed_demo_repertoire(store, weights, demo_email)
        if added is None:
            logger.warning("Demo repertoire account was not found")
        else:
            logger.info("Demo repertoire seed added %d lines", added)
    return app
