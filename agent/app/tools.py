"""Tools del agente de citas."""

import datetime as dt

from google.adk.tools import ToolContext

from app import calendar_client, config, scheduling
from app.calendar_client import CalendarError
from app.scheduling import WEEKDAYS_ES, RuleError

MONTHS_ES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
             "septiembre", "octubre", "noviembre", "diciembre"]


def _now() -> dt.datetime:
    return dt.datetime.now(config.TZ)


def _human_date(day: dt.date) -> str:
    return f"{WEEKDAYS_ES[day.weekday()]} {day.day} de {MONTHS_ES[day.month - 1]} de {day.year}"


def get_availability(date: str) -> dict:
    """Consulta los horarios libres para una cita en una fecha.

    Args:
        date: Fecha en formato AAAA-MM-DD.

    Returns:
        Horarios disponibles (HH:MM) o un error explicando la regla incumplida.
    """
    try:
        day = scheduling.parse_date(date)
        now = _now()
        candidates = scheduling.candidate_slots(day, now)
        if not candidates:
            return {"date": date, "fecha": _human_date(day), "available_times": [],
                    "nota": f"No hay horarios con al menos {config.MIN_LEAD_HOURS} h de anticipación ese día."}
        busy = calendar_client.busy_intervals(
            scheduling.slot_start(day, config.FIRST_HOUR),
            scheduling.slot_start(day, config.LAST_HOUR) + dt.timedelta(minutes=config.APPOINTMENT_MINUTES),
        )
        free = [s for s in candidates if not scheduling.overlaps(s, busy)]
        return {"date": date, "fecha": _human_date(day),
                "available_times": [s.strftime("%H:%M") for s in free]}
    except RuleError as exc:
        return {"error": str(exc)}
    except CalendarError:
        return {"error": "No se pudo consultar la agenda en este momento. Intenta más tarde."}


def book_appointment(date: str, time: str, patient_name: str, reason: str,
                     tool_context: ToolContext) -> dict:
    """Agenda la cita una vez que el paciente confirmó el resumen.

    Args:
        date: Fecha en formato AAAA-MM-DD.
        time: Hora de inicio en formato HH:MM (en punto, 09:00 a 17:00).
        patient_name: Nombre completo del paciente.
        reason: Motivo de la cita.

    Returns:
        Confirmación de la cita o un error explicando por qué no se pudo agendar.
    """
    patient_name, reason = (patient_name or "").strip(), (reason or "").strip()
    if not patient_name or not reason:
        return {"error": "Faltan datos: se requiere nombre del paciente y motivo de la cita."}
    phone = str(tool_context.user_id or "desconocido")
    try:
        day = scheduling.parse_date(date)
        start = scheduling.slot_start(day, scheduling.parse_time(time))
        scheduling.validate_slot(start, _now())
        end = start + dt.timedelta(minutes=config.APPOINTMENT_MINUTES)
        if scheduling.overlaps(start, calendar_client.busy_intervals(start, end)):
            return {"error": "Ese horario ya fue ocupado. Consulta de nuevo la disponibilidad."}
        event = calendar_client.create_event(
            start, end,
            summary=f"Cita – {patient_name}",
            description=f"Paciente: {patient_name}\nTeléfono: {phone}\nMotivo: {reason}",
            private={"patient_name": patient_name, "phone": phone, "reason": reason,
                     "source": "whatsapp-agent"},
        )
    except RuleError as exc:
        return {"error": str(exc)}
    except CalendarError:
        return {"error": "No se pudo registrar la cita en este momento. Intenta más tarde."}
    return {"status": "confirmed", "event_id": event.get("id"), "fecha": _human_date(day),
            "hora": start.strftime("%H:%M"), "paciente": patient_name, "motivo": reason}


def clinic_info() -> dict:
    """Devuelve nombre, dirección, teléfono y horario del consultorio.

    Returns:
        Datos del consultorio.
    """
    return config.CLINIC_INFO
