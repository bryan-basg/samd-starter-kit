---
description: Responder con evidencia científica u oficial y reciente — agentes `investigador-evidencia` por frente, refutador independiente, clasificación de fuentes y referencias APA 7 desde el DOI.
argument-hint: '<pregunta concreta, ej. "adherencia a apps de registro de glucosa en adultos">'
---

Vas a responder una pregunta de {{PROJECT_NAME}} con **evidencia que se pueda creer**: el riesgo es citar un dato falso, viejo o mal aplicado.

1. Partí la pregunta en frentes; un agente `investigador-evidencia` por frente (presupuesto dicho antes, `/tandas-agentes`).
2. Guardá completo cada informe apenas llega con `scripts/guardar_informes.py` (los registros de los subagentes no son un lugar para guardar evidencia).
3. `scripts/clasificar_fuentes.py <informe>` y **refutación obligatoria** por un segundo investigador: se sostiene · corregir · cae. Sin refutación no se cita.
4. Referencias APA 7 con `scripts/apa.py` desde el DOI oficial, nunca a mano.
5. Lo que el informe proponga como problema del producto se verifica en el código antes de fichar; las fichas las escribe `docs-dhf`.

Procedimiento completo: skill `/investigar` (scripts en `.claude/skills/investigar/scripts/`).
