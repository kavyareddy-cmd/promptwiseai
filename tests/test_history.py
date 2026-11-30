# tests/test_history.py

import pytest
from backend.database import db
from backend.database.history_service import (
    save_history,
    get_history,
    delete_history,
    clear_history
)


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    test_db_path = str(tmp_path / "test_prompwise_history.db")
    monkeypatch.setattr(db, "DATABASE_PATH", test_db_path)
    db.initialize_database()
    yield


def test_save_history():
    record_id = save_history(
        original_prompt="Explain AI",
        optimized_prompt="Explain artificial intelligence...",
        domain="AI/ML",
        score=80,
        original_score=45,
        analysis={"clarity": 65},
        suggestions=["Add examples"]
    )
    assert isinstance(record_id, int)

    records = get_history()
    assert len(records) == 1
    assert records[0]["domain"] == "AI/ML"
    assert records[0]["analysis"] == {"clarity": 65}


def test_delete_history():
    save_history(
        original_prompt="Test prompt",
        optimized_prompt="Optimized test prompt",
        domain="General",
        score=70
    )

    records = get_history()
    record_id = records[0]["id"]

    deleted = delete_history(record_id)
    assert deleted is True

    updated_records = get_history()
    assert all(item["id"] != record_id for item in updated_records)


def test_clear_history():
    save_history(
        original_prompt="One",
        optimized_prompt="Optimized One",
        domain="General",
        score=75
    )
    clear_history()

    records = get_history()
    assert len(records) == 0
