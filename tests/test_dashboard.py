import re
from datetime import date, timedelta

import pytest

from app.db import get_db

TODAY = date.today()
YESTERDAY = (TODAY - timedelta(days=1)).isoformat()
TOMORROW = (TODAY + timedelta(days=1)).isoformat()


def add_user(app, username, tasks=()):
    """Add a user with (due_date, completed) tasks and return the user's id."""
    with app.app_context():
        db = get_db()
        user_id = db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, 'unused')", (username,)
        ).lastrowid
        db.executemany(
            "INSERT INTO tasks (user_id, title, due_date, completed) VALUES (?, 'Task', ?, ?)",
            [(user_id, due_date, completed) for due_date, completed in tasks],
        )
        db.commit()
    return user_id


def read_counts(client, user_id):
    """Return the counts shown on the user's dashboard."""
    with client.session_transaction() as session:
        session["user_id"] = user_id
    page = client.get("/").text
    return {
        label: int(count) for label, count in re.findall(r"<dt>(\w+)</dt><dd>(\d+)</dd>", page)
    }


def test_dashboard_counts_match_tasks(app, client):
    sam = add_user(
        app,
        "sam",
        [
            (TOMORROW, 0),
            (TOMORROW, 0),
            (None, 0),
            (YESTERDAY, 0),
            (YESTERDAY, 1),
            (None, 1),
        ],
    )

    assert read_counts(client, sam) == {"Open": 4, "Overdue": 1, "Done": 2}


@pytest.mark.parametrize(
    ("due_date", "completed", "expected"),
    [
        (TODAY.isoformat(), 0, "Open"),
        (None, 0, "Open"),
        (YESTERDAY, 0, "Overdue"),
        (YESTERDAY, 1, "Done"),
    ],
)
def test_each_task_is_counted_once(app, client, due_date, completed, expected):
    sam = add_user(app, "sam", [(due_date, completed)])

    counts = {"Open": 0, "Overdue": 0, "Done": 0} | {expected: 1}
    assert read_counts(client, sam) == counts


def test_dashboard_ignores_other_users_tasks(app, client):
    add_user(app, "alex", [(TOMORROW, 0), (YESTERDAY, 0), (None, 1)])
    sam = add_user(app, "sam")

    assert read_counts(client, sam) == {"Open": 0, "Overdue": 0, "Done": 0}
