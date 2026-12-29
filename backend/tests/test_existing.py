from __future__ import annotations

from support import payload, shanghai


def test_health_and_seed_data(api):
    assert api.get("/api/health").json() == {"status": "ok"}
    members = api.get("/api/members")
    chargers = api.get("/api/chargers")
    assert members.status_code == 200
    assert chargers.status_code == 200
    assert len(members.json()) == 6
    assert len(chargers.json()) == 6
    assert {row["name"] for row in members.json()} >= {"林夏", "周远", "许知"}
    assert {row["connector"] for row in chargers.json()} == {"GB_DC", "GB_AC"}


def test_create_and_list_reservation_keeps_existing_contract(api):
    body = payload(1, 3, shanghai("2027-01-05", "09:00"), shanghai("2027-01-05", "10:00"))
    created = api.post("/api/reservations", json=body)
    assert created.status_code == 201, created.text
    data = created.json()
    assert data["id"] > 0
    assert data["charger_id"] == 1
    assert data["member_id"] == 3
    assert data["status"] == "confirmed"
    assert data["start_at"].endswith("Z")
    assert data["end_at"].endswith("Z")
    listed = api.get("/api/reservations", params={"member_id": 3})
    assert listed.status_code == 200
    assert [row["id"] for row in listed.json()] == [data["id"]]
    fetched = api.get(f"/api/reservations/{data['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["status"] == "confirmed"


def test_cancel_reservation_keeps_record_and_sets_cancelled(api):
    body = payload(1, 3, shanghai("2027-01-05", "09:00"), shanghai("2027-01-05", "10:00"))
    created = api.post("/api/reservations", json=body)
    assert created.status_code == 201, created.text
    reservation_id = created.json()["id"]
    cancelled = api.post(f"/api/reservations/{reservation_id}/cancel")
    assert cancelled.status_code == 200, cancelled.text
    assert cancelled.json()["status"] == "cancelled"
    assert api.get(f"/api/reservations/{reservation_id}").json()["status"] == "cancelled"


def test_unknown_reservation_and_charger_return_not_found(api):
    assert api.get("/api/reservations/999999").status_code == 404
    assert api.post("/api/reservations/999999/cancel").status_code == 404
    assert api.patch("/api/chargers/999999", json={"status": "maintenance"}).status_code == 404
