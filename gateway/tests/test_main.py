import hashlib
import hmac
import json

import pytest
from fastapi.testclient import TestClient

from app import config, main, whatsapp

SETTINGS = config.Settings(project="p", phone_number_id="123", graph_api_version="v24.0", agent_mode="local",
                           local_agent_url="http://x", agent_runtime_resource="", app_name="app",
                           whatsapp_token="tok", app_secret="sec", verify_token="vt")


class FakeAgent:
    def __init__(self, reply="Respuesta", fail=False):
        self.calls, self.reply, self.fail = [], reply, fail

    async def ask(self, user_id, text):
        self.calls.append((user_id, text))
        if self.fail:
            raise RuntimeError("boom")
        return self.reply


@pytest.fixture
def ctx(monkeypatch):
    sent = []
    agent = FakeAgent()
    monkeypatch.setattr(main, "get_settings", lambda: SETTINGS)
    monkeypatch.setattr(main, "build_agent", lambda http: agent)
    main.State.deduper = main.Deduper()

    async def fake_send(client, **kw):
        sent.append(kw)
    monkeypatch.setattr(whatsapp, "send_text", fake_send)

    async def fake_typing(client, **kw):
        sent.append({"typing": kw["message_id"]})
    monkeypatch.setattr(whatsapp, "mark_read_typing", fake_typing)
    with TestClient(main.app) as client:
        yield client, agent, sent


def post(client, payload, secret="sec"):
    body = json.dumps(payload).encode()
    sig = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return client.post("/webhook", content=body,
                       headers={"X-Hub-Signature-256": sig, "Content-Type": "application/json"})


def msg(mid="wamid.1", type_="text", text="Hola"):
    m = {"id": mid, "from": "5216671112233", "type": type_}
    if type_ == "text":
        m["text"] = {"body": text}
    return {"entry": [{"changes": [{"value": {"messages": [m]}}]}]}


def test_verify_ok(ctx):
    client, _, _ = ctx
    r = client.get("/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "vt", "hub.challenge": "42"})
    assert r.status_code == 200 and r.text == "42"


def test_verify_bad_token(ctx):
    client, _, _ = ctx
    r = client.get("/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "x", "hub.challenge": "42"})
    assert r.status_code == 403


def test_invalid_signature(ctx):
    client, agent, _ = ctx
    assert post(client, msg(), secret="otra").status_code == 401
    assert agent.calls == []


def test_text_message_flow(ctx):
    client, agent, sent = ctx
    assert post(client, msg()).status_code == 200
    assert agent.calls == [("5216671112233", "Hola")]
    assert sent[0] == {"typing": "wamid.1"}
    assert sent[1]["to"] == "5216671112233" and sent[1]["body"] == "Respuesta"


def test_dedupe(ctx):
    client, agent, sent = ctx
    post(client, msg())
    post(client, msg())
    assert len(agent.calls) == 1 and len(sent) == 2


def test_non_text(ctx):
    client, agent, sent = ctx
    post(client, msg(type_="audio"))
    assert agent.calls == [] and sent[1]["body"] == main.ONLY_TEXT


def test_agent_failure_fallback(ctx):
    client, agent, sent = ctx
    agent.fail = True
    post(client, msg())
    assert sent[1]["body"] == main.FALLBACK
