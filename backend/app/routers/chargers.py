from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Charger
from ..presenters import charger_out
from ..schemas import ChargerUpdate
from ..services import update_charger

router = APIRouter(prefix="/api", tags=["chargers"])


@router.get("/chargers")
def list_chargers(db: Session = Depends(get_db)) -> list[dict]:
    chargers = db.execute(select(Charger).order_by(Charger.id.asc())).scalars().all()
    return [charger_out(charger) for charger in chargers]


@router.patch("/chargers/{charger_id}")
def patch_charger(charger_id: int, payload: ChargerUpdate, db: Session = Depends(get_db)) -> dict:
    return charger_out(update_charger(db, charger_id, payload))
