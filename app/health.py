"""Health endpoint, which the pipelines read to confirm the live version."""

from flask import Blueprint, current_app

bp = Blueprint("health", __name__)


@bp.get("/health")
def health():
    return {"status": "ok", "version": current_app.config["APP_VERSION"]}
