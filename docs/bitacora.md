# Bitácora del proyecto

## Estado actual
- **Fase activa:** 1 – Agente (Meta en paralelo por el usuario)
- **Rama activa:** fase-1-agente
- **Siguiente paso:** Aprobar spec `.agents-cli-spec.md` → scaffold.
- **Bloqueos:** ninguno.

## Checklist por fase

### Fase 0 – Bases
- [x] gcloud autenticado como eduardollamas95@gmail.com, proyecto `citas-medicas-516517` (billing activo)
- [x] APIs habilitadas: aiplatform, run, cloudbuild, artifactregistry, secretmanager, calendar-json, iam, iamcredentials, cloudresourcemanager
- [x] Estructura de docs, metodología y bitácora
- [x] Ramas `main` y `develop` (push a GitHub vía alias SSH `github.com-personal`)
- [x] ADC local con la cuenta personal + quota project
- [ ] App Meta + número de prueba + token permanente (System User) + App Secret
- [x] Calendario del dentista definido: "Dentistika" en eduardollamas95@gmail.com
- [x] Calendario compartido con la SA y verificado (lectura, freeBusy, crear/borrar evento)
- [x] Pendientes §9: L-V, America/Mazatlan (Culiacán), anticipación mín. 24 h, consultorio "Dentistika" (dirección/teléfono ficticios). Supuestos: máx. 30 días, sin festivos

### Fase 1 – Agente (rama `fase-1-agente`)
- [ ] Spec `.agents-cli-spec.md` aprobada
- [ ] Scaffold con agents-cli (`agent/`, ADK Python, target Agent Runtime)
- [x] SA `agente-citas-sa` creada (TokenCreator para el usuario)
- [x] Calendario compartido con la SA
- [ ] Tools: `get_availability`, `book_appointment`, `clinic_info` + tests
- [ ] Prompt/instrucción del agente
- [ ] Evals con umbral acordado
- [ ] Despliegue a Agent Runtime (con aprobación)

### Fase 2 – Gateway WhatsApp (rama `fase-2-gateway`)
- [ ] Webhook FastAPI: verificación GET, firma `X-Hub-Signature-256`, 200 inmediato, dedupe `message.id`
- [ ] Invocación a Agent Runtime (session por teléfono) y respuesta vía Graph API
- [ ] Secretos en Secret Manager
- [ ] Despliegue Cloud Run + webhook configurado en Meta
- [ ] Prueba E2E con criterios de aceptación §8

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
