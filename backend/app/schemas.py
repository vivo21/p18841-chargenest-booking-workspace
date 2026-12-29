from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ReservationCreate(StrictModel):
    charger_id: int = Field(gt=0)
    member_id: int = Field(gt=0)
    start_at: datetime
    end_at: datetime


class ChargerUpdate(StrictModel):
    status: Literal["available", "maintenance"] | None = None
    peak_cents_per_kwh: int | None = Field(default=None, gt=0, le=100000)
    off_peak_cents_per_kwh: int | None = Field(default=None, gt=0, le=100000)
