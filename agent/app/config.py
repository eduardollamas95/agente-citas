"""Configuración del consultorio y reglas de negocio."""

import os
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Mazatlan")  # Culiacán
FIRST_HOUR = 9  # primera cita 09:00
LAST_HOUR = 17  # última cita 17:00
APPOINTMENT_MINUTES = 60
WORKDAYS = {0, 1, 2, 3, 4}  # lunes a viernes
MIN_LEAD_HOURS = 24
MAX_DAYS_AHEAD = 30



def calendar_id() -> str:
    return os.environ.get("CALENDAR_ID", "")


def calendar_sa() -> str:
    return os.environ.get("CALENDAR_SA", "")

CLINIC_INFO = {
    "nombre": "Dentistika",
    "direccion": "Av. Álvaro Obregón 1234, Col. Centro, Culiacán, Sinaloa",
    "telefono": "667 123 4567",
    "horario": "Lunes a viernes de 09:00 a 18:00",
    "citas": "Citas de 1 hora, de lunes a viernes, con inicio entre 09:00 y 17:00",
}
