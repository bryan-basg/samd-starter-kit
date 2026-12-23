---
name: ola-mutation
description: Procedimiento completo de una ola de mutation testing (Stryker/mutmut o equivalente) — candidatos, agentes escriben tests, suite verde, OK para correr el motor, leer scores. Úsala cuando el usuario pida atacar mutantes sobrevivientes de un área/archivos concretos, subir el score de mutación de un módulo, organizar una tanda de tests killer antes de correr el motor, o matar un mutante superviviente concreto (recetas en recetas.md).
---

# ola-mutation — mutation testing por área

SaMD Clase {{SAMD_CLASS}} §5.7.4. Se ataca por ÁREAS, no con una corrida completa de horas. Pisos y módulos críticos: `.claude/rules/testing.md`.

## El orden importa

1. **Candidatos** (barato): del reporte base (`mutation.json` o equivalente), los archivos con más `Survived`/`NoCoverage`. Extraé la lista de supervivientes por archivo ANTES de lanzar agentes.
2. **Agentes, uno por archivo**, con su lista de supervivientes, el piso de ese archivo y el contrato de la tanda (`/tandas-agentes`: ≤12 contando verificadores y parada entre tandas). **NUNCA a la vez que el motor de mutación**: congela la lista de tests al arrancar.
3. **Esperá a que TODOS terminen.**
4. **Suite unitaria COMPLETA** (con OK): las fugas de estado solo se ven ahí. Si aparece una, `/diagnostico-state-leak`.
5. **Pedí OK para el motor**, con su duración estimada y el checklist de `.claude/rules/orquestacion.md`, regla dura 4.
6. **Corré el motor acotado a la ola** y leé los scores.

## Config acotada

- Una config temporal por ola (p. ej. `stryker.conf.olaXX.json`) que mute solo esos archivos, sin modo incremental y con su **propio reporte**. Los flags sueltos de la CLI pueden ignorarse o leerse como posicionales: la config es la vía segura.
- **Excluí los tests en rojo por trabajo ajeno sin commitear**: uno solo aborta el dry-run.
- **Backup del reporte global** antes, y restauralo después.
- Usá el script del proyecto (`scripts/run_stryker.sh`, `scripts/run_mutmut.sh`).

## Si el score casi no subió

Los tests nuevos probablemente NO entraron. Compará cuántos archivos y tests dice el log del motor con los que creaste, y volvé a correr si son viejos.

## Trampas

- **Un mutante raro que no muere** (default de `t()`, `useState` inicial, módulo mockeado, constante de módulo): receta con código en [recetas.md](recetas.md).
- **Ampliar un test puede BORRAR cobertura**: compará `NoCoverage` contra la base, no solo el score.

## Reglas duras

- **El piso se cumple por archivo.** Un irreducible pide un refactor de producción mínimo y justificado (inyectar una dependencia con default, extraer una función pura, nombrar una constante), avisando antes. Si tras 2 pasadas sigue por debajo, es deuda explícita (`D-MUT-<archivo>-…`), NO «cerrado».
- **No se tocan tests de una zona off-limits ni de las pantallas del usuario final** sin OK explícito.
- Commit selectivo de los tests killer.
