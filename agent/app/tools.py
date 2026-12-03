"""Tools del agente de citas."""

import datetime as dt

from google.adk.tools import ToolContext

from app import calendar_client, config, phones, scheduling
from app.calendar_client import CalendarError, EventNotFound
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
                     "source": "whatsapp-agent", "booked_at": _now().isoformat()},
        )
    except RuleError as exc:
        return {"error": str(exc)}
    except CalendarError:
        return {"error": "No se pudo registrar la cita en este momento. Intenta más tarde."}
    return {"status": "confirmed", "event_id": event.get("id"), "fecha": _human_date(day),
            "hora": start.strftime("%H:%M"), "paciente": patient_name, "motivo": reason}


NOT_FOUND = "No encontré esa cita entre las citas de tu número. Consulta tus citas de nuevo."
NO_PHONE = "No se pudo identificar tu número de WhatsApp."


def _summary(event: dict) -> dict:
    start, _ = calendar_client.event_interval(event)
    start = start.astimezone(config.TZ)
    private = (event.get("extendedProperties") or {}).get("private") or {}
    return {"event_id": event.get("id"), "fecha": _human_date(start.date()),
            "date": start.date().isoformat(), "hora": start.strftime("%H:%M"),
            "paciente": private.get("patient_name") or event.get("summary", ""),
            "motivo": private.get("reason", "")}


def _own_future_event(event_id: str, user_phone: str) -> dict:
    """Evento del remitente y aún no iniciado; si no, EventNotFound (sin revelar citas ajenas)."""
    event = calendar_client.get_event((event_id or "").strip())
    start, _ = calendar_client.event_interval(event)
    if not phones.owns(event, user_phone) or start <= _now():
        raise EventNotFound("Cita ajena, pasada o inexistente")
    return event


def get_my_appointments(tool_context: ToolContext) -> dict:
    """Lista las citas futuras del paciente (identificado por su número de WhatsApp).

    Returns:
        Citas futuras con event_id, fecha, hora y motivo, o un error.
    """
    user_phone = str(tool_context.user_id or "")
    if not phones.normalize(user_phone):
        return {"error": NO_PHONE}
    now = _now()
    try:
        events = calendar_client.list_events(now, now + dt.timedelta(days=config.MAX_DAYS_AHEAD + 1))
    except CalendarError:
        return {"error": "No se pudo consultar la agenda en este momento. Intenta más tarde."}
    mine = [_summary(e) for e in events
            if e.get("status") != "cancelled" and phones.owns(e, user_phone)
            and calendar_client.event_interval(e)[0] > now]
    return {"appointments": mine} if mine else {"appointments": [], "nota": "No tienes citas próximas."}


def reschedule_appointment(event_id: str, new_date: str, new_time: str,
                           tool_context: ToolContext) -> dict:
    """Mueve una cita del paciente a otra fecha y hora, tras su confirmación.

    Args:
        event_id: ID de la cita (de get_my_appointments).
        new_date: Nueva fecha en formato AAAA-MM-DD.
        new_time: Nueva hora de inicio en formato HH:MM (en punto, 09:00 a 17:00).

    Returns:
        La cita con su nueva fecha y hora, o un error explicando por qué no se pudo mover.
    """
    user_phone = str(tool_context.user_id or "")
    if not phones.normalize(user_phone):
        return {"error": NO_PHONE}
    try:
        day = scheduling.parse_date(new_date)
        start = scheduling.slot_start(day, scheduling.parse_time(new_time))
        scheduling.validate_slot(start, _now())
        end = start + dt.timedelta(minutes=config.APPOINTMENT_MINUTES)
        event = _own_future_event(event_id, user_phone)
        if scheduling.overlaps(start, calendar_client.busy_intervals_excluding(start, end, event["id"])):
            return {"error": "Ese horario ya está ocupado. Consulta de nuevo la disponibilidad."}
        updated = calendar_client.patch_event(event["id"], {
            "start": {"dateTime": start.isoformat(), "timeZone": str(config.TZ)},
            "end": {"dateTime": end.isoformat(), "timeZone": str(config.TZ)},
            # Nuevo horario: el recordatorio y la confirmación se reinician.
            "extendedProperties": {"private": {"booked_at": _now().isoformat(),
                                               "reminder_sent": "false", "status": "rescheduled"}},
        })
    except RuleError as exc:
        return {"error": str(exc)}
    except EventNotFound:
        return {"error": NOT_FOUND}
    except CalendarError:
        return {"error": "No se pudo mover la cita en este momento. Intenta más tarde."}
    return {"status": "rescheduled", **_summary(updated)}


def cancel_appointment(event_id: str, tool_context: ToolContext) -> dict:
    """Cancela (elimina) una cita del paciente, solo tras su confirmación explícita.

    Args:
        event_id: ID de la cita (de get_my_appointments).

    Returns:
        Confirmación de la cancelación o un error.
    """
    user_phone = str(tool_context.user_id or "")
    if not phones.normalize(user_phone):
        return {"error": NO_PHONE}
    try:
        event = _own_future_event(event_id, user_phone)
        calendar_client.delete_event(event["id"])
    except EventNotFound:
        return {"error": NOT_FOUND}
    except CalendarError:
        return {"error": "No se pudo cancelar la cita en este momento. Intenta más tarde."}
    return {"status": "cancelled", **_summary(event)}


def clinic_info() -> dict:
    """Devuelve nombre, dirección, teléfono y horario del consultorio.

    Returns:
        Datos del consultorio.
    """
    return config.CLINIC_INFO
