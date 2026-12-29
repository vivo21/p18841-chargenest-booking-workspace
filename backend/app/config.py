from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = BACKEND_DIR / "data" / "chargenest.db"


def env_now() -> datetime:
    raw = os.environ.get("CHARGENEST_NOW", "").strip()
    if raw:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            raise ValueError("CHARGENEST_NOW must include a timezone")
        return parsed.astimezone(timezone.utc)
    return datetime.now(timezone.utc)


def env_database_url() -> str:
    explicit = os.environ.get("CHARGENEST_DATABASE_URL", "").strip()
    if explicit:
        return explicit
    raw_path = os.environ.get("CHARGENEST_DB_PATH", "").strip()
    db_path = Path(raw_path).expanduser() if raw_path else DEFAULT_DB_PATH
    if not db_path.is_absolute():
        db_path = Path.cwd() / db_path
    db_path = db_path.resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return "sqlite+pysqlite:///" + db_path.as_posix()
