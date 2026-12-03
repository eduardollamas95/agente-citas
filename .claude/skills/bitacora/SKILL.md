---
name: bitacora
description: Lleva la bitácora del proyecto en docs/bitacora.md para retomar el trabajo entre sesiones o que otra persona lo continúe. Úsala al iniciar o cerrar una sesión.
---

# Bitácora

La bitácora debe permitir que tú, el usuario u otra persona retomen el proyecto sin más contexto que el repositorio.

## Al iniciar una sesión
1. Lee `docs/plan.md` (y `docs/planes/` si existe) y `docs/bitacora.md`.
2. Revisa la rama actual y ejecuta `git status`.
3. Resume en no más de 5 líneas: fase actual, última actividad hecha, pendientes o bloqueos, y la siguiente actividad propuesta.
4. Espera la confirmación del usuario antes de continuar.

## Durante la sesión
- Actualiza en el plan el estado de cada actividad (⬜ 🔄 ✅ ⛔) conforme avanza.
- No registres horas reales; las lleva el usuario.

## Al cerrar una sesión (o cuando el usuario lo pida)
Agrega una entrada **al inicio** de `docs/bitacora.md`:

```markdown
## AAAA-MM-DD – F<N> <nombre de fase>
**Rama:** fase/N-<nombre>
**Hecho:** F1.A1, F1.A2 (breve)
**Decisiones:** ...
**Bloqueos / pendientes:** ...
**Siguiente paso:** F1.A3 – ...
```

Haz commit de la bitácora y del plan juntos, con el mensaje `docs: actualiza bitácora`.

## Si no existe
Crea `docs/bitacora.md` con el título `# Bitácora – <proyecto>` y la primera entrada.

## Estilo
Entradas cortas y concretas, sin narrar el proceso.
