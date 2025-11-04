"""
Pagination utility functions for offset and cursor-based pagination.
"""
from typing import Optional, Tuple
from datetime import datetime


def parse_cursor(cursor: Optional[str]) -> Optional[Tuple[datetime, int]]:
    """
    Parse a cursor string into (created_at, id) tuple.
    Format: "2025-11-04T10:00:01Z,12345"
    """
    if not cursor:
        return None
    
    try:
        parts = cursor.split(",")
        if len(parts) != 2:
            return None
        
        created_at = datetime.fromisoformat(parts[0].replace("Z", "+00:00"))
        record_id = int(parts[1])
        return (created_at, record_id)
    except (ValueError, AttributeError):
        return None


def format_cursor(created_at: datetime, record_id: int) -> str:
    """
    Format a cursor from (created_at, id) tuple.
    Format: "2025-11-04T10:00:01Z,12345"
    """
    return f"{created_at.isoformat()},{record_id}"
