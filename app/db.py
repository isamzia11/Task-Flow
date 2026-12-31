"""SQLite connection handling."""

import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    """Return this request's connection, opening it on first use."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE_PATH"])
        g.db.row_factory = sqlite3.Row
        # SQLite ignores foreign keys unless each connection turns them on.
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db():
    """Create any missing tables. Existing data is kept."""
    with current_app.open_resource("schema.sql") as schema:
        get_db().executescript(schema.read().decode("utf-8"))


def init_app(app):
    app.teardown_appcontext(close_db)
    Path(app.config["DATABASE_PATH"]).parent.mkdir(parents=True, exist_ok=True)
    with app.app_context():
        init_db()
