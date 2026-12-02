# Bitácora del proyecto

## Estado actual
- **Fase activa:** 2 – Gateway WhatsApp
- **Rama activa:** main
- **Siguiente paso:** Cerrar Fase 2 (criterios §8 cumplidos). Recursos en reposo: Agent Runtime min 0, Cloud Run min 0.
- **Bloqueos:** ninguno.

## Checklist por fase

### Fase 0 – Bases
- [x] gcloud autenticado como eduardollamas95@gmail.com, proyecto `citas-medicas-516517` (billing activo)
- [x] APIs habilitadas: aiplatform, run, cloudbuild, artifactregistry, secretmanager, calendar-json, iam, iamcredentials, cloudresourcemanager
- [x] Estructura de docs, metodología y bitácora
- [x] Ramas `main` y `develop` (push a GitHub vía alias SSH `github.com-personal`)
- [x] ADC local con la cuenta personal + quota project
- [x] App Meta + número de prueba + token permanente (System User) + App Secret; 3 secretos en Secret Manager
- [x] Calendario del dentista definido: "Dentistika" en eduardollamas95@gmail.com
- [x] Calendario compartido con la SA y verificado (lectura, freeBusy, crear/borrar evento)
- [x] Pendientes §9: L-V, America/Mazatlan (Culiacán), anticipación mín. 24 h, consultorio "Dentistika" (dirección/teléfono ficticios). Supuestos: máx. 30 días, sin festivos

### Fase 1 – Agente (rama `fase-1-agente`)
- [x] Spec `.agents-cli-spec.md` aprobada (movida a `agent/`)
- [x] Scaffold con agents-cli (`agent/`, ADK Python, target Agent Runtime)
- [x] SA `agente-citas-sa` creada (TokenCreator para el usuario)
- [x] Calendario compartido con la SA
- [x] Tools: `get_availability`, `book_appointment`, `clinic_info` + 24 tests unitarios
- [x] Prompt/instrucción del agente (fecha actual inyectada)
- [x] Evals: principal 3/3 (1.00), reglas 4/4 (1.00)
- [x] Despliegue a Agent Runtime (merge develop→main)
- [x] Prueba mínima del agente desplegado (usuario: CLI A2A y playground de consola OK)
- ✅ **Fase 1 cerrada**

### Fase 2 – Gateway WhatsApp (rama `fase-2-gateway`)
- [x] Webhook FastAPI: verificación GET, firma `X-Hub-Signature-256`, 200 inmediato (BackgroundTasks), dedupe `message.id`, lock por teléfono
- [x] 15 tests unitarios del gateway
- [x] Invocación a agente: modo `local` (API ADK) y `remote` (Agent Runtime `:query`/`:streamQuery`, sesión por teléfono, TTL 24 h; contrato de sesiones verificado)
- [x] Respuesta vía Graph API (normaliza 521→52 para México)
- [x] Secretos en Secret Manager (env en Cloud Run o lectura directa en local)
- [~] Prueba local con túnel: descartada (se prueba directo lo desplegado)
- [x] Despliegue Cloud Run `whatsapp-gateway` → https://whatsapp-gateway-826874368445.us-central1.run.app
- [x] Webhook configurado en Meta
- [x] Prueba E2E por WhatsApp: cita creada en Calendar (usuario)

## Registro de sesiones

### 2026-12-02 – Sesión 1
- Verificada autenticación gcloud y proyecto.
- Habilitadas APIs base en GCP.
- Definida metodología (docs/metodologia.md), estructura, ramas y bitácora.
- Creada guía de Meta (docs/meta-whatsapp-setup.md).
- **Hallazgo:** ADC (`application_default_credentials.json`) impersona `sdhmvp-back@shd-datalake-dev` (otro proyecto). Debe regenerarse antes de desarrollo local.

### 2026-12-02 – Sesión 1 (cont.)
- Push de `main` y `develop`; remote cambiado a `git@github.com-personal:...` (la llave por defecto es la cuenta de trabajo).
- Creada rama `fase-1-agente`.
- Creada SA `agente-citas-sa@citas-medicas-516517.iam.gserviceaccount.com`.
- Borrador de spec en `.agents-cli-spec.md` (pendiente aprobación).
- ADC corregido (cuenta personal, quota project `citas-medicas-516517`).
- CALENDAR_ID: `6a203ebe0592f00e0e0f672b43c5a44445828fe4fa5f4ceb4cf371ac8b0d77b6@group.calendar.google.com` (TZ America/Mazatlan). SA verificada con lectura y escritura.

