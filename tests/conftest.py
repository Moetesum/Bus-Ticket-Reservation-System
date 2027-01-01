import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

# Always use the separate test database, never the real one
os.environ["DB_NAME"] = "bus_test"

from app import create_app  # noqa: E402
from app.db import get_connection  # noqa: E402


@pytest.fixture
def app():
    """A fresh, empty set of tables plus sample data for every test."""
    with get_connection() as connection:
        name = connection.execute("SELECT current_database()").fetchone()[0]
        assert name == "bus_test", "refusing to erase a non-test database"
        connection.execute("DROP SCHEMA public CASCADE")
        connection.execute("CREATE SCHEMA public")
        connection.execute((ROOT / "database" / "schema.sql").read_text())
        connection.execute((ROOT / "database" / "seed.sql").read_text())
    return create_app()


@pytest.fixture
def new_user(app):
    def make(email):
        client = app.test_client()
        response = client.post(
            "/api/auth/register",
            json={"name": "Test User", "email": email, "password": "password123"},
        )
        assert response.status_code == 201
        return client

    return make


@pytest.fixture
def schedule_id(app):
    with get_connection() as connection:
        return connection.execute(
            "SELECT schedule_id FROM schedules WHERE departure_at > NOW() "
            "ORDER BY departure_at LIMIT 1"
        ).fetchone()[0]
