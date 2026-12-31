"""TaskFlow application package."""

import os
from pathlib import Path

from flask import Flask

from . import auth, dashboard, db, health, tasks


def create_app(test_config=None):
    """Create the app from environment variables, or from test_config in tests."""
    app = Flask(__name__)
    default_database = Path(app.root_path).parent / "instance" / "taskflow.db"
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        DATABASE_PATH=os.environ.get("DATABASE_PATH") or str(default_database),
        APP_VERSION=os.environ.get("APP_VERSION") or "dev",
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("Set the SECRET_KEY environment variable before starting TaskFlow.")

    db.init_app(app)
    app.register_blueprint(health.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(tasks.bp)
    return app
