import pytest

from app.db import get_db

PASSWORD = "correct-horse"


def register(client, username="sam", password=PASSWORD):
    return client.post("/register", data={"username": username, "password": password})


def log_in(client, username="sam", password=PASSWORD):
    return client.post("/login", data={"username": username, "password": password})


def count_users(app):
    with app.app_context():
        return get_db().execute("SELECT COUNT(*) FROM users").fetchone()[0]


@pytest.mark.parametrize("path", ["/register", "/login"])
def test_forms_open(client, path):
    assert client.get(path).status_code == 200


def test_register_stores_hashed_password(app, client):
    response = register(client)

    assert response.status_code == 302
    assert response.location == "/login"
    with app.app_context():
        user = get_db().execute("SELECT * FROM users").fetchone()
    assert user["username"] == "sam"
    assert PASSWORD not in user["password_hash"]


@pytest.mark.parametrize(
    ("username", "password", "message"),
    [
        ("", PASSWORD, "Enter a username."),
        ("   ", PASSWORD, "Enter a username."),
        ("a" * 51, PASSWORD, "50 characters or fewer"),
        ("sam", "short", "at least 8 characters"),
    ],
)
def test_register_rejects_invalid_details(app, client, username, password, message):
    response = register(client, username, password)

    assert message in response.text
    assert count_users(app) == 0


@pytest.mark.parametrize("username", ["sam", "Sam", " SAM "])
def test_register_rejects_taken_username(app, client, username):
    register(client)

    response = register(client, username)

    assert "That username is already taken." in response.text
    assert count_users(app) == 1


@pytest.mark.parametrize("username", ["sam", "SAM"])
def test_login_opens_dashboard(client, username):
    register(client)

    response = log_in(client, username)

    assert response.status_code == 302
    assert response.location == "/"
    assert "You are logged in as sam." in client.get("/").text


@pytest.mark.parametrize(("username", "password"), [("sam", "wrong-password"), ("nobody", PASSWORD)])
def test_login_rejects_wrong_details(client, username, password):
    register(client)

    response = log_in(client, username, password)

    assert "Wrong username or password." in response.text
    assert client.get("/").location == "/login"


def test_dashboard_is_blocked_when_logged_out(client):
    response = client.get("/")

    assert response.status_code == 302
    assert response.location == "/login"


def test_logout_ends_session(client):
    register(client)
    log_in(client)

    response = client.post("/logout")

    assert response.location == "/login"
    assert client.get("/").location == "/login"


def test_logout_needs_post(client):
    assert client.get("/logout").status_code == 405


def test_deleted_user_is_logged_out(app, client):
    register(client)
    log_in(client)
    with app.app_context():
        get_db().execute("DELETE FROM users")
        get_db().commit()

    assert client.get("/").location == "/login"
