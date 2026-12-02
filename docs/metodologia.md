# Metodología de desarrollo

## 1. Estructura del proyecto (monorepo)

```
agente-citas/
├── CLAUDE.md                  # Contexto para retomar sesiones (leer primero)
├── README.md
├── docs/
│   ├── requerimiento.md       # Requerimiento original
│   ├── metodologia.md         # Este documento
│   ├── bitacora.md            # Avance por fase/sesión (fuente de verdad del estado)
│   └── meta-whatsapp-setup.md # Pasos para credenciales de prueba en Meta
├── agent/                     # Fase 1 – proyecto agents-cli (ADK Python) → Agent Runtime
│   ├── .agents-cli-spec.md    # Spec del agente (aprobada antes de codificar)
│   ├── app/                   # agent.py, tools.py (Calendar), prompts
│   └── tests/ + evals/
└── gateway/                   # Fase 2 – webhook WhatsApp (FastAPI) → Cloud Run
    ├── main.py, Dockerfile
    └── tests/
```

`agent/` y `gateway/` son independientes (cada uno con su `pyproject.toml`, se despliegan por separado).

## 2. Fases

| Fase | Entregable | Hecho cuando |
|---|---|---|
| **0. Bases** | Repo, docs, bitácora, APIs GCP, credenciales Meta de prueba | Ramas creadas, APIs activas, IDs de Meta obtenidos |
| **1. Agente** | Agente ADK + tools Calendar, evaluado y desplegado en Agent Runtime | `agents-cli run` agenda una cita real en Calendar; evals pasan; agente responde en Agent Runtime |
| **2. Gateway WhatsApp** | Cloud Run con webhook, firma, dedupe, Secret Manager | Criterios de aceptación §8 del requerimiento cumplidos desde WhatsApp |

**Justificación (2 fases de desarrollo):**
- **Fase 1** concentra todo el riesgo funcional (reglas de negocio, disponibilidad, Calendar) y se prueba sin WhatsApp vía `agents-cli run`/playground.
- **Fase 2** es integración pura; depende de credenciales Meta y del agente desplegado. El trámite de Meta (Fase 0) corre en paralelo a la Fase 1.
- Seguridad fases 2 y 3 del requerimiento quedan como evolutivo (fuera del demo).

## 3. Ramas (Git)

```
main      ← solo lo desplegado en GCP (dev)
develop   ← integración
fase-1-agente, fase-2-gateway, fase-2-latencia  ← trabajo de cada fase/mejora (desde develop)
```

- Trabajo en la rama de la fase → merge `--no-ff` a `develop` al cerrar la fase → merge a `main` justo antes de desplegar.
- Commits pequeños con prefijo: `feat:`, `fix:`, `docs:`, `test:`, `chore:`.
- Cambios de docs/bitácora pueden ir directo en la rama activa.

## 4. Bitácora y continuidad entre sesiones

- `docs/bitacora.md` = estado actual + entradas por sesión (qué se hizo, siguiente paso, bloqueos).
- **Al iniciar sesión:** leer `CLAUDE.md` → `docs/bitacora.md` (sección *Estado actual*).
- **Al cerrar sesión:** agregar entrada y actualizar *Estado actual* + *Siguiente paso*; commit.

## 5. Definición de "terminado" por fase
1. Tests unitarios de tools/gateway pasan.
2. (Fase 1) Evals del agente cumplen el umbral acordado.
3. Bitácora actualizada y rama integrada a `develop`.
4. Despliegue solo con aprobación explícita.

## 6. Control de costos
Ver `CLAUDE.md` → *Control de costos GCP*: evals con LLM-judge solo con aprobación (1–2 casos), recursos en min 0 salvo pruebas acordadas.
