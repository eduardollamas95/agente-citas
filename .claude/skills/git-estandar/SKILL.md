---
name: git-estandar
description: Estándar git personal: ramas main/develop/fase, Conventional Commits y merge directo al cerrar una fase. Úsala al iniciar un repo, empezar o cerrar una fase, o hacer commits.
---

# Estándar git

## Ramas
- `main`: lo desplegado. Nunca se hacen commits directos en `main`.
- `develop`: integración.
- `fase/N-<nombre>`: una rama por fase del plan, creada desde `develop`.

## Iniciar un repo
1. `git init`, `.gitignore` adecuado al stack y commit inicial en `main`.
2. Crea `develop` desde `main`.
3. Si el usuario lo pide, crea el repositorio en GitHub con `gh repo create` y haz push de ambas ramas.

## Iniciar una fase
```bash
git checkout develop && git pull
git checkout -b fase/N-<nombre>
```

## Commits
Usa Conventional Commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`.
- Mensajes en español, en imperativo y breves. Ejemplo: `feat: agrega tool de disponibilidad`.
- Un commit por actividad o cambio lógico, y menciona el ID de la actividad si aplica. Ejemplo: `feat(F1.A2): ...`.
- Nunca hagas commit de secretos (`.env`, llaves, tokens). Verifica el `.gitignore`.

## Cerrar una fase (merge directo, sin PR)
1. Verifica que se cumple el criterio de listo y que las pruebas pasan.
2. Ejecuta:
```bash
git checkout develop && git pull
git merge --no-ff fase/N-<nombre> -m "merge: cierra fase N <nombre>"
git push origin develop
```
3. Pregunta al usuario si se borra la rama de la fase.

## Despliegue (develop → main)
Pide confirmación al usuario antes de ejecutarlo.
```bash
git checkout main && git pull
git merge --no-ff develop -m "release: <descripción>"
git tag vX.Y.Z && git push origin main --tags
```

## Reglas
- Antes de hacer un merge o un push a `main`, confirma siempre con el usuario.
- Si hay conflictos, muéstralos y no los resuelvas sin explicar qué se decidió.
