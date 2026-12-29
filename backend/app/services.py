from __future__ import annotations

from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Charger, Member, Reservation
from .schemas import ChargerUpdate, ReservationCreate
from .timeutil import to_db_utc, validate_basic_window


def load_member_and_charger(db: Session, member_id: int, charger_id: int) -> tuple[Member, Charger]:
    member = db.get(Member, member_id)
    if member is None:
        raise HTTPException(status_code=404, detail="会员不存在")
    charger = db.get(Charger, charger_id)
    if charger is None:
        raise HTTPException(status_code=404, detail="充电桩不存在")
    if not member.active:
        raise HTTPException(status_code=409, detail="会员已停用，无法预约")
    if charger.status != "available":
        raise HTTPException(status_code=409, detail="充电桩维护中，暂不可预约")
    return member, charger


def simple_total_cents(charger: Charger, start_at: datetime, end_at: datetime) -> int:
    hours = Decimal(int((end_at - start_at).total_seconds())) / Decimal(3600)
    amount = Decimal(charger.power_kw) * hours * Decimal(charger.off_peak_cents_per_kwh)
    return int(amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def create_reservation(db: Session, payload: ReservationCreate, now: datetime) -> Reservation:
    member, charger = load_member_and_charger(db, payload.member_id, payload.charger_id)
    start, end = validate_basic_window(payload.start_at, payload.end_at, now)
    reservation = Reservation(
        charger_id=charger.id,
        member_id=member.id,
        start_at=to_db_utc(start),
        end_at=to_db_utc(end),
        status="confirmed",
        total_cents=simple_total_cents(charger, start, end),
        created_at=now.replace(tzinfo=None),
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation


def cancel_reservation(db: Session, reservation_id: int, now: datetime) -> Reservation:
    reservation = db.get(Reservation, reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail="预约不存在")
    if reservation.status == "confirmed":
        reservation.status = "cancelled"
        reservation.cancelled_at = now.replace(tzinfo=None)
        db.commit()
        db.refresh(reservation)
    return reservation


def update_charger(db: Session, charger_id: int, payload: ChargerUpdate) -> Charger:
    charger = db.get(Charger, charger_id)
    if charger is None:
        raise HTTPException(status_code=404, detail="充电桩不存在")
    changes = payload.model_dump(exclude_unset=True)
    for key, value in changes.items():
        if value is not None:
            setattr(charger, key, value)
    db.commit()
    db.refresh(charger)
    return charger
