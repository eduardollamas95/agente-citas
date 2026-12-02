import hashlib
import hmac

from app import whatsapp

SECRET = "s3cret"


def sign(body: bytes) -> str:
    return "sha256=" + hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()


def test_signature_ok():
    assert whatsapp.valid_signature(b"{}", sign(b"{}"), SECRET)


def test_signature_bad():
    assert not whatsapp.valid_signature(b"{}", sign(b"{x}"), SECRET)
    assert not whatsapp.valid_signature(b"{}", None, SECRET)
    assert not whatsapp.valid_signature(b"{}", "md5=abc", SECRET)


def test_parse_text_and_ignore_status():
    payload = {"entry": [{"changes": [{"value": {
        "messages": [{"id": "wamid.1", "from": "5216671112233", "type": "text", "text": {"body": " Hola "}}],
    }}, {"value": {"statuses": [{"id": "wamid.0", "status": "read"}]}}]}]}
    msgs = whatsapp.parse_messages(payload)
    assert len(msgs) == 1 and msgs[0].text == "Hola" and msgs[0].phone == "5216671112233"


def test_parse_non_text():
    payload = {"entry": [{"changes": [{"value": {"messages": [{"id": "w2", "from": "1", "type": "image"}]}}]}]}
    assert whatsapp.parse_messages(payload)[0].type == "image"


def test_normalize_mexico():
    assert whatsapp.normalize_recipient("5216671112233") == "526671112233"
    assert whatsapp.normalize_recipient("526671112233") == "526671112233"
    assert whatsapp.normalize_recipient("15551410769") == "15551410769"


def test_format():
    assert whatsapp.to_whatsapp_format("## Hola\n**Lunes**: 09:00") == "Hola\n*Lunes*: 09:00"
