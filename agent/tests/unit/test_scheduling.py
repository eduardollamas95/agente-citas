import datetime as dt

import pytest

from app import config
from app.scheduling import (RuleError, candidate_slots, free_slots, parse_time,
                            slot_start, validate_slot)

TZ = config.TZ
# Miércoles 2026-12-02 10:30
NOW = dt.datetime(2026, 12, 2, 10, 30, tzinfo=TZ)
THU = dt.date(2026, 12, 3)
FRI = dt.date(2026, 12, 4)


def test_weekend_rejected():
    with pytest.raises(RuleError):
        candidate_slots(dt.date(2026, 12, 5), NOW)  # sábado


def test_past_rejected():
    with pytest.raises(RuleError):
        candidate_slots(dt.date(2026, 12, 1), NOW)


def test_max_window():
    with pytest.raises(RuleError):
        candidate_slots(dt.date(2027, 1, 4), NOW)  # lunes a 33 días


def test_min_lead_24h():
    hours = [s.hour for s in candidate_slots(THU, NOW)]
    assert hours == [11, 12, 13, 14, 15, 16, 17]  # 10:00 queda a <24 h


def test_today_has_no_slots():
    assert candidate_slots(NOW.date(), NOW) == []


def test_full_day_9_to_17():
    assert [s.hour for s in candidate_slots(FRI, NOW)] == list(range(9, 18))


def test_overlap_excluded():
    busy = [(slot_start(FRI, 10) + dt.timedelta(minutes=30), slot_start(FRI, 11) + dt.timedelta(minutes=15))]
    hours = [s.hour for s in free_slots(FRI, NOW, busy)]
    assert 10 not in hours and 11 not in hours and 9 in hours and 12 in hours


def test_adjacent_busy_not_overlap():
    busy = [(slot_start(FRI, 9), slot_start(FRI, 10))]
    assert 10 in [s.hour for s in free_slots(FRI, NOW, busy)]


@pytest.mark.parametrize("value", ["08:00", "18:00", "10:30", "abc"])
def test_parse_time_invalid(value):
    with pytest.raises(RuleError):
        parse_time(value)


def test_parse_time_bounds():
    assert parse_time("09:00") == 9 and parse_time("17:00") == 17


def test_validate_slot_lead():
    with pytest.raises(RuleError):
        validate_slot(slot_start(THU, 10), NOW)
    validate_slot(slot_start(THU, 11), NOW)
