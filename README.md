# Agente de citas por WhatsApp (demo)

Agente ADK (Gemini) que agenda citas dentales por WhatsApp usando Google Calendar.

```
WhatsApp Cloud API → Cloud Run (gateway/) → Agent Runtime (agent/) → Google Calendar
```

**Estado:** demo funcional (2026-12-02). Gateway: https://whatsapp-gateway-826874368445.us-central1.run.app/webhook · Número de prueba WhatsApp: +1 555 141 0769.

- Requerimiento: [docs/requerimiento.md](docs/requerimiento.md)
- Metodología y fases: [docs/metodologia.md](docs/metodologia.md)
- Avance: [docs/bitacora.md](docs/bitacora.md)
- Setup Meta: [docs/meta-whatsapp-setup.md](docs/meta-whatsapp-setup.md)

## Estructura
- `agent/` – agente ADK (agents-cli) desplegado en Agent Runtime. Tests: `uv run pytest tests/unit`.
- `gateway/` – webhook FastAPI desplegado en Cloud Run. Tests: `uv run pytest`.

En WSL usar venvs en Linux FS: `UV_PROJECT_ENVIRONMENT=$HOME/.venvs/agente-citas-{agent,gateway}`.
