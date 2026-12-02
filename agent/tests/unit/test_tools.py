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
