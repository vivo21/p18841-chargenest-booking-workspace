from __future__ import annotations

from .models import Charger, Member, Reservation
from .timeutil import iso_z


def member_out(member: Member) -> dict:
    return {
        "id": member.id,
        "name": member.name,
        "tier": member.tier,
        "vehicle_connector": member.vehicle_connector,
        "active": member.active,
    }


def charger_out(charger: Charger) -> dict:
    return {
        "id": charger.id,
        "name": charger.name,
        "connector": charger.connector,
        "power_kw": charger.power_kw,
        "peak_cents_per_kwh": charger.peak_cents_per_kwh,
        "off_peak_cents_per_kwh": charger.off_peak_cents_per_kwh,
        "status": charger.status,
    }


def reservation_out(reservation: Reservation) -> dict:
    return {
        "id": reservation.id,
        "charger_id": reservation.charger_id,
        "member_id": reservation.member_id,
        "start_at": iso_z(reservation.start_at),
        "end_at": iso_z(reservation.end_at),
        "status": reservation.status,
        "total_cents": reservation.total_cents,
        "created_at": iso_z(reservation.created_at),
        "cancelled_at": iso_z(reservation.cancelled_at),
    }
