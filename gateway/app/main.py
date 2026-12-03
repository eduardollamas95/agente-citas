"""Gateway WhatsApp → agente de citas.

GET  /webhook  verificación de Meta (hub.challenge)
POST /webhook  valida firma, responde 200 de inmediato y procesa en segundo plano
"""

import asyncio
import logging
import time
from contextlib import asynccontextmanager

import httpx
from fastapi import BackgroundTasks, FastAPI, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse

from app import whatsapp
from app.agent_client import AgentClient, LocalAgentClient, RemoteAgentClient
from app.config import get_settings

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("gateway")

DEDUPE_TTL = 3600  # s
FALLBACK = "Lo siento, tuve un problema para procesar tu mensaje. Intenta de nuevo en unos minutos."
ONLY_TEXT = "Por ahora solo puedo leer mensajes de texto. ¿En qué te ayudo?"


class Deduper:
    """Deduplicación en memoria por message.id (demo: una sola instancia)."""

    def __init__(self, ttl: int = DEDUPE_TTL):
        self.ttl, self._seen = ttl, {}

    def seen(self, message_id: str) -> bool:
        now = time.monotonic()
        self._seen = {k: t for k, t in self._seen.items() if now - t < self.ttl}
        if message_id in self._seen:
            return True
        self._seen[message_id] = now
        return False


class State:
    http: httpx.AsyncClient
    agent: AgentClient
    deduper = Deduper()
    locks: dict[str, asyncio.Lock] = {}


def build_agent(http: httpx.AsyncClient) -> AgentClient:
    s = get_settings()
    if s.agent_mode == "remote":
        return RemoteAgentClient(s.agent_runtime_resource, http)
    return LocalAgentClient(s.local_agent_url, s.app_name, http)


@asynccontextmanager
async def lifespan(app: FastAPI):
    State.http = httpx.AsyncClient(timeout=30)
    State.agent = build_agent(State.http)
    log.info("Gateway listo (modo %s)", get_settings().agent_mode)
    yield
    await State.http.aclose()


app = FastAPI(title="WhatsApp Gateway", lifespan=lifespan)


@app.get("/health")
async def healthz() -> dict:
    return {"status": "ok"}


@app.get("/webhook")
async def verify(mode: str = Query("", alias="hub.mode"),
                 token: str = Query("", alias="hub.verify_token"),
                 challenge: str = Query("", alias="hub.challenge")):
    if mode == "subscribe" and token == get_settings().verify_token:
        return PlainTextResponse(challenge)
    raise HTTPException(status_code=403, detail="Verificación fallida")


@app.post("/webhook")
async def receive(request: Request, background: BackgroundTasks) -> dict:
    body = await request.body()
    if not whatsapp.valid_signature(body, request.headers.get("X-Hub-Signature-256"),
                                    get_settings().app_secret):
        raise HTTPException(status_code=401, detail="Firma inválida")
    for msg in whatsapp.parse_messages(await request.json()):
        if not msg.message_id or State.deduper.seen(msg.message_id):
            continue
        background.add_task(handle_message, msg)
    return {"status": "received"}


async def handle_message(msg: whatsapp.IncomingMessage) -> None:
    s = get_settings()
    lock = State.locks.setdefault(msg.phone, asyncio.Lock())
    async with lock:  # un mensaje a la vez por paciente (misma sesión)
        t0 = time.perf_counter()
        await whatsapp.mark_read_typing(State.http, token=s.whatsapp_token, phone_number_id=s.phone_number_id,
                                        version=s.graph_api_version, message_id=msg.message_id)
        t_typing = time.perf_counter()
        if msg.type != "text" or not msg.text:
            reply = ONLY_TEXT
        else:
            try:
                reply = await State.agent.ask(msg.phone, msg.text) or FALLBACK
            except Exception:
                log.exception("Error invocando al agente (msg %s)", msg.message_id)
                reply = FALLBACK
        t_agent = time.perf_counter()
        await whatsapp.send_text(State.http, token=s.whatsapp_token, phone_number_id=s.phone_number_id,
                                 version=s.graph_api_version, to=msg.phone, body=reply)
        t_end = time.perf_counter()
        log.info("Respondido msg %s timing: typing=%.2fs agente=%.2fs envio=%.2fs total=%.2fs",
                 msg.message_id, t_typing - t0, t_agent - t_typing, t_end - t_agent, t_end - t0)
