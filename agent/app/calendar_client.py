"""Cliente mínimo de Google Calendar API v3 (REST) usando la SA del agente."""

import datetime as dt
from functools import lru_cache
from urllib.parse import quote

import google.auth
from google.auth import impersonated_credentials
from google.auth.transport.requests import AuthorizedSession

from app import config

SCOPES = ["https://www.googleapis.com/auth/calendar"]
BASE = "https://www.googleapis.com/calendar/v3"
TIMEOUT = 15


class CalendarError(RuntimeError):
    """Fallo al consultar o escribir en el calendario."""


@lru_cache(maxsize=1)
def _session() -> AuthorizedSession:
    if not config.calendar_id():
        raise CalendarError("CALENDAR_ID no configurado.")
    source, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
    if config.calendar_sa():
        creds = impersonated_credentials.Credentials(
            source_credentials=source, target_principal=config.calendar_sa(), target_scopes=SCOPES
        )
    else:
        creds, _ = google.auth.default(scopes=SCOPES)
    return AuthorizedSession(creds)


def _call(method: str, path: str, **kwargs) -> dict:
    try:
        resp = _session().request(method, f"{BASE}{path}", timeout=TIMEOUT, **kwargs)
    except CalendarError:
        raise
    except Exception as exc:  # red, auth
        raise CalendarError(f"Calendario inaccesible: {exc}") from exc
    if resp.status_code >= 400:
        raise CalendarError(f"Calendar API {resp.status_code}: {resp.text[:200]}")
    return resp.json() if resp.content else {}


def busy_intervals(start: dt.datetime, end: dt.datetime) -> list[tuple[dt.datetime, dt.datetime]]:
    body = {
        "timeMin": start.isoformat(),
        "timeMax": end.isoformat(),
        "timeZone": str(config.TZ),
        "items": [{"id": config.calendar_id()}],
    }
    data = _call("POST", "/freeBusy", json=body)
    cal = data.get("calendars", {}).get(config.calendar_id(), {})
    if cal.get("errors"):
        raise CalendarError(f"Calendario inaccesible: {cal['errors']}")
    return [
        (dt.datetime.fromisoformat(b["start"]), dt.datetime.fromisoformat(b["end"]))
        for b in cal.get("busy", [])
    ]


def create_event(
    start: dt.datetime, end: dt.datetime, summary: str, description: str, private: dict
) -> dict:
    body = {
        "summary": summary,
        "description": description,
        "start": {"dateTime": start.isoformat(), "timeZone": str(config.TZ)},
        "end": {"dateTime": end.isoformat(), "timeZone": str(config.TZ)},
        "extendedProperties": {"private": private},
    }
    return _call("POST", f"/calendars/{quote(config.calendar_id())}/events", json=body)
