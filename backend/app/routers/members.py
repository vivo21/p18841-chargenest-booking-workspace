from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Member
from ..presenters import member_out

router = APIRouter(prefix="/api", tags=["members"])


@router.get("/members")
def list_members(db: Session = Depends(get_db)) -> list[dict]:
    members = db.execute(select(Member).order_by(Member.id.asc())).scalars().all()
    return [member_out(member) for member in members]
