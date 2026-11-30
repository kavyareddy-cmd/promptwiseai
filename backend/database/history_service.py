# backend/database/history_service.py

import json
from backend.database.db import get_db


def save_history(
    original_prompt,
    optimized_prompt,
    domain,
    score,
    original_score=0,
    analysis=None,
    suggestions=None
):
    """Persist an optimization record and return its new row id."""
    analysis_json = json.dumps(analysis or {}, ensure_ascii=False)
    suggestions_json = json.dumps(suggestions or [], ensure_ascii=False)

    with get_db() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO prompt_history
            (
                original_prompt,
                optimized_prompt,
                domain,
                score,
                original_score,
                analysis_json,
                suggestions_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            original_prompt,
            optimized_prompt,
            domain,
            int(round(score)),
            int(round(original_score)),
            analysis_json,
            suggestions_json
        ))
        return cursor.lastrowid


def _deserialize_record(row):
    record = dict(row)
    try:
        record["analysis"] = json.loads(record.get("analysis_json") or "{}")
    except (json.JSONDecodeError, TypeError):
        record["analysis"] = {}
    try:
        record["suggestions"] = json.loads(record.get("suggestions_json") or "[]")
    except (json.JSONDecodeError, TypeError):
        record["suggestions"] = []
    return record


def get_history():
    """Return all saved prompt history records newest-first."""
    with get_db() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT *
            FROM prompt_history
            ORDER BY id DESC
        """)
        records = cursor.fetchall()
        return [_deserialize_record(record) for record in records]


def delete_history(record_id):
    """Delete a single prompt history record by id."""
    with get_db() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            DELETE FROM prompt_history
            WHERE id = ?
        """, (record_id,))
        return cursor.rowcount > 0


def clear_history():
    """Remove all saved prompt history records."""
    with get_db() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            DELETE FROM prompt_history
        """)
        return cursor.rowcount
