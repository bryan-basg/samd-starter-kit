---
name: mesa-ingenieros
description: Método "Mesa de Ingenieros por Sección" — abrir un cajón por sesión, que los agentes de la capa traigan un menú de mejoras de fondo con evidencia, el dueño del proyecto elige, y lo elegido va en PR aislado con trazabilidad DHF. Úsala cuando el dueño quiera atacar deuda técnica de fondo por capas (no un bug puntual urgente), cuando pida "pensar como varios ingenieros" sobre una sección de la app, o cuando quiera abrir un "cajón" (backend, frontend, seguridad, infraestructura, regulatorio) de forma sistemática con evidencia y elección explícita.
---

# mesa-ingenieros — mejoras de fondo, una sección por sesión

Para que {{OWNER}} pueda «pensar como varios ingenieros» sin ahogarse. Es para **deuda técnica de fondo**, no para un bug urgente. Si hay un plan versionado (p. ej. `ENGINEERING_ROUNDTABLE_EXECUTION_PLAN.md` en `docs/03_software_development_plan/`), leelo primero.

## El método

1. **Abrí UN cajón por sesión**:

   | Cajón | Agentes |
   | --- | --- |
   | backend + datos | `backend`, `db-architect` |
   | lo que vive el usuario | `frontend` |
   | que no se rompa | `security-samd`, `qa-mutation` |
   | la nube | `cloud-ops` |
   | camino a certificarte | `samd-audit-trace`, `docs-dhf` |
   | síntesis entre capas | chat principal |

2. **Generá el menú**: cada agente **lee código real** y trae **4-6 mejoras de FONDO, no parches**, con evidencia `ruta/archivo.py::símbolo`. Tope, costo y parada entre tandas: `/tandas-agentes`. Agrupá por riesgo (verde / candado / rumbo / higiene).
3. **Refutación independiente ANTES de ejecutar lo clínico o de seguridad** (§7.4): algoritmo de riesgo, schema, regla de negocio, flujo de seguridad.
4. **{{OWNER}} elige**, en sus palabras (pequeño/mediano/grande, «me importa romper / no me importa»), con tu recomendación en una frase.
5. **Ejecutá lo elegido en un PR aislado**: código, tests con números y trazabilidad (la propone `samd-audit-trace`, la escribe `docs-dhf`). Push y deploy los decide {{OWNER}}.

## Reglas

- Con 2+ agentes: `/tandas-agentes` §Cohesión (contrato literal, `git diff` REAL).
- **Al juntar varios cajones, la suite COMPLETA** (con OK): las pasadas sueltas no ven lo que se rompe entre ellos.
- Tocar un literal con killer obliga a tocar el killer en el mismo PR.

## Cierre del cajón

Anotá en el plan lo ejecutado, diferido y rechazado, con su razón («la premisa era falsa» es un cierre válido). Corré `bash scripts/audit_project_state.sh`. Reportá qué se hizo, números de tests, qué quedó pendiente y qué falta subir.
