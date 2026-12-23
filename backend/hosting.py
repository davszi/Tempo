"""Initialize the hosted database and build the production WSGI app."""

import logging
import os
from pathlib import Path

from .demo_repertoire import seed_demo_repertoire
from .store import Store
from .web import BACKEND, create_app


def hosted_app():
    database = Path(os.environ["TEMPO_DATABASE"])
    weights = BACKEND / "fitted_global.csv"
    # Opening the backend gives the database the app's catalog: an empty one is filled, a restored one with an
    # older catalog is moved to it with its practice data (catalog_switch.py).
    app = create_app(database, weights, os.getenv("TEMPO_GOOGLE_CLIENT_ID"), secure_cookies=True)
    demo_email = os.getenv("TEMPO_DEMO_REPERTOIRE_EMAIL")
    if demo_email:
        logger = logging.getLogger("gunicorn.error")
        added = seed_demo_repertoire(Store(database), weights, demo_email)
        if added is None:
            logger.warning("Demo repertoire account was not found")
        else:
            logger.info("Demo repertoire seed added %d lines", added)
    return app
