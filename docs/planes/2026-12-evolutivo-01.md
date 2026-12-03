# Plan: Evolutivo 01 – Reprogramar/cancelar y recordatorio 48 h
Fecha: 2026-12-03 · Estado: Aprobado
Requerimiento: `docs/requerimientos/2026-12-evolutivo-01.md`

## Resumen
| Fase | Objetivo | Horas est. | Contingencia | Total |
|---|---|---|---|---|
| F1 | Paciente consulta, reprograma y cancela por WhatsApp | 18 | 20 % | 21.6 |
| F2 | Recordatorio 48 h con Confirmo / Cancelar | 20 | 20 % | 24 |
| **Total** | | **38** | | **45.6** |

## F1 – Reprogramar y cancelar
**Objetivo:** el paciente ve solo sus citas futuras y las reprograma o cancela desde WhatsApp.
**Rama:** `fase/1-reprogramar-cancelar`

| ID | Actividad | Horas | Estado |
|---|---|---|---|
| F1.A1 | Calendar: listar citas futuras por teléfono (`extendedProperties` + `Tel:` en descripción), mover y eliminar eventos; normalización de teléfono a E.164 (521→52) + tests | 3 | ✅ |
| F1.A2 | Tools `get_my_appointments`, `reschedule_appointment` (mismas reglas, ignora el propio evento al validar empalmes) y `cancel_appointment`; validación de propiedad por teléfono + tests | 5 | ✅ |
| F1.A3 | Instrucción del agente: flujos de reprogramar y cancelar (confirmar antes de cancelar, ofrecer reprogramar) | 2 | ✅ |
| F1.A4 | Smoke local mínimo (1–2 `agents-cli run`), deploy del agente (con aprobación) y prueba E2E por WhatsApp (usuario) | 2 | ✅ |
| F1.A5 | Backlog: `monitoring.metricWriter` a `agente-citas-sa`, revisar exportación de trazas, logs por etapa en gateway; quitar métricas gestionadas de `eval_config.yaml` (pendiente: verificar trazas en Cloud Trace) | 3 | 🔄 |
| F1.A6 | Warm-up: inicializar el agente (sesiones, modelo, Calendar) al arrancar la instancia, no en el 1.er mensaje; se despliega con F1.A4 | 3 | ✅ |

**Estado:** ✅ cerrada 2026-12-03 (v1.1.0 desplegada; E2E del usuario OK).

**Criterio de listo:** por WhatsApp se reprograma y cancela una cita y se refleja en Calendar; un número no ve ni modifica citas de otro; tests unitarios en verde.

## F2 – Recordatorio 48 h
**Objetivo:** cada cita con teléfono válido recibe un único recordatorio 48 h antes y el paciente responde con botones.
**Rama:** `fase/2-recordatorio`

| ID | Actividad | Horas | Estado |
|---|---|---|---|
| F2.A1 | Plantilla Meta (utilidad, `es_MX`, variables nombre/fecha/hora, botones Confirmo/Cancelar): guía y envío a aprobación (usuario) | 2 | ⬜ |
| F2.A2 | Acceso a Calendar desde el gateway (impersonando `agente-citas-sa`) + cliente Calendar mínimo | 3 | ⬜ |
| F2.A3 | Lógica del job: citas en las próximas 48 h, teléfono válido, sin `reminder_sent`, agendadas con ≥ 48 h; envío de plantilla con payload `event_id`; marca idempotente + tests | 5 | ⬜ |
| F2.A4 | Endpoint `/jobs/reminders` con validación OIDC (audiencia + SA del Scheduler) + tests | 2 | ⬜ |
| F2.A5 | Respuestas de botón en el webhook: validar payload vs remitente; Confirmo → `status=confirmed` + color verde + respuesta; Cancelar → flujo de cancelación del agente + tests | 4 | ⬜ |
| F2.A6 | Infra (con aprobación): SA del Scheduler, job Cloud Scheduler cada hora con OIDC, deploy del gateway | 2 | ⬜ |
| F2.A7 | Prueba E2E: cita de prueba a ~49 h, ejecución del job, Confirmo y Cancelar (usuario) | 2 | ⬜ |

**Criterio de listo:** criterios de aceptación §7 del requerimiento cumplidos; los bloqueos y las citas sin teléfono no reciben recordatorio; segunda corrida del job no reenvía.

## Supuestos y fuera de alcance
- Sin evaluaciones automatizadas (LLM-judge); solo tests unitarios y pruebas manuales por WhatsApp.
- Configuración actual: min instances 0, número de prueba de Meta y datos ficticios.
- Las citas futuras se buscan en una ventana de 30 días (igual que la anticipación máxima para agendar).
- El tiempo de aprobación de la plantilla depende de Meta y no se incluye en las horas.
- Cloud Scheduler es un recurso nuevo (costo ≈ 0: 3 jobs gratis por cuenta al mes); se crea solo con aprobación.
- Fuera de alcance: lo indicado en §2 y §8 del requerimiento; caché de sesión y dedupe en Firestore (backlog).
