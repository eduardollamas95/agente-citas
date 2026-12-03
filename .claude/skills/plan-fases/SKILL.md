---
name: plan-fases
description: Genera un plan de desarrollo por fases y actividades con horas estimadas para un proyecto nuevo o un evolutivo. Úsala antes de escribir código.
---

# Plan por fases

No escribas código hasta que el usuario apruebe el plan.

## Pasos
1. Lee el requerimiento (`docs/requerimiento.md` o lo que indique el usuario). En un proyecto existente, revisa también el código y `docs/plan.md`.
2. Si hay huecos que cambian el alcance o el esfuerzo, haz como máximo 5 preguntas clave y espera las respuestas.
3. Propón **pocas fases**:
   - 1 o 2 fases es lo ideal.
   - 3 o más deben justificarse en una línea cada una.
   - Cada fase termina en un estado funcional y demostrable, donde se puede pausar el proyecto.
4. Divide cada fase en actividades concretas, de 1 a 8 h cada una. Si una actividad pasa de 8 h, divídela.
5. Aplica una contingencia del **20 %** por fase, salvo que el usuario indique otro porcentaje.
6. Escribe el plan:
   - Proyecto nuevo: `docs/plan.md`.
   - Evolutivo: `docs/planes/AAAA-MM-<nombre>.md`.
7. Muestra al usuario solo la tabla resumen y pide su aprobación.

## Plantilla
```markdown
# Plan: <proyecto o evolutivo>
Fecha: AAAA-MM-DD · Estado: Borrador | Aprobado

## Resumen
| Fase | Objetivo | Horas est. | Contingencia | Total |
|---|---|---|---|---|
| F1 | ... | 0 | 20 % | 0 |
| **Total** | | | | **0** |

## F1 – <nombre>
**Objetivo:** ...
**Rama:** `fase/1-<nombre>`
**Justificación:** (solo si hay 3 o más fases)

| ID | Actividad | Horas | Estado |
|---|---|---|---|
| F1.A1 | ... | 0 | ⬜ |

**Criterio de listo:** ...

## Supuestos y fuera de alcance
- ...
```

Estados de una actividad: ⬜ pendiente · 🔄 en curso · ✅ hecha · ⛔ bloqueada.

## Estilo
Texto breve y concreto, sin explicaciones largas. Las horas son para cotizar a clientes: deben ser realistas y defendibles.
