from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional


LEVEL_COLORS = {
    "info": "blue",
    "success": "green",
    "error": "red",
    "warning": "orange",
}


def log_event(level: str, message: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Create a structured event entry for the UI log."""
    level_normalized = level.lower()
    return {
        "level": level_normalized,
        "color": LEVEL_COLORS.get(level_normalized, "blue"),
        "message": message,
        "metadata": metadata or {},
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
