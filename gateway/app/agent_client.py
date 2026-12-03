"""Clientes del agente: local (API de ADK) o remoto (Agent Runtime, sesiones administradas)."""

import datetime as dt
import json
import logging
import time
from typing import Protocol

import google.auth
import google.auth.transport.requests
import httpx

log = logging.getLogger("gateway.agent")

SESSION_TTL = dt.timedelta(hours=24)  # pasado este tiempo se inicia conversación nueva
TIMEOUT = httpx.Timeout(120.0)


class AgentClient(Protocol):
    async def ask(self, user_id: str, text: str) -> str: ...


def final_text(events: list[dict]) -> str:
    """Texto de la última respuesta del modelo (ignora llamadas a tools)."""
    for ev in reversed(events):
        content = ev.get("content") or {}
        if ev.get("author") == "user" or content.get("role") == "user":
            continue
        texts = [p["text"] for p in content.get("parts", []) if p.get("text")]
        if texts:
            return "".join(texts).strip()
    return ""


class LocalAgentClient:
    """Agente local servido por `agents-cli playground` / uvicorn (API de ADK)."""

    def __init__(self, base_url: str, app_name: str, http: httpx.AsyncClient):
        self.base, self.app, self.http = base_url.rstrip("/"), app_name, http

    async def ask(self, user_id: str, text: str) -> str:
        sid = f"wa-{user_id}"
        await self.http.post(f"{self.base}/apps/{self.app}/users/{user_id}/sessions/{sid}", json={})
        resp = await self.http.post(
            f"{self.base}/run",
            json={"appName": self.app, "userId": user_id, "sessionId": sid,
                  "newMessage": {"role": "user", "parts": [{"text": text}]}},
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
        return final_text(resp.json())


class RemoteAgentClient:
    """Agente en Agent Runtime vía contrato reasoning_engine (:query / :streamQuery)."""

    def __init__(self, resource: str, http: httpx.AsyncClient):
        location = resource.split("/locations/")[1].split("/")[0]
        self.url = f"https://{location}-aiplatform.googleapis.com/v1/{resource}"
        self.http = http
        self._creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])

    def _headers(self) -> dict:
        if not self._creds.valid:
            self._creds.refresh(google.auth.transport.requests.Request())
        return {"Authorization": f"Bearer {self._creds.token}"}

    async def _query(self, method: str, **kwargs) -> dict:
        resp = await self.http.post(f"{self.url}:query", headers=self._headers(),
                                    json={"class_method": method, "input": kwargs}, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json().get("output") or {}

    async def _session_id(self, user_id: str) -> str:
        out = await self._query("async_list_sessions", user_id=user_id)
        sessions = out.get("sessions", []) if isinstance(out, dict) else []
        now = dt.datetime.now(dt.UTC).timestamp()
        recent = [s for s in sessions
                  if now - float(s.get("last_update_time") or s.get("lastUpdateTime") or 0)
                  < SESSION_TTL.total_seconds()]
        if recent:
            return max(recent, key=lambda s: float(s.get("last_update_time") or s.get("lastUpdateTime") or 0))["id"]
        created = await self._query("async_create_session", user_id=user_id)
        return created["id"]

    async def ask(self, user_id: str, text: str) -> str:
        t0 = time.perf_counter()
        sid = await self._session_id(user_id)
        t_session = time.perf_counter() - t0
        events = []
        async with self.http.stream(
            "POST", f"{self.url}:streamQuery", headers=self._headers(), timeout=TIMEOUT,
            json={"class_method": "async_stream_query",
                  "input": {"user_id": user_id, "session_id": sid, "message": text}},
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line.strip():
                    events.append(json.loads(line))
        log.info("timing agente: sesion=%.2fs stream=%.2fs eventos=%d",
                 t_session, time.perf_counter() - t0 - t_session, len(events))
        return final_text(events)
