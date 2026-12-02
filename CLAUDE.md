# CLAUDE.md

Demo: agente de IA para agendar citas dentales por WhatsApp (ADK Python + Agent Runtime + Cloud Run + Google Calendar).

## Al iniciar cada sesión
1. Leer `docs/bitacora.md` → *Estado actual* y *Siguiente paso*.
2. Verificar rama activa (`git branch --show-current`).
3. Requerimiento: `docs/requerimiento.md`. Metodología: `docs/metodologia.md`.

## Al cerrar cada sesión
- Agregar entrada en `docs/bitacora.md`, actualizar *Estado actual* y checklist; commit.

## Reglas
- Respuestas breves, concisas, sin explicaciones largas. Idioma: español.
- GCP: proyecto `citas-medicas-516517`, región `us-central1`, cuenta `eduardollamas95@gmail.com`.
- Ramas: `main` (desplegado) ← `develop` ← `fase-N-*`. Nunca desplegar sin aprobación explícita.
- Secretos solo en Secret Manager / `.env` local (ignorado). Nunca en el repo.
- Agente: usar agents-cli (skills `google-agents-cli-*`); spec en `agent/.agents-cli-spec.md`.

## Entorno local (WSL)
- El repo vive en `/mnt/c` (lento). Usar el venv en Linux FS antes de `uv`/`agents-cli` en `agent/`:
  `export UV_PROJECT_ENVIRONMENT=$HOME/.venvs/agente-citas-agent`
- Git push vía alias SSH `github.com-personal` (ya configurado en `origin`).
