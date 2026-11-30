# backend/api/history.py

from fastapi import APIRouter, HTTPException

from backend.database.history_service import (
    clear_history,
    delete_history,
    get_history
)

router = APIRouter(prefix="/history", tags=["History"])


@router.get("")
def list_history():
    """Return all saved prompt optimization records."""
    records = get_history()
    return {
        "count": len(records),
        "items": records
    }


@router.delete("/{record_id}")
def delete_history_item(record_id: int):
    """Delete a single prompt history record by id."""
    deleted = delete_history(record_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="History record not found")
    return {"message": "History deleted successfully", "id": record_id}


@router.delete("")
def clear_all_history():
    """Clear all prompt history records."""
    removed_count = clear_history()
    return {"message": "All history cleared successfully", "deleted_count": removed_count}
