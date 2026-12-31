import pytest

from app.db import get_db


def add_user(app, username):
    with app.app_context():
        user_id = (
            get_db()
            .execute("INSERT INTO users (username, password_hash) VALUES (?, 'unused')", (username,))
            .lastrowid
        )
        get_db().commit()
    return user_id


def log_in(client, user_id):
    with client.session_transaction() as session:
        session["user_id"] = user_id


def all_tasks(app):
    with app.app_context():
        return [dict(row) for row in get_db().execute("SELECT * FROM tasks ORDER BY id")]


@pytest.fixture
def sam(app, client):
    """Log the test client in as Sam and return Sam's user id."""
    user_id = add_user(app, "sam")
    log_in(client, user_id)
    return user_id


@pytest.fixture
def task(app, client, sam):
    """One open task that belongs to Sam."""
    client.post(
        "/tasks/new", data={"title": "Write report", "due_date": "2030-01-31", "priority": "high"}
    )
    return all_tasks(app)[0]


def test_create_task(app, client, sam):
    response = client.post(
        "/tasks/new",
        data={"title": "  Buy milk ", "due_date": "2030-01-31", "priority": "low"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert "Buy milk" in response.text
    [saved] = all_tasks(app)
    assert saved["user_id"] == sam
    assert saved["title"] == "Buy milk"
    assert saved["due_date"] == "2030-01-31"
    assert saved["priority"] == "low"
    assert saved["completed"] == 0


def test_due_date_is_optional(app, client, sam):
    client.post("/tasks/new", data={"title": "Someday", "due_date": "", "priority": "medium"})

    assert all_tasks(app)[0]["due_date"] is None


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"title": "   "}, "Enter a title."),
        ({"title": "x" * 201}, "Keep the title to 200 characters or fewer."),
        ({"due_date": "2030-02-31"}, "Enter a valid due date."),
        ({"priority": "urgent"}, "Choose a low, medium or high priority."),
    ],
)
def test_invalid_task_is_not_saved(app, client, sam, change, message):
    data = {"title": "Valid", "due_date": "2030-01-31", "priority": "low"} | change

    response = client.post("/tasks/new", data=data)

    assert response.status_code == 400
    assert message in response.text
    assert all_tasks(app) == []


def test_edit_task(app, client, task):
    url = f"/tasks/{task['id']}/edit"
    assert "Write report" in client.get(url).text

    client.post(url, data={"title": "Send report", "due_date": "2030-02-01", "priority": "low"})

    assert all_tasks(app) == [
        task | {"title": "Send report", "due_date": "2030-02-01", "priority": "low"}
    ]


def test_invalid_edit_keeps_the_saved_task(app, client, task):
    response = client.post(f"/tasks/{task['id']}/edit", data={"title": "", "priority": "low"})

    assert response.status_code == 400
    assert all_tasks(app) == [task]


def test_complete_task(app, client, task):
    response = client.post(f"/tasks/{task['id']}/complete", follow_redirects=True)

    assert "Done" in response.text
    assert all_tasks(app) == [task | {"completed": 1}]


def test_delete_task(app, client, task):
    client.post(f"/tasks/{task['id']}/delete")

    assert all_tasks(app) == []


def test_only_unfinished_past_tasks_are_overdue(client, sam):
    client.post("/tasks/new", data={"title": "Late", "due_date": "2000-01-01", "priority": "low"})
    assert "Overdue" in client.get("/tasks").text

    client.post("/tasks/1/complete")
    assert "Overdue" not in client.get("/tasks").text


def test_cannot_see_or_change_another_users_task(app, client, task):
    log_in(client, add_user(app, "alex"))
    url = f"/tasks/{task['id']}"
    changes = {"title": "Changed", "due_date": "", "priority": "low"}

    assert "Write report" not in client.get("/tasks").text
    assert client.get(f"{url}/edit").status_code == 404
    assert client.post(f"{url}/edit", data=changes).status_code == 404
    assert client.post(f"{url}/complete").status_code == 404
    assert client.post(f"{url}/delete").status_code == 404
    assert all_tasks(app) == [task]


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/tasks"),
        ("GET", "/tasks/new"),
        ("POST", "/tasks/new"),
        ("GET", "/tasks/1/edit"),
        ("POST", "/tasks/1/edit"),
        ("POST", "/tasks/1/complete"),
        ("POST", "/tasks/1/delete"),
    ],
)
def test_logged_out_users_are_sent_to_login(client, method, path):
    response = client.open(path, method=method)

    assert response.status_code == 302
    assert "/login" in response.location
