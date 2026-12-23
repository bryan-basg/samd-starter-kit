---
description: Orquesta 2 o más subagentes sin que diverjan (contrato compartido, git diff real) y reparte un trabajo grande en TANDAS de máximo 12, con presupuesto y OK del dueño entre tanda y tanda.
argument-hint: <el trabajo a repartir, p.ej. "los 43 avisos de lint">
---

Vas a repartir un trabajo grande entre subagentes en el proyecto {{PROJECT_NAME}}. Hay dos riesgos: que los cambios **no encajen entre sí** y el **CONSUMO**. Una tanda encadenada tras otra sin preguntar quema la cuota de {{OWNER}} en una tarde, y el modo de fallo real no es "sale caro": es que el límite se agote a mitad de una tanda y los agentes mueran **con el trabajo escrito y sin verificar**.

## Cohesión — obligatoria con 2+ agentes

Contrato compartido literal (campos, tipos, paths, defaults) con OK antes de lanzar, y citado en cada brief · `git diff` REAL tras cada agente · ante drift, UN agente correctivo · serializá si el contrato cambia, hay tipos generados o un símbolo cruza 3+ capas. Los 7 pasos: skill, §Cohesión.

## Las 2 reglas duras

1. **Máximo 12 agentes por tanda** (regla B del estilo «Orquestador SaMD» §2, `.claude/output-styles/orquestador.md`), contando **todos**: los que trabajan Y los que verifican. Un pipeline de 12 ítems con 2 revisores cada uno son **36 agentes**, no 12.
2. **Entre tanda y tanda, PARÁS y PREGUNTÁS.** Nunca encadenes la siguiente por tu cuenta, aunque el plan la contemple. **"Vamos con todo" autoriza el PLAN, no el GASTO de cada tanda** — igual que no autoriza procesos pesados implícitos (regla dura 2 de orquestación). **Única excepción**: una noche con OK escrito de encadenar y tope de gasto (`/trabajo-nocturno`), solo esa noche y hasta ese tope.

## Presupuesto — decilo ANTES de lanzar

Órdenes de magnitud medidos en un proyecto SaMD real (recalibralos con tus corridas; lo que se porta es la relación):

| Tipo de brief | Por agente | Tanda de 12 |
| --- | --- | --- |
| **Mecánico** (refactor guiado, killers, patrón conocido) | ~95 k tokens | ~1,1 M |
| **Investigativo** (verificar la premisa antes de obedecer) | **~200 k tokens** | **~2,4 M** |

El investigativo cuesta el doble y **lo vale**: en la tanda que fijó ese número, cuatro agentes corrigieron la premisa, dos de ellas erróneas del propio orquestador. Si el trabajo total pide más de 2 tandas, decilo **antes de la primera**.

## Los pasos

1. **Listá el trabajo total** en unidades independientes. Agrupá **por archivo**, nunca por hallazgo: dos agentes sobre el mismo archivo se pisan.
2. **Partí en tandas de ≤12**, ordenadas por rendimiento: lo barato y de bajo riesgo primero, lo delicado al final.
3. **Presentá el plan con el costo estimado y esperá OK.**
4. **Lanzá UNA tanda.** Nunca dos a la vez (comparten máquina; puede haber otras ventanas abiertas — estilo «Orquestador SaMD» §3).
5. **Verificá vos el `git diff` REAL**, no el summary: medida objetiva, type-check, tests del módulo y `git status` por temporales y huérfanos.
6. **Reportá y PREGUNTÁ**: qué se hizo, cuántos tokens costó, qué encontraron los revisores y qué falta.

## Si una tanda muere a mitad

No asumas que quedó ni bien ni roto: **medí**. Buscá **huérfanos** (archivo nuevo que nadie importa — el modo de fallo del ENCHUFE de `CLAUDE.md`), **temporales** (`git status --short | grep "^??"`), y anotá como deuda los **revisores que no llegaron a correr**: tests verdes ≠ revisión adversarial.

## Contrato de la tanda (literal en cada brief)

1. **No cambies un aviso de lint por un test rojo.** Prohibido subir el límite de un ratchet.
2. **Archivo nuevo ⇒ añadilo a la config del medidor de mutación**, o el score queda igual midiendo menos superficie.
3. **Corré los tests del DIRECTORIO**, no los del archivo.
4. **Sin huérfanos ni temporales.**
5. **Hay guardianes que leen TEXTO, no conducta** — el sabotaje de comportamiento es ciego ante ellos.
6. **Los killers de los módulos críticos son un CONTRATO**: tocar el literal obliga a tocar su killer en el mismo cambio.
7. **Nada de esperas encadenadas ni procesos sueltos**: cada comando, **menos de 3 min** (`timeout 170`) **y todos los comandos de un mismo turno, menos de 4 min entre todos** — el tope por comando solo no sirve: se burla encadenando esperas. Los sabotajes van de a uno o dos por turno, en primer plano y con solo las pruebas que pueden matarlos; nada de segundo plano, `sleep`, `until` ni `tail --pid`. **Prohibido matar procesos por nombre** (`pkill`, `killall`): solo por el PID que vos lanzaste — matar por nombre se lleva puestos los procesos de otras ventanas y agentes.
8. **Un test rojo NO deshace un cambio aprobado**: si defiende la conducta vieja que {{OWNER}} cambió a propósito, se actualiza el test; si atrapó un defecto, se arregla el cambio; si no está claro, se anota sin tocar nada.

Verificación adversarial con **lentes distintos** (equivalencia lógica · seguridad clínica · contratos y guardianes). En zona crítica, **basta que UN lente diga "rompe"** para bloquear.

Procedimiento completo y contexto: skill `/tandas-agentes`.
