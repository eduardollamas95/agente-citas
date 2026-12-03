# CLAUDE.md

Demo: agente de IA para agendar citas dentales por WhatsApp (ADK Python + Agent Runtime + Cloud Run + Google Calendar).

## Al iniciar cada sesión
1. Leer `docs/bitacora.md` → *Estado actual* y *Siguiente paso*.
2. Verificar rama activa (`git branch --show-current`).
3. Requerimiento: `docs/requerimiento.md` (evolutivos en `docs/requerimientos/`, planes en `docs/planes/`). Metodología: `docs/metodologia.md`.

## Al cerrar cada sesión
- Agregar entrada en `docs/bitacora.md`, actualizar *Estado actual* y checklist; commit.

## Reglas
- Respuestas breves, concisas, sin explicaciones largas. Idioma: español.
- GCP: proyecto `citas-medicas-516517`, región `us-central1`, cuenta `eduardollamas95@gmail.com`.
- Ramas: `main` (desplegado) ← `develop` ← `fase-N-*`. Nunca desplegar sin aprobación explícita.
- Secretos solo en Secret Manager / `.env` local (ignorado). Nunca en el repo.
- Agente: usar agents-cli (skills `google-agents-cli-*`); spec en `agent/.agents-cli-spec.md`.

## Control de costos GCP (obligatorio)
- Evaluaciones (`agents-cli eval run/grade`, juez LLM): **no ejecutarlas sin aprobación del usuario**. Preferir que el usuario las corra.
- Las métricas gestionadas de Vertex (`multi_turn_task_success`, `multi_turn_tool_use_quality`) usan `gemini-3.1-pro-preview` + `gemini-3-flash-preview` como juez/simulador: ~95 % del costo del 2026-12-03 (~$80 vs ~$4 del agente). Preferir jueces locales con `gemini-3.8-flash`.
- Si se aprueba: máximo 1–2 casos por corrida, sin `judge_model_sampling_count` > 1, sin `eval optimize`, `eval analyze` ni `dataset synthesize`.
- Smoke tests con el modelo (`agents-cli run`): mínimos e indispensables; preferir tests unitarios (sin LLM).
- No crear recursos GCP nuevos (deploys, Cloud Run, Terraform) sin aprobación explícita; preferir `min_instances: 0`.

## Entorno local (WSL)
- El repo vive en `/mnt/c` (lento). Usar el venv en Linux FS antes de `uv`/`agents-cli` en `agent/`:
  `export UV_PROJECT_ENVIRONMENT=$HOME/.venvs/agente-citas-agent`
- Git push vía alias SSH `github.com-personal` (ya configurado en `origin`).
