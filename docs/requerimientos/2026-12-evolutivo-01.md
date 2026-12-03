# Requerimiento – Evolutivo 01: Reprogramar/cancelar y recordatorio de cita

## 1. Objetivo
Reducir las inasistencias y la carga del consultorio:
- El paciente puede **reprogramar o cancelar** su cita por WhatsApp.
- El sistema envía un **recordatorio 48 h antes**, con opción de confirmar o cancelar.

## 2. Alcance
| Incluye | Fuera de alcance |
|---|---|
| Consultar las citas futuras propias | Segundo recordatorio a 24 h |
| Reprogramar una cita | Aviso al dentista (citas sin confirmar o sin teléfono) |
| Cancelar una cita | Lista de espera |
| Recordatorio único 48 h antes con Confirmo / Cancelar | Calendario separado para bloqueos |

## 3. Reprogramar / cancelar
- El paciente se identifica por su número de WhatsApp.
- El agente muestra solo las **citas futuras de ese número**.
- **Reprogramar**: aplica las mismas reglas que para agendar (1 h, de 09:00 a 17:00, sin empalmes). El evento se mueve; no se crea uno nuevo.
- **Cancelar**: el agente pide confirmación, elimina el evento y ofrece reprogramar.
- No hay restricción de anticipación para cancelar *(supuesto)*.

## 4. Recordatorio 48 h
**Selección de citas**
- Se usa el mismo calendario de siempre. Los bloqueos del dentista conviven en él.
- Una cita recibe recordatorio solo si tiene un **teléfono válido**:
  - Citas del agente: el teléfono está en `extendedProperties.private.phone`.
  - Citas creadas a mano: el teléfono va en la descripción con el formato `Tel: 669 123 4567` y se normaliza a E.164 (+52 por defecto).
- Si no tiene un teléfono válido, no se envía nada. Esto excluye los bloqueos de forma natural.
- No se envía recordatorio si la cita se agendó con menos de 48 h de anticipación *(supuesto)*.

**Ejecución**
- Cloud Scheduler corre **cada hora** y llama al endpoint `/jobs/reminders` en Cloud Run.
- El job envía el recordatorio a las citas que empiezan dentro de 48 h y no tienen `reminder_sent=true`, y luego marca el evento.

**Mensaje**
- Plantilla de WhatsApp de categoría utilidad, en `es_MX`, aprobada por Meta.
- Variables: nombre, fecha y hora.
- Botones de respuesta rápida: **Confirmo** y **Cancelar**. El payload de cada botón incluye el ID del evento.

**Respuesta del paciente**
- **Confirmo**: el evento se marca con `status=confirmed` y se pinta de color verde, para que el dentista lo vea en su calendario *(supuesto)*.
- **Cancelar**: se sigue el flujo de cancelación de la sección 3.
- **Sin respuesta**: no pasa nada.

## 5. Componentes nuevos o modificados
- **Agente (ADK)**: nuevas tools `get_my_appointments`, `reschedule_appointment` y `cancel_appointment`.
- **Gateway (Cloud Run)**: manejo de las respuestas de botón y nuevo endpoint `/jobs/reminders`.
- **Cloud Scheduler**: job que corre cada hora.
- **Meta**: plantilla del recordatorio.

## 6. Seguridad (mínimo para este evolutivo)
- Un paciente solo puede ver y modificar sus propias citas: se valida que el teléfono del evento coincida con el remitente.
- El payload de un botón se valida contra el teléfono del remitente.
- El endpoint `/jobs/reminders` solo acepta llamadas autenticadas (OIDC de Cloud Scheduler).
- El job es idempotente: nunca envía dos recordatorios por cita.

## 7. Criterios de aceptación
- El paciente reprograma o cancela su cita por WhatsApp y el cambio se refleja en Calendar.
- Un paciente no puede ver ni modificar citas de otro número.
- Una cita con teléfono válido recibe un único recordatorio 48 h antes.
- Los bloqueos y las citas sin teléfono no reciben recordatorio.
- Confirmo marca la cita como confirmada; Cancelar la elimina.

## 8. Ideas para después
- **Políticas configurables por dentista** (horario, duración, anticipación, recordatorios). *Pendiente platicarlo.*
- Segundo recordatorio a 24 h si el paciente no ha confirmado.
- Aviso al dentista sobre citas sin confirmar o sin teléfono.
- Lista de espera para llenar los huecos de citas canceladas.
- Agendar la siguiente sesión de un tratamiento y aviso de limpieza a los 6 meses.
