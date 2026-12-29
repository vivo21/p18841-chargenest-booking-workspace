from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Reservation
from ..presenters import reservation_out
from ..schemas import ReservationCreate
from ..services import cancel_reservation, create_reservation

router = APIRouter(prefix="/api", tags=["reservations"])


@router.get("/reservations")
def list_reservations(
    member_id: int | None = None,
    charger_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
) -> list[dict]:
    query = select(Reservation)
    if member_id is not None:
        query = query.where(Reservation.member_id == member_id)
    if charger_id is not None:
        query = query.where(Reservation.charger_id == charger_id)
    if status is not None:
        query = query.where(Reservation.status == status)
    rows = db.execute(query.order_by(Reservation.start_at.asc(), Reservation.id.asc())).scalars().all()
    return [reservation_out(row) for row in rows]


@router.get("/reservations/{reservation_id}")
def get_reservation(reservation_id: int, db: Session = Depends(get_db)) -> dict:
    reservation = db.get(Reservation, reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail="预约不存在")
    return reservation_out(reservation)


@router.post("/reservations", status_code=201)
def post_reservation(
    payload: ReservationCreate, request: Request, db: Session = Depends(get_db)
) -> dict:
    reservation = create_reservation(db, payload, request.app.state.clock())
    return reservation_out(reservation)


@router.post("/reservations/{reservation_id}/cancel")
def post_cancel(reservation_id: int, request: Request, db: Session = Depends(get_db)) -> dict:
    reservation = cancel_reservation(db, reservation_id, request.app.state.clock())
    return reservation_out(reservation)
