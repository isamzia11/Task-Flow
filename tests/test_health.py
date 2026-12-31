import pytest

from app import create_app
from app.db import get_db


def test_health_returns_status_and_version(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok", "version": "test-version"}


def test_settings_come_from_environment(monkeypatch, tmp_path):
    database = tmp_path / "missing-folder" / "taskflow.db"
    monkeypatch.setenv("SECRET_KEY", "from-environment")
    monkeypatch.setenv("DATABASE_PATH", str(database))
    monkeypatch.setenv("APP_VERSION", "v9.9.9")

    app = create_app()

    assert app.config["SECRET_KEY"] == "from-environment"
    assert database.exists()
    assert app.test_client().get("/health").get_json()["version"] == "v9.9.9"


def test_app_refuses_to_start_without_secret_key(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app()


def test_restart_keeps_existing_data(app):
    with app.app_context():
        get_db().execute("INSERT INTO users (username, password_hash) VALUES ('sam', 'x')")
        get_db().commit()

    restarted = create_app(
        {"SECRET_KEY": "test-only", "DATABASE_PATH": app.config["DATABASE_PATH"]}
    )

    with restarted.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM users").fetchone()[0] == 1
