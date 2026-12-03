import datetime as dt
from types import SimpleNamespace

import pytest

from app import calendar_client, config, tools
from app.calendar_client import CalendarError

NOW = dt.datetime(2026, 12, 2, 10, 30, tzinfo=config.TZ)
CTX = SimpleNamespace(user_id="5216671112233")


@pytest.fixture(autouse=True)
def fixed_now(monkeypatch):
    monkeypatch.setattr(tools, "_now", lambda: NOW)


def test_availability_ok(monkeypatch):
    monkeypatch.setattr(calendar_client, "busy_intervals", lambda s, e: [])
    r = tools.get_availability("2026-12-04")
    assert r["available_times"][0] == "09:00" and len(r["available_times"]) == 9


def test_availability_weekend():
    assert "error" in tools.get_availability("2026-12-05")


def test_availability_bad_date():
    assert "error" in tools.get_availability("mañana")


def test_availability_calendar_down(monkeypatch):
    def boom(s, e):
        raise CalendarError("x")
    monkeypatch.setattr(calendar_client, "busy_intervals", boom)
    assert "error" in tools.get_availability("2026-12-04")


def test_book_ok(monkeypatch):
    created = {}
    monkeypatch.setattr(calendar_client, "busy_intervals", lambda s, e: [])
    def fake_create(start, end, summary, description, private):
        created.update(private=private, start=start)
        return {"id": "evt1"}
    monkeypatch.setattr(calendar_client, "create_event", fake_create)
    r = tools.book_appointment("2026-12-04", "10:00", "Ana López", "Limpieza", CTX)
    assert r["status"] == "confirmed" and r["event_id"] == "evt1"
    assert created["private"]["phone"] == "5216671112233"
    assert created["start"].hour == 10


def test_book_slot_taken(monkeypatch):
    monkeypatch.setattr(calendar_client, "busy_intervals", lambda s, e: [(s, e)])
    r = tools.book_appointment("2026-12-04", "10:00", "Ana", "Limpieza", CTX)
    assert "error" in r


def test_book_missing_data():
    assert "error" in tools.book_appointment("2026-12-04", "10:00", " ", "Limpieza", CTX)


def test_book_under_24h():
    assert "error" in tools.book_appointment("2026-12-03", "10:00", "Ana", "Limpieza", CTX)


def test_book_out_of_hours():
    assert "error" in tools.book_appointment("2026-12-04", "18:00", "Ana", "Limpieza", CTX)


def test_clinic_info():
    assert tools.clinic_info()["nombre"] == "Dentistika"


# --- Consultar / reprogramar / cancelar ---------------------------------

OWN = "5216671112233"


def _event(eid="evt1", start="2026-12-07T10:00:00-07:00", phone=OWN, **extra):
    end = (dt.datetime.fromisoformat(start) + dt.timedelta(hours=1)).isoformat()
    return {"id": eid, "status": "confirmed", "summary": "Cita – Ana",
            "start": {"dateTime": start}, "end": {"dateTime": end},
            "extendedProperties": {"private": {"phone": phone, "patient_name": "Ana", "reason": "Limpieza"}},
            **extra}


def test_my_appointments_filters_by_phone(monkeypatch):
    events = [_event("a"), _event("b", phone="5216670000000"),
              {"id": "c", "summary": "Manual", "description": "Tel: 667 111 2233",
               "start": {"dateTime": "2026-12-08T09:00:00-07:00"}, "end": {"dateTime": "2026-12-08T10:00:00-07:00"}},
              {"id": "d", "summary": "Bloqueo", "start": {"date": "2026-12-09"}, "end": {"date": "2026-12-10"}}]
    monkeypatch.setattr(calendar_client, "list_events", lambda s, e: events)
    r = tools.get_my_appointments(CTX)
    assert [a["event_id"] for a in r["appointments"]] == ["a", "c"]
    assert r["appointments"][0]["hora"] == "10:00"


