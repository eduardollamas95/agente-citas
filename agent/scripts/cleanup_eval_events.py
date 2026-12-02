"""Borra del calendario las citas creadas por los evals (patient_name='Paciente Eval').

Uso: uv run python scripts/cleanup_eval_events.py
"""

import datetime as dt
from urllib.parse import quote

from dotenv import load_dotenv

load_dotenv()

from app import calendar_client, config  # noqa: E402

now = dt.datetime.now(config.TZ)
data = calendar_client._call(
    "GET",
    f"/calendars/{quote(config.calendar_id())}/events",
    params={"privateExtendedProperty": "patient_name=Paciente Eval",
            "timeMin": now.isoformat(), "singleEvents": "true", "maxResults": 250},
)
for ev in data.get("items", []):
    calendar_client._call("DELETE", f"/calendars/{quote(config.calendar_id())}/events/{ev['id']}")
    print("borrado", ev["id"], ev["start"].get("dateTime"))
print("total:", len(data.get("items", [])))
