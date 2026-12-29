from __future__ import annotations

from datetime import datetime, timezone

from fastapi import HTTPException

UTC = timezone.utc


def require_aware(value: datetime, field: str) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise HTTPException(status_code=422, detail=f"{field} 必须包含时区")
    return value.astimezone(UTC)


def validate_basic_window(
    start_at: datetime, end_at: datetime, now: datetime
) -> tuple[datetime, datetime]:
    start = require_aware(start_at, "start_at")
    end = require_aware(end_at, "end_at")
    if end <= start:
        raise HTTPException(status_code=422, detail="结束时间必须晚于开始时间")
    if start <= now.astimezone(UTC):
        raise HTTPException(status_code=422, detail="预约开始时间必须晚于当前时间")
    return start, end


def to_db_utc(value: datetime) -> datetime:
    return require_aware(value, "datetime").replace(tzinfo=None)


def from_db_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def iso_z(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
