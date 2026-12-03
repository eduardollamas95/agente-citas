import asyncio

from app.app_utils import reasoning_engine_adapter, warmup


def test_failures_do_not_block_startup(monkeypatch):
    calls = []

    def boom():
        calls.append("x")
        raise RuntimeError("sin red")

    monkeypatch.setattr(reasoning_engine_adapter, "warm_runtime", boom)
    monkeypatch.setattr(warmup, "_model_client", boom)
    monkeypatch.setattr(warmup, "_calendar", boom)

    async def sessions_boom(app_name):
        raise RuntimeError("sin red")

    monkeypatch.setattr(warmup, "_sessions", sessions_boom)
    asyncio.run(warmup.run("app"))  # no lanza
    assert len(calls) == 3


def test_disabled(monkeypatch):
    monkeypatch.setenv("AGENT_WARMUP", "false")
    monkeypatch.setattr(warmup, "_calendar", lambda: (_ for _ in ()).throw(AssertionError("no debe correr")))
    asyncio.run(warmup.run("app"))
