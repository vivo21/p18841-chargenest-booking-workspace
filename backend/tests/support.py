from __future__ import annotations


def shanghai(date_value: str, time_value: str) -> str:
    return f"{date_value}T{time_value}:00+08:00"


def payload(
    charger_id: int,
    member_id: int,
    start_at: str,
    end_at: str,
) -> dict:
    return {
        "charger_id": charger_id,
        "member_id": member_id,
        "start_at": start_at,
        "end_at": end_at,
    }
