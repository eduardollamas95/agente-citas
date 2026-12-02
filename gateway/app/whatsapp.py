"""Utilidades de WhatsApp Cloud API: firma, parseo de webhook y envío de mensajes."""

import hashlib
import hmac
import logging
import re
from dataclasses import dataclass

import httpx

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class IncomingMessage:
    message_id: str
    phone: str  # wa_id del remitente
    type: str
    text: str


def valid_signature(body: bytes, header: str | None, app_secret: str) -> bool:
    if not header or not header.startswith("sha256="):
        return False
    expected = hmac.new(app_secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header.removeprefix("sha256="))


def parse_messages(payload: dict) -> list[IncomingMessage]:
    """Extrae mensajes entrantes; ignora notificaciones de estado (sent/delivered/read)."""
    out = []
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            for msg in value.get("messages", []) or []:
                out.append(
                    IncomingMessage(
                        message_id=msg.get("id", ""),
                        phone=msg.get("from", ""),
                        type=msg.get("type", ""),
                        text=(msg.get("text") or {}).get("body", "").strip(),
                    )
                )
    return out


def normalize_recipient(wa_id: str) -> str:
    """México: el webhook trae 521XXXXXXXXXX pero el envío requiere 52XXXXXXXXXX."""
    if wa_id.startswith("521") and len(wa_id) == 13:
        return "52" + wa_id[3:]
    return wa_id


def to_whatsapp_format(text: str) -> str:
    """Markdown → formato WhatsApp (negritas con un solo asterisco)."""
    text = re.sub(r"\*\*(.+?)\*\*", r"*\1*", text)
    return re.sub(r"^#+\s*", "", text, flags=re.MULTILINE).strip()


async def send_text(client: httpx.AsyncClient, *, token: str, phone_number_id: str,
                    version: str, to: str, body: str) -> None:
    url = f"https://graph.facebook.com/{version}/{phone_number_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "to": normalize_recipient(to),
        "type": "text",
        "text": {"body": to_whatsapp_format(body)[:4096]},
    }
    resp = await client.post(url, json=payload, headers={"Authorization": f"Bearer {token}"})
    if resp.status_code >= 400:
        log.error("Graph API %s: %s", resp.status_code, resp.text[:300])


async def mark_read_typing(client: httpx.AsyncClient, *, token: str, phone_number_id: str,
                           version: str, message_id: str) -> None:
    """Marca el mensaje como leído y muestra "escribiendo…" (hasta 25 s o hasta responder)."""
    url = f"https://graph.facebook.com/{version}/{phone_number_id}/messages"
    payload = {"messaging_product": "whatsapp", "status": "read", "message_id": message_id,
               "typing_indicator": {"type": "text"}}
    try:
        resp = await client.post(url, json=payload, headers={"Authorization": f"Bearer {token}"})
        if resp.status_code >= 400:
            log.warning("Typing indicator %s: %s", resp.status_code, resp.text[:200])
    except httpx.HTTPError as exc:
        log.warning("Typing indicator falló: %s", exc)
