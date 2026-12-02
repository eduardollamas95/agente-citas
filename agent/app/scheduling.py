"""Reglas de agenda (lógica pura, sin I/O)."""

import datetime as dt

from app import config

WEEKDAYS_ES = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


class RuleError(ValueError):
    """Violación de una regla de negocio; el mensaje se muestra al modelo."""


def parse_date(value: str) -> dt.date:
    try:
        return dt.date.fromisoformat(value.strip())
    except (ValueError, AttributeError):
        raise RuleError(f"Fecha inválida '{value}'. Usa el formato AAAA-MM-DD.") from None


def parse_time(value: str) -> int:
    """Devuelve la hora (int) de un 'HH:MM' en punto dentro del horario."""
    try:
        t = dt.time.fromisoformat(value.strip())
    except (ValueError, AttributeError):
        raise RuleError(f"Hora inválida '{value}'. Usa el formato HH:MM.") from None
    if t.minute or t.second or not (config.FIRST_HOUR <= t.hour <= config.LAST_HOUR):
        raise RuleError(
            f"Las citas inician en punto entre {config.FIRST_HOUR:02d}:00 y {config.LAST_HOUR:02d}:00."
        )
    return t.hour


def slot_start(day: dt.date, hour: int) -> dt.datetime:
    return dt.datetime.combine(day, dt.time(hour), tzinfo=config.TZ)


def validate_day(day: dt.date, now: dt.datetime) -> None:
    today = now.astimezone(config.TZ).date()
    if day.weekday() not in config.WORKDAYS:
        raise RuleError(f"El {WEEKDAYS_ES[day.weekday()]} no hay citas; solo de lunes a viernes.")
    if day < today:
        raise RuleError("La fecha ya pasó.")
    if day > today + dt.timedelta(days=config.MAX_DAYS_AHEAD):
        raise RuleError(f"Solo se agenda con un máximo de {config.MAX_DAYS_AHEAD} días de anticipación.")


def candidate_slots(day: dt.date, now: dt.datetime) -> list[dt.datetime]:
    """Inicios de cita del día que cumplen horario y anticipación mínima."""
    validate_day(day, now)
    earliest = now + dt.timedelta(hours=config.MIN_LEAD_HOURS)
    return [
        s
        for h in range(config.FIRST_HOUR, config.LAST_HOUR + 1)
        if (s := slot_start(day, h)) >= earliest
    ]


def overlaps(start: dt.datetime, busy: list[tuple[dt.datetime, dt.datetime]]) -> bool:
    end = start + dt.timedelta(minutes=config.APPOINTMENT_MINUTES)
    return any(b_start < end and start < b_end for b_start, b_end in busy)


def free_slots(
    day: dt.date, now: dt.datetime, busy: list[tuple[dt.datetime, dt.datetime]]
) -> list[dt.datetime]:
    return [s for s in candidate_slots(day, now) if not overlaps(s, busy)]


def validate_slot(start: dt.datetime, now: dt.datetime) -> None:
    validate_day(start.date(), now)
    if start < now + dt.timedelta(hours=config.MIN_LEAD_HOURS):
        raise RuleError(f"Las citas requieren al menos {config.MIN_LEAD_HOURS} horas de anticipación.")
