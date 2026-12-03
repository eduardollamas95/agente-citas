import pytest

from app import phones


@pytest.mark.parametrize("raw,expected", [
    ("5216691234567", "+526691234567"),   # wa_id México
    ("526691234567", "+526691234567"),
    ("669 123 4567", "+526691234567"),    # 10 dígitos → +52
    ("(669) 123-4567", "+526691234567"),
    ("+1 555 141 0769", "+15551410769"),
    ("12345", None),
    ("", None),
    (None, None),
    ("desconocido", None),
])
def test_normalize(raw, expected):
    assert phones.normalize(raw) == expected


def test_from_event_private_first():
    e = {"extendedProperties": {"private": {"phone": "5216691234567"}},
         "description": "Tel: 667 000 0000"}
    assert phones.from_event(e) == "+526691234567"


@pytest.mark.parametrize("desc", ["Tel: 669 123 4567", "Limpieza\ntel:6691234567", "Teléfono: 669-123-4567"])
def test_from_event_description(desc):
    assert phones.from_event({"description": desc}) == "+526691234567"


def test_from_event_block_without_phone():
    assert phones.from_event({"summary": "Bloqueo: comida", "description": "Sin pacientes"}) is None


def test_owns():
    e = {"description": "Tel: 669 123 4567"}
    assert phones.owns(e, "5216691234567")
    assert not phones.owns(e, "5216670000000")
    assert not phones.owns({"description": ""}, "")
