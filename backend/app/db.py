from __future__ import annotations

from fastapi import Request
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import Session, sessionmaker

from .models import Base, Charger, Member


def build_engine(database_url: str):
    is_sqlite = database_url.startswith("sqlite")
    connect_args = {"check_same_thread": False, "timeout": 30} if is_sqlite else {}
    engine = create_engine(database_url, connect_args=connect_args, future=True)
    if is_sqlite:
        @event.listens_for(engine, "connect")
        def _set_sqlite_pragmas(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA busy_timeout=30000")
            if "memory" not in database_url:
                cursor.execute("PRAGMA journal_mode=WAL")
            cursor.close()
    return engine


def init_schema(engine) -> None:
    Base.metadata.create_all(engine)


def seed_data(session_factory) -> None:
    with session_factory() as session:
        count = session.scalar(select(func.count()).select_from(Member))
        if count:
            return
        session.add_all(
            [
                Member(id=1, name="林夏", tier="plus", vehicle_connector="GB_DC", active=True),
                Member(id=2, name="周远", tier="standard", vehicle_connector="GB_AC", active=True),
                Member(id=3, name="许知", tier="standard", vehicle_connector="GB_DC", active=True),
                Member(id=4, name="沈安", tier="plus", vehicle_connector="GB_AC", active=True),
                Member(id=5, name="唐岚", tier="standard", vehicle_connector="GB_DC", active=False),
                Member(id=6, name="顾宁", tier="standard", vehicle_connector="GB_DC", active=True),
            ]
        )
        session.add_all(
            [
                Charger(id=1, name="松风路 1 号快充", connector="GB_DC", power_kw=60,
                        peak_cents_per_kwh=138, off_peak_cents_per_kwh=88, status="available"),
                Charger(id=2, name="松风路 2 号快充", connector="GB_DC", power_kw=120,
                        peak_cents_per_kwh=148, off_peak_cents_per_kwh=92, status="available"),
                Charger(id=3, name="梧桐里 1 号慢充", connector="GB_AC", power_kw=7,
                        peak_cents_per_kwh=86, off_peak_cents_per_kwh=52, status="available"),
                Charger(id=4, name="梧桐里 2 号慢充", connector="GB_AC", power_kw=11,
                        peak_cents_per_kwh=92, off_peak_cents_per_kwh=58, status="available"),
                Charger(id=5, name="滨江公园快充", connector="GB_DC", power_kw=60,
                        peak_cents_per_kwh=132, off_peak_cents_per_kwh=84, status="maintenance"),
                Charger(id=6, name="滨江公园慢充", connector="GB_AC", power_kw=7,
                        peak_cents_per_kwh=80, off_peak_cents_per_kwh=48, status="available"),
            ]
        )
        session.commit()


def build_session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False, class_=Session)


def get_db(request: Request):
    session = request.app.state.session_factory()
    try:
        yield session
    finally:
        session.close()
