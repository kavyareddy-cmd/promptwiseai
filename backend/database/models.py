# backend/database/models.py

from backend.database.db import initialize_database


def create_history_table():
    """Ensure the prompt_history table exists."""
    initialize_database()


initialize_database()