def test_my_appointments_none(monkeypatch):
    monkeypatch.setattr(calendar_client, "list_events", lambda s, e: [])
    assert tools.get_my_appointments(CTX)["appointments"] == []


def test_my_appointments_no_phone():
    assert "error" in tools.get_my_appointments(SimpleNamespace(user_id="user"))


def test_reschedule_ok(monkeypatch):
    patched = {}
    monkeypatch.setattr(calendar_client, "get_event", lambda eid: _event(eid))
    monkeypatch.setattr(calendar_client, "list_events", lambda s, e: [_event("evt1", start=s.isoformat())])
    def fake_patch(eid, body):
        patched.update(body)
        return _event(eid, start=body["start"]["dateTime"])
    monkeypatch.setattr(calendar_client, "patch_event", fake_patch)
    r = tools.reschedule_appointment("evt1", "2026-12-08", "11:00", CTX)
    assert r["status"] == "rescheduled" and r["hora"] == "11:00" and r["date"] == "2026-12-08"
    assert patched["extendedProperties"]["private"]["reminder_sent"] == "false"


def test_reschedule_slot_taken(monkeypatch):
    monkeypatch.setattr(calendar_client, "get_event", lambda eid: _event(eid))
    monkeypatch.setattr(calendar_client, "list_events", lambda s, e: [_event("otro", start=s.isoformat())])
    assert "error" in tools.reschedule_appointment("evt1", "2026-12-08", "11:00", CTX)


def test_reschedule_ignores_transparent(monkeypatch):
    monkeypatch.setattr(calendar_client, "get_event", lambda eid: _event(eid))
    monkeypatch.setattr(calendar_client, "list_events",
                        lambda s, e: [_event("libre", start=s.isoformat(), transparency="transparent")])
    monkeypatch.setattr(calendar_client, "patch_event", lambda eid, b: _event(eid, start=b["start"]["dateTime"]))
    assert tools.reschedule_appointment("evt1", "2026-12-08", "11:00", CTX)["status"] == "rescheduled"


def test_reschedule_other_phone(monkeypatch):
    monkeypatch.setattr(calendar_client, "get_event", lambda eid: _event(eid, phone="5216670000000"))
    r = tools.reschedule_appointment("evt1", "2026-12-08", "11:00", CTX)
    assert r["error"] == tools.NOT_FOUND


def test_reschedule_rules(monkeypatch):
    monkeypatch.setattr(calendar_client, "get_event", lambda eid: _event(eid))
    assert "error" in tools.reschedule_appointment("evt1", "2026-12-05", "11:00", CTX)  # sábado
    assert "error" in tools.reschedule_appointment("evt1", "2026-12-03", "09:00", CTX)  # < 24 h


def test_reschedule_not_found(monkeypatch):
    def missing(eid):
        raise calendar_client.EventNotFound("x")
    monkeypatch.setattr(calendar_client, "get_event", missing)
    assert tools.reschedule_appointment("nope", "2026-12-08", "11:00", CTX)["error"] == tools.NOT_FOUND


def test_cancel_ok(monkeypatch):
    deleted = []
    monkeypatch.setattr(calendar_client, "get_event", lambda eid: _event(eid))
    monkeypatch.setattr(calendar_client, "delete_event", deleted.append)
    r = tools.cancel_appointment("evt1", CTX)
    assert r["status"] == "cancelled" and deleted == ["evt1"]


def test_cancel_other_phone(monkeypatch):
    deleted = []
    monkeypatch.setattr(calendar_client, "get_event", lambda eid: _event(eid, phone="5216670000000"))
    monkeypatch.setattr(calendar_client, "delete_event", deleted.append)
    assert tools.cancel_appointment("evt1", CTX)["error"] == tools.NOT_FOUND and not deleted


def test_cancel_past(monkeypatch):
    monkeypatch.setattr(calendar_client, "get_event", lambda eid: _event(eid, start="2026-12-01T10:00:00-07:00"))
    assert tools.cancel_appointment("evt1", CTX)["error"] == tools.NOT_FOUND
