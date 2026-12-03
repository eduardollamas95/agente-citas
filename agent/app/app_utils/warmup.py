"""Warm-up al arrancar la instancia: evita pagar la inicialización en el 1.er mensaje.

Sin llamadas al modelo (no consume tokens). Cada paso es opcional: si falla, se
registra y la instancia arranca igual. Desactivar con AGENT_WARMUP=false.
"""

import asyncio
import datetime as dt
import logging
import os
import time

log = logging.getLogger(__name__)


def enabled() -> bool:
    return os.environ.get("AGENT_WARMUP", "true").lower() not in ("false", "0")


def _calendar() -> None:
    from app import calendar_client, config

    if config.calendar_id():
        now = dt.datetime.now(config.TZ)
        calendar_client.busy_intervals(now, now + dt.timedelta(minutes=1))  # auth + conexión


def _model_client() -> None:
    from app.agent import root_agent

    model = root_agent.model
    # Metadatos del modelo: abre conexión y token sin generar tokens (sin costo).
    model.api_client.models.get(model=model.model)


async def _sessions(app_name: str) -> None:
    from app.app_utils import services

    await services.get_session_service().list_sessions(app_name=app_name, user_id="warmup")


async def run(app_name: str) -> None:
    if not enabled():
        return
    from app.app_utils import reasoning_engine_adapter

    get_runtime = reasoning_engine_adapter.warm_runtime
    steps = [
        ("reasoning_engine", lambda: asyncio.to_thread(get_runtime) if get_runtime
         else asyncio.to_thread(log.warning, "warmup: reasoning_engine no registrado")),
        ("model_client", lambda: asyncio.to_thread(_model_client)),
        ("sessions", lambda: _sessions(app_name)),
        ("calendar", lambda: asyncio.to_thread(_calendar)),
    ]
    total = time.perf_counter()
    for name, step in steps:
        start = time.perf_counter()
        try:
            await step()
            log.warning("warmup %s ok en %.2f s", name, time.perf_counter() - start)
        except Exception:  # el warm-up nunca debe impedir el arranque
            log.exception("warmup %s falló", name)
    log.warning("warmup total %.2f s", time.perf_counter() - total)
