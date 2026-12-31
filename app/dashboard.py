"""Home page for logged-in users, with counts of their tasks."""

from datetime import date

from flask import Blueprint, g, render_template

from .auth import login_required
from .db import get_db

bp = Blueprint("dashboard", __name__)


def count_tasks(user_id):
    """Count the user's tasks, with each one either open, overdue or done.

    A task is overdue when it is unfinished and was due before today, as on the tasks page.
    """
    return (
        get_db()
        .execute(
            """
            SELECT
                COUNT(CASE WHEN NOT completed AND (due_date IS NULL OR due_date >= :today)
                      THEN 1 END) AS open,
                COUNT(CASE WHEN NOT completed AND due_date < :today THEN 1 END) AS overdue,
                COUNT(CASE WHEN completed THEN 1 END) AS done
            FROM tasks
            WHERE user_id = :user_id
            """,
            {"today": date.today().isoformat(), "user_id": user_id},
        )
        .fetchone()
    )


@bp.get("/")
@login_required
def index():
    return render_template("dashboard.html", counts=count_tasks(g.user["id"]))
