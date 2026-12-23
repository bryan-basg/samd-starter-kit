---
name: tandas-agentes
description: Orquesta 2 o más subagentes sin que diverjan (contrato compartido, git diff real, agente correctivo) y reparte un trabajo grande en TANDAS de máximo 12, con presupuesto antes de lanzar y OK del dueño entre tanda y tanda. Usala antes de lanzar 2 o más agentes en paralelo, cuando sospechás que sus cambios divergieron, cuando el trabajo no cabe en una tanda o vas a encadenar otra.
---

# tandas-agentes — repartir sin divergir y sin quemar la cuota

Dos riesgos: que los cambios **no encajen entre sí** (§Cohesión) y el **consumo**. Si la cuota se agota a mitad de una tanda, los agentes mueren **con el trabajo escrito y sin verificar**: parece hecho y no lo está.

**Cuándo NO**: 1-2 archivos, diagnóstico abierto, o algo rápido y barato. Con 2 o 3 agentes, alcanza con §Cohesión.

## Cohesión — obligatoria con 2+ agentes en paralelo

El riesgo con varios agentes no es la calidad de cada uno sino que **sus cambios no encajen**: recibís resúmenes de *lo que intentaron*, no del *diff real*. Vale también para una sola tanda de 2 o 3 agentes.

1. **Leé vos el brief y el contexto**: delegás la ejecución, no el entendimiento.
2. **Escribí el contrato compartido en el chat** (campos, tipos, paths, defaults y validaciones EXACTOS) y esperá el OK del dueño.
3. **Citá el contrato literal en cada brief.** Una tarea chica y única por agente; nadie infiere un tipo «del contexto».
4. **Tras cada agente, leé el `git diff` REAL**, no el resumen, contra el contrato.
5. **Si hay drift, UN agente correctivo**; no relances a todos.
6. **`samd-audit-trace` propone la trazabilidad** y la escribe `docs-dhf`; los agentes de código no la tocan.
7. **Cerrá con números**: tests, cobertura, archivos tocados.

**Un patrón nuevo no previsto**: pará y consultá al dueño. **Serializá, no paralelices**, si el contrato es complejo o cambiante, hay tipos generados (p. ej. OpenAPI) o un símbolo cruza 3 o más capas.

## Las 2 reglas duras

1. **Máximo 12 agentes por tanda**, contando los que trabajan Y los que verifican: 12 ítems con 2 revisores cada uno son **36**, no 12.
2. **Entre tanda y tanda, PARÁS y PREGUNTÁS.** «Vamos con todo» autoriza el PLAN, no el GASTO. **Única excepción**: una noche con OK escrito y tope de gasto (`/trabajo-nocturno`).

## Presupuesto, ANTES de lanzar

Órdenes de magnitud de un proyecto real; recalibralos con tus corridas:

| Tipo de brief | Por agente | Tanda de 12 |
| --- | --- | --- |
| **Mecánico** (refactor guiado, killers, patrón conocido) | ~95 k tokens | ~1,1 M |
| **Investigativo** (verificar la premisa antes de obedecer) | **~200 k** | **~2,4 M** |

El investigativo cuesta el doble y vale la pena: caza premisas falsas, también las tuyas. Decile al dueño *«esta tanda son N agentes ≈ X millones de tokens»*; si harán falta más de 2 tandas, **antes de la primera**. Gasto real: `python3 .claude/skills/trabajo-nocturno/scripts/gasto.py`.

## Los pasos

1. **Listá las unidades**, agrupadas **por archivo**, nunca por hallazgo: dos agentes sobre el mismo archivo se pisan.
2. **Partí en tandas de ≤12 por rendimiento**: lo barato y seguro primero, lo delicado al final.
3. **Presentá el plan con su costo y esperá el OK.**
4. **Lanzá UNA tanda.**
5. **Verificá vos** el `git diff` REAL, con una medida objetiva, type-check, tests del módulo y `git status` (temporales y huérfanos).
6. **Reportá y PREGUNTÁ**: qué se hizo, **cuántos tokens costó**, qué hallaron los revisores y **qué falta**.

## Si una tanda muere a mitad

* **No asumas que quedó roto ni bien**: medí (lint, type-check, tests de lo tocado).
* **Buscá huérfanos**: cada archivo nuevo necesita un importador REAL. Y temporales: `git status --short | grep "^??"`.
* **Los revisores que no corrieron son deuda**: a `TECHNICAL_DEBT_SUMMARY.md`. Tests verdes ≠ revisión adversarial.

## Contrato de la tanda (8 cláusulas) — LITERAL en cada brief

1. **No cambies un aviso de lint por un TEST ROJO.** Prohibido subir el límite de un ratchet para que pase tu cambio.
2. **Archivo nuevo ⇒ añadilo a la config del medidor de mutación**, que lista archivos a mano: si no, el score queda igual midiendo menos.
3. **Corré los tests del DIRECTORIO**, no los del archivo: el guardián que se rompe suele estar al lado.
4. **Sin código huérfano ni temporales.**
5. **Hay guardianes que leen TEXTO, no conducta**: un cambio idéntico al ejecutarse puede romperlos. Mirá si el diff cambió la FORMA que alguien vigila.
6. **Los killers de los módulos críticos son un CONTRATO** (regla dura 5 de orquestación): tocar el literal obliga a tocar su killer. **Prohibido aflojarlo para que pase un refactor.**
7. **Nada de esperas encadenadas ni procesos sueltos**: cada comando, **menos de 3 min** (`timeout 170`), **y los de un mismo turno, menos de 4 min entre todos**. Sabotajes de a uno o dos por turno, en primer plano y solo con las pruebas que pueden matarlos; nada de segundo plano, `sleep`, `until` ni `tail --pid`. **Prohibido matar procesos por nombre** (`pkill`, `killall`): solo por el PID que lanzaste.
8. **Un test rojo NO deshace un cambio aprobado** (`.claude/rules/testing.md`): si defiende la conducta VIEJA que {{OWNER}} cambió a propósito, se actualiza el test; si atrapó un defecto, se arregla el cambio; si no está claro, se anota sin tocar nada.

**Por qué la 7**: un agente que pasa más de 5 min sin turno pierde la caché y paga de nuevo todo su contexto. Por eso el kit trae `"subagentPromptCacheTtl": "1h"` en `.claude/settings.json`; escribir esa caché cuesta más, así que solo compensa si los agentes esperan, y Claude Code la ignora en *overage*.

## Verificación adversarial: lentes distintos

* **Equivalencia lógica**: ternario invertido · `if (x)` convertido en `x !== null` (difieren en `0`, `""`, `[]`) · `??` por `||` · caso del switch perdido · dependencias de hooks alteradas.
* **Seguridad clínica**: *¿puede una persona en crisis ver u oír algo distinto? ¿puede un profesional leer un riesgo equivocado?*
* **Contratos y guardianes**: *¿alguien aflojó un killer, rompió un ratchet o dejó ciego un medidor?*

En zona crítica **basta que UN lente diga «rompe»** para bloquear: no se vota por mayoría.