### 2026-12-02 – Sesión 1 (Fase 1)
- Scaffold `agent/` (adk_python, agent_runtime, identidad SA). Modelo `gemini-3.8-flash`.
- Código: `config.py`, `scheduling.py` (reglas puras), `calendar_client.py` (REST + impersonación de SA), `tools.py`.
- E2E local: agendó cita real "Juan Pérez Prueba" lun 7-dic 10:00 (queda en el calendario como evidencia).
- Venv movido a `~/.venvs/agente-citas-agent` (`UV_PROJECT_ENVIRONMENT`): en `/mnt/c` el servidor tardaba >30 s.
- Evals: se otorgó `roles/aiplatform.user` al service agent `gcp-sa-vertex-eval` (403 en autorater).
  `multi_turn_task_success` da 500 en casos sin tool calls y asume que el objetivo es reservar → casos de reglas en suite aparte con juez local.
- Nota: casos de eval con fecha fija 2026-12-14; actualizar cuando caduque.

### 2026-12-02 – Sesión 1 (cierre Fase 1)
- Reglas de control de costos agregadas a CLAUDE.md (evals solo con aprobación, 1–2 casos).
- Meta: IDs registrados; 3 secretos creados por el usuario.
- Merge `fase-1-agente` → `develop` → `main`.
- Roles a `agente-citas-sa`: aiplatform.user, logging.logWriter, cloudtrace.agent, serviceUsageConsumer, TokenCreator sobre sí misma.
- Desplegado en Agent Runtime: `projects/826874368445/locations/us-central1/reasoningEngines/7048475639828971520` (SA agente-citas-sa, min_instances 0).
- Fase 2 acordada: gateway primero en local (agente local + túnel cloudflared), luego Cloud Run.

### 2026-12-02 – Sesión 1 (Fase 2)
- Fase 1 cerrada (usuario probó CLI A2A y playground de consola).
- Gateway en `gateway/` (FastAPI): main, whatsapp, agent_client, config; Dockerfile; venv en `~/.venvs/agente-citas-gateway`.
- Pendiente Cloud Run: BackgroundTasks requiere `--no-cpu-throttling` (o CPU siempre asignada) y `max-instances=1` por dedupe en memoria.
- Merge `fase-2-gateway` → `develop` → `main`.
- SA `gateway-sa`: secretAccessor (solo los 3 secretos), aiplatform.user, logging.logWriter.
- `roles/run.builder` a la SA default de Compute (necesario para `gcloud run deploy --source` en proyecto nuevo).
- Cloud Run: min 0 / max 1 instancias, `--no-cpu-throttling`, público, modo `remote`.
- Smoke test: verify token correcto 200, incorrecto 403, POST sin firma 401.
- Pendiente menor: `/healthz` está reservado por Cloud Run (404) → renombrar a `/health` en el próximo deploy.

### 2026-12-02 – Diagnóstico inicial de latencia (logs existentes)
| Msg | Webhook→respuesta | Agente | Nota |
|---|---|---|---|
| 1 | 54.7 s | ~3 s | Arranque en frío de Agent Runtime (~34 s contenedor + ~16 s 1.ª petición) |
| 2 | 7.7 s | ~6.2 s | 2 llamadas LLM (tool) |
| 3 | 3.5 s | ~2.5 s | 1 llamada LLM |
| 4 | 17.3 s | ~16 s | Sin desglose (¿tool Calendar o LLM lento?) |
| 5 | 6.2 s | ~4.7 s | 2 llamadas LLM ~2.4 s c/u |
- Overhead gateway: sesiones ~0.3–0.5 s; envío Graph ~1 s.
- Solo 1 traza exportada a Cloud Trace; "Failed to export metrics 403" (SA sin monitoring.metricWriter).
- 429 en callbacks de estado de Meta (max-instances=1); Meta reintenta, sin impacto al usuario.

### 2026-12-02 – Mejoras de latencia (rama `fase-2-latencia`)
- Agente: `thinking_level=LOW`; Agent Runtime `--min-instances 1` (≈ $2.9–3.4 USD/24 h; 1 vCPU/4 GiB).
- Gateway: marca leído + indicador "escribiendo…" (Graph API `typing_indicator`); `/healthz` → `/health`.
- Gateway Cloud Run se mantiene min 0. Evals no re-ejecutadas (regla de costos); unit tests 24 + 15 OK.
- Desplegados ambos desde `main`.

### 2026-12-02 – Resultado de latencia y bajada de recursos
- Pruebas del usuario con 2 números (min 1 instancia + thinking LOW + typing): mensajes típicos **3–6.5 s** (antes 3.5–17 s).
- Primer mensaje tras el redeploy: ~30 s → el `AdkApp` se inicializa en la 1.ª petición aunque haya instancia mínima. Mejora futura: inicializar al arrancar (warm-up).
- Agent Runtime regresado a `--min-instances 0` (redeploy desde main). Cloud Run ya estaba en min 0. Costo en reposo ≈ 0 (salvo almacenamiento de imágenes y secretos, centavos).
