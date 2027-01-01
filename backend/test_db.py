from app.db import get_connection


def test_database_connection():
    # No try/except: if the database is down, this test must fail
    with get_connection() as connection:
        assert connection.execute("SELECT 1").fetchone()[0] == 1
