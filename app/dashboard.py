"""Home page for logged-in users. The task counts are added with the dashboard."""

from flask import Blueprint, render_template

from .auth import login_required

bp = Blueprint("dashboard", __name__)


@bp.get("/")
@login_required
def index():
    return render_template("dashboard.html")
