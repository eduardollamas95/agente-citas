# Requerimiento: Agente de citas dentales por WhatsApp (Demo)

## 1. Objetivo
Agente conversacional en WhatsApp que permita a pacientes **agendar** citas con **un solo dentista**, usando Google Calendar (Workspace) como agenda.

## 2. Alcance del demo
| Incluye | Fuera de alcance (evolutivo) |
|---|---|
| Agendar cita | Cancelar / reprogramar |
| Consultar disponibilidad | Recordatorios |
| Un solo dentista y un solo tipo de cita | Varios dentistas o servicios |
| Información básica del consultorio | Pagos, historial clínico |

## 3. Reglas de negocio
- Duración de la cita: **1 hora**.
- Horario para agendar: **09:00 a 17:00** (la última cita empieza a las 17:00).
- Días: lunes a viernes *(supuesto, por confirmar)*.
- Zona horaria: America/Mazatlan *(supuesto, por confirmar)*.
- No se permiten citas empalmadas ni en horas pasadas.
- La disponibilidad se valida contra el calendario **justo antes de crear** el evento.
- Idioma: español.

## 4. Datos del paciente
- Nombre
- Teléfono (se toma del número de WhatsApp)
- Motivo de la cita

Estos datos se guardan en el evento de Calendar (título y descripción, más `extendedProperties`).

## 5. Flujo conversacional
1. El paciente escribe → el agente saluda y ofrece agendar.
2. El agente pide la fecha deseada y muestra los horarios disponibles.
3. El paciente elige un horario.
4. El agente pide el nombre y el motivo.
5. El agente confirma el resumen → el paciente acepta.
6. Se crea el evento en Calendar → el agente envía la confirmación.

## 6. Arquitectura
```
WhatsApp Cloud API (Meta)
   → Cloud Run "WA Gateway" (webhook)
   → Agent Engine / Agent Runtime (1 agente ADK 2.0, Gemini)
   → Google Calendar API (Workspace)
   ← respuesta vía Graph API
```
- **ADK 2.0**: un solo `Agent` con tools; no requiere `Workflow`.
- **Tools**: `get_availability`, `book_appointment`, `clinic_info`.
- **Sessions**: sesiones administradas de Agent Engine (`user_id` = teléfono).
- **Gateway**: valida el webhook, responde 200 de inmediato, invoca al agente y responde por WhatsApp.
- **Secret Manager**: token de WhatsApp, app secret y verify token.
- **Calendar**: calendario del dentista compartido con una cuenta de servicio.
- **Observabilidad**: Cloud Logging.

## 7. Seguridad (gradual, no bloqueante para el demo)
- **Fase 1 (demo)**: validar la firma `X-Hub-Signature-256`, guardar secretos en Secret Manager, usar una cuenta de servicio con mínimo privilegio y deduplicar por `message.id`.
- **Fase 2**: límite de mensajes por número, guardrails contra prompt injection (callbacks de ADK), validación estricta de los parámetros de las tools y filtrado de PII en los logs.
- **Fase 3**: Model Armor, VPC-SC, auditoría.

## 8. Criterios de aceptación
- Un paciente puede agendar una cita de punta a punta por WhatsApp.
- La cita aparece en el Calendar del dentista con nombre, teléfono y motivo.
- No se ofrecen ni se crean horarios ocupados, fuera de horario o en el pasado.
- El agente mantiene el contexto durante la conversación.

## 9. Pendientes por confirmar
- Días hábiles y días festivos.
- Zona horaria definitiva.
- Anticipación mínima y máxima para agendar.
- Datos del consultorio (nombre, dirección, teléfono).
