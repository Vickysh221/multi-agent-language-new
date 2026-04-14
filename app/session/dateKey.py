from __future__ import annotations

from datetime import UTC, datetime


def getDateKey(value: datetime | None = None) -> str:
    date = value.astimezone(UTC) if value is not None else datetime.now(UTC)
    return date.date().isoformat()
