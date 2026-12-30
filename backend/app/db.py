
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


# Find the project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables from the project root
load_dotenv(BASE_DIR / ".env")


def get_connection():
    """Create and return a PostgreSQL database connection."""

    required_settings = [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
    ]

    missing = [
        setting
        for setting in required_settings
        if not os.getenv(setting)
    ]

    if missing:
        raise RuntimeError(
            f"Missing database settings: {', '.join(missing)}"
        )

    connection = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )

    return connection
