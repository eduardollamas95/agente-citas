"""Teléfonos: normalización a E.164 y propietario de una cita (lógica pura)."""

import re

DEFAULT_CC = "52"  # México
_DESC_PHONE = re.compile(r"\bTel(?:[ée]fono)?\s*:\s*(\+?[\d][\d\s\-().]{6,}\d)", re.IGNORECASE)


def normalize(raw: str | None) -> str | None:
    """Normaliza a E.164 (+52XXXXXXXXXX para México). None si no es válido.

    Acepta el wa_id de WhatsApp (521XXXXXXXXXX → +52XXXXXXXXXX) y números de 10 dígitos.
    """
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 10:
        return f"+{DEFAULT_CC}{digits}"
    if len(digits) == 13 and digits.startswith("521"):
        return f"+52{digits[3:]}"
    if 11 <= len(digits) <= 15:
        return f"+{digits}"
    return None


def from_event(event: dict) -> str | None:
    """Teléfono del paciente: `extendedProperties.private.phone` o `Tel: ...` en la descripción."""
    private = (event.get("extendedProperties") or {}).get("private") or {}
    if phone := normalize(private.get("phone")):
        return phone
    match = _DESC_PHONE.search(event.get("description") or "")
    return normalize(match.group(1)) if match else None


def owns(event: dict, user_phone: str | None) -> bool:
    """True si la cita pertenece al número del remitente."""
    mine = normalize(user_phone)
    return bool(mine) and from_event(event) == mine
