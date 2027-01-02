"""Create, edit, complete and delete the logged-in user's tasks."""

from datetime import date

from flask import (
    Blueprint,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)

from .auth import login_required
from .db import get_db

bp = Blueprint("tasks", __name__, url_prefix="/tasks")

PRIORITIES = ("low", "medium", "high")
MAX_TITLE_LENGTH = 200


def get_own_task(task_id):
    """Return the task, or a 404 if it is missing or belongs to someone else."""
    task = (
        get_db()
        .execute("SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, g.user["id"]))
        .fetchone()
    )
    if task is None:
        abort(404)
    return task


def read_form():
    """Return the submitted values and a list of problems with them."""
    values = {
        "title": request.form.get("title", "").strip(),
        "due_date": request.form.get("due_date", "").strip() or None,
        "priority": request.form.get("priority", "medium"),
    }
    errors = []
    if not values["title"]:
        errors.append("Enter a title.")
    elif len(values["title"]) > MAX_TITLE_LENGTH:
        errors.append(f"Keep the title to {MAX_TITLE_LENGTH} characters or fewer.")
    if values["due_date"]:
        try:
            values["due_date"] = date.fromisoformat(values["due_date"]).isoformat()
        except ValueError:
            errors.append("Enter a valid due date.")
    if values["priority"] not in PRIORITIES:
        errors.append("Choose a low, medium or high priority.")
    return values, errors


def render_form(heading, task, errors=()):
    page = render_template(
        "tasks/form.html", heading=heading, task=task, errors=errors, priorities=PRIORITIES
    )
    return page, 400 if errors else 200


@bp.get("")
@login_required
def index():
    query = "SELECT * FROM tasks WHERE user_id = ?"
    params = [g.user["id"]]
    # An unknown priority in the address shows every task.
    selected = request.args.get("priority", "")
    if selected in PRIORITIES:
        query += " AND priority = ?"
        params.append(selected)
    else:
        selected = ""
    # Open tasks first, then by due date, with undated tasks last.
    query += " ORDER BY completed, due_date IS NULL, due_date, id"
    return render_template(
        "tasks/index.html",
        tasks=get_db().execute(query, params).fetchall(),
        today=date.today().isoformat(),
        priorities=PRIORITIES,
        selected=selected,
    )


@bp.route("/new", methods=("GET", "POST"))
@login_required
def create():
    if request.method == "GET":
        return render_form("New task", {"title": "", "due_date": None, "priority": "medium"})

    values, errors = read_form()
    if errors:
        return render_form("New task", values, errors)
    db = get_db()
    db.execute(
        "INSERT INTO tasks (user_id, title, due_date, priority) VALUES (?, ?, ?, ?)",
        (g.user["id"], values["title"], values["due_date"], values["priority"]),
    )
    db.commit()
    flash("Task created.")
    return redirect(url_for("tasks.index"))


@bp.route("/<int:task_id>/edit", methods=("GET", "POST"))
@login_required
def edit(task_id):
    task = get_own_task(task_id)
    if request.method == "GET":
        return render_form("Edit task", task)

    values, errors = read_form()
    if errors:
        return render_form("Edit task", values, errors)
    db = get_db()
    db.execute(
        "UPDATE tasks SET title = ?, due_date = ?, priority = ? WHERE id = ? AND user_id = ?",
        (values["title"], values["due_date"], values["priority"], task_id, g.user["id"]),
    )
    db.commit()
    flash("Task updated.")
    return redirect(url_for("tasks.index"))


@bp.post("/<int:task_id>/complete")
@login_required
def complete(task_id):
    get_own_task(task_id)
    db = get_db()
    db.execute(
        "UPDATE tasks SET completed = 1 WHERE id = ? AND user_id = ?", (task_id, g.user["id"])
    )
    db.commit()
    flash("Task completed.")
    return redirect(url_for("tasks.index"))


@bp.post("/<int:task_id>/delete")
@login_required
def delete(task_id):
    get_own_task(task_id)
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, g.user["id"]))
    db.commit()
    flash("Task deleted.")
    return redirect(url_for("tasks.index"))
