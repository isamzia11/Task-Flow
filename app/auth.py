"""Accounts: register, log in and log out."""

import sqlite3
from functools import wraps

from flask import (
    Blueprint,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db

MAX_USERNAME_LENGTH = 50
MIN_PASSWORD_LENGTH = 8

bp = Blueprint("auth", __name__)


@bp.before_app_request
def load_user():
    """Set g.user to the logged-in user's row, or None."""
    user_id = session.get("user_id")
    g.user = None
    if user_id is not None:
        g.user = get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def login_required(view):
    """Send logged-out visitors to the login page."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped_view


def find_error(username, password):
    """Return what is wrong with the registration details, or None."""
    if not username:
        return "Enter a username."
    if len(username) > MAX_USERNAME_LENGTH:
        return f"Use a username of {MAX_USERNAME_LENGTH} characters or fewer."
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Use a password of at least {MIN_PASSWORD_LENGTH} characters."
    return None


@bp.route("/register", methods=("GET", "POST"))
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        error = find_error(username, password)
        if error is None:
            db = get_db()
            try:
                db.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (username, generate_password_hash(password)),
                )
                db.commit()
            except sqlite3.IntegrityError:
                error = "That username is already taken."
            else:
                flash("Account created. You can now log in.")
                return redirect(url_for("auth.login"))
        flash(error)
    return render_template("auth/register.html", min_password_length=MIN_PASSWORD_LENGTH)


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if user is not None and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard.index"))
        # The same message for both mistakes, so it does not reveal which usernames exist.
        flash("Wrong username or password.")
    return render_template("auth/login.html")


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
