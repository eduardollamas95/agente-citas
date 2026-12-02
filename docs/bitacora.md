# Bitácora del proyecto

## Estado actual
- **Fase activa:** 0 – Bases
- **Rama activa:** develop
- **Siguiente paso:** Corregir ADC local; obtener credenciales Meta (docs/meta-whatsapp-setup.md); responder pendientes del requerimiento §9; iniciar Fase 1 (spec del agente).
- **Bloqueos:** ADC local impersona una SA de otro proyecto (ver 2026-12-02).

## Checklist por fase

### Fase 0 – Bases
- [x] gcloud autenticado como eduardollamas95@gmail.com, proyecto `citas-medicas-516517` (billing activo)
- [x] APIs habilitadas: aiplatform, run, cloudbuild, artifactregistry, secretmanager, calendar-json, iam, iamcredentials, cloudresourcemanager
- [x] Estructura de docs, metodología y bitácora
- [x] Ramas `main` y `develop`
- [ ] ADC local con la cuenta personal (`gcloud auth application-default login`)
- [ ] App Meta + número de prueba + token permanente (System User) + App Secret
- [ ] Calendario del dentista definido (cuenta y calendario a compartir con la SA)
- [ ] Pendientes del requerimiento §9 confirmados

### Fase 1 – Agente (rama `fase-1-agente`)
- [ ] Spec `.agents-cli-spec.md` aprobada
- [ ] Scaffold con agents-cli (`agent/`, ADK Python, target Agent Runtime)
- [ ] SA del agente + calendario compartido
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
