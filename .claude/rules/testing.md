---
paths:
  - "frontend/src/**/*.test.ts"
  - "frontend/src/**/*.test.tsx"
  - "frontend/src/**/__tests__/**/*.ts"
  - "frontend/src/**/__tests__/**/*.tsx"
  - "frontend/stryker.conf*.json"
  - "frontend/vitest.config.ts"
  - "tests/**/*.py"
  - "**/conftest.py"
  - "pytest.ini"
---

# TESTING (verificación SaMD §5.7)

> Regla de la capa de tests y sus configs; consecuencia de la Regla 0 (Clase {{SAMD_CLASS}}). Agentes dueños: `qa-mutation` (mutación), `e2e-integration` (E2E), `frontend` / `backend` (unidad). Procesos pesados y mutación en paralelo: `.claude/rules/orquestacion.md`.

## Calidad de los tests

* **Tests con aserciones sobre valores, llamadas y efectos**; «renderiza sin crashear» no verifica nada.
* **Un test rojo NO deshace un cambio aprobado por {{OWNER}}.** Antes de tocar nada, decidí qué defiende: **(a)** la conducta vieja que se cambió a propósito: se actualiza el test, citando el OK; **(b)** un defecto real del cambio: se arregla el cambio, sin deshacerlo; **(c)** no está claro: pará y preguntá (un agente lo anota en su informe y no toca nada). Volver a la conducta vieja es decisión de {{OWNER}}. Esto no permite aflojar un killer para que pase un refactor (`orquestacion.md`, regla dura 5).
* **Mocks asíncronos firmes** y aislamiento de estado global en cada test (fixture de reseteo).
* **Si el código usa `hasattr` o duck-typing**, mockeá con una lista explícita de atributos: un mock plano dice que sí a todo y deja mutantes vivos.
* **WebSocket/SSE con un doble propio** sobre el orquestador: un cliente de test síncrono dispara el ciclo de vida de la app y envenena los tests asíncronos siguientes.
* **Imports muertos con el linter**, no a ojo: algunos se usan por efectos secundarios.
* **Un test que falla solo en la suite completa es fuga de estado**, no mala suerte: skill `/diagnostico-state-leak` antes de tocar un fixture global.

## Tests que mienten

* **Los límites de tiempo se miden en CPU** (`time.process_time()`, mínimo de hasta N corridas), no en reloj de pared, que cuenta la espera por la CPU ajena. Si lo que importa es que no haya backtracking catastrófico, medí la **forma del crecimiento**: cuadruplicar la entrada no puede multiplicar el tiempo por más de ~8. Verificalo con sabotaje: ~1 s de CPU en la función, o un patrón exponencial, y tiene que rojear.
* **Una aserción sobre logs depende del nivel heredado**: fijalo (`caplog.set_level`) ANTES de construir el objeto y llamá `caplog.clear()` justo antes de la acción. Verificalo con `--log-level` en INFO, WARNING y DEBUG.
* **Buscá un valor con su contexto** (`"dosis":300`), no la cifra pelada: `300` aparece también en un timestamp o un id.
* **Un sabotaje de regex verde puede ser un sabotaje mal hecho**: `(?!x)` casa casi siempre. Para apagar un patrón usá `(?!)`, y reproducí el sabotaje a mano antes de creer que falta un killer.

## Mutation score

| Alcance | Piso |
| --- | --- |
| Frontend, módulos clínicos/críticos (por archivo) | ≥ 90 % |
| Backend, módulos clínicos críticos | ≥ 80 % |
| Resto (UI general, configuración, sin riesgo clínico directo) | ≥ 75 % |

* **Los módulos críticos se listan explícitamente** (escalas y scoring, red de crisis, cifrado, autenticación y permisos, sync offline, y los datos que la persona ve y no pueden contradecirse): identificá los tuyos y anotalos acá. No pongas el 90 % a todo: cuesta más de lo que protege.
* **En lo crítico el piso se cumple archivo por archivo**: un módulo que promedia 90 % puede esconder un archivo clínico en 60 %. Un mutante irreducible pide un refactor de producción mínimo y justificado, no cerrar por debajo.
* **Modelos declarativos y plomería invisible** (logging, middleware, glue de proveedor) fuera de lo crítico tienen un techo más bajo: se documenta en `TECHNICAL_DEBT_SUMMARY.md` en vez de escribir killers que no verifican nada.
* **Configuración**: ignorá las constantes estáticas y subí el timeout del *dry run* en suites grandes. Excepción: para matar constantes de nivel de módulo, una config acotada que sí las mida.
* **Mientras corre la mutación, no corras tests ni type-checker**: se contaminan.

## Estrategia

Antes de cambiar la suite, consultá `docs/03_software_development_plan/COMPLETE_TESTING_STRATEGY.md` y `docs/03_software_development_plan/TESTING_TOOLS.md`.
