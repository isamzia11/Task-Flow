import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-only",
            "DATABASE_PATH": str(tmp_path / "data" / "test.db"),
            "APP_VERSION": "test-version",
        }
    )


@pytest.fixture
def client(app):
    return app.test_client()
