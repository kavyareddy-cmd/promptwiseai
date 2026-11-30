# backend/database/db.py

from contextlib import contextmanager
import os
import sqlite3

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

LOCAL_DATABASE_PATH = os.path.join(BASE_DIR, "prompwise_history.db")


def _resolve_database_path():
    configured_path = os.environ.get("DATABASE_PATH")
    if configured_path:
        return configured_path
    if os.environ.get("VERCEL"):
        return "/tmp/app.db"
    return LOCAL_DATABASE_PATH


DATABASE_PATH = _resolve_database_path()


def get_connection():
    """Return a configured SQLite connection with Row factory."""
    os.makedirs(os.path.dirname(os.path.abspath(DATABASE_PATH)), exist_ok=True)
    connection = sqlite3.connect(
        DATABASE_PATH,
        check_same_thread=False
    )
    connection.row_factory = sqlite3.Row
    return connection


@contextmanager
def get_db():
    """Context manager yielding an initialized SQLite connection."""
    initialize_database()
    connection = get_connection()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database():
    """Create the prompt_history table and migrate optional columns if needed."""
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompt_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_prompt TEXT NOT NULL,
                optimized_prompt TEXT NOT NULL,
                domain TEXT NOT NULL,
                score INTEGER NOT NULL,
                original_score INTEGER DEFAULT 0,
                analysis_json TEXT DEFAULT '{}',
                suggestions_json TEXT DEFAULT '[]',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("PRAGMA table_info(prompt_history)")
        existing_cols = {row["name"] for row in cursor.fetchall()}

        migrations = {
            "original_score": "ALTER TABLE prompt_history ADD COLUMN original_score INTEGER DEFAULT 0",
            "analysis_json": "ALTER TABLE prompt_history ADD COLUMN analysis_json TEXT DEFAULT '{}'",
            "suggestions_json": "ALTER TABLE prompt_history ADD COLUMN suggestions_json TEXT DEFAULT '[]'",
        }
        for col, ddl in migrations.items():
            if col not in existing_cols:
                cursor.execute(ddl)

        connection.commit()
    finally:
        connection.close()
