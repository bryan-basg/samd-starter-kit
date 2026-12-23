---
name: ola-auditoria
description: Invocar ANTES de lanzar una ola de auditoría con agentes (buscar defectos en una capa), y ANTES de fichar lo que traigan. El riesgo no es el consumo ni la cohesión, es que el hallazgo sea FALSO, ya esté arreglado, o traiga un arreglo peor que el defecto. Trae el brief obligatorio y la clasificación en cubos (🔴/🟡/🧊).
---

# ola-auditoria — agentes que BUSCAN defectos

El riesgo es **la calidad del hallazgo**. A quien le pedís que encuentre, encontrar es cómo justifica el viaje: si no aparece nada, baja el umbral. **Una ola se juzga por cuántos hallazgos sobreviven a la refutación, no por cuántos trae.**

> Se usa junto con `/tandas-agentes` (consumo y cohesión). El razonamiento de cada trampa: [reference.md](reference.md).

## Las 5 trampas

1. **La ficha ya estaba arreglada.**
2. **La premisa del brief es falsa**, a veces escrita por vos, y el agente la obedece.
3. **El arreglo pedido es PEOR que el defecto** ⇒ etiqueta **⛔ NO HACER**.
4. **Un test verde AFIRMA el defecto como contrato.**
5. **La excusa heredada** («irreducible», «desproporcionado») sobrevive porque nadie la remidió.

## Antes de lanzar

1. **Recontá el inventario con UNA implementación**: lo comparable es el **DELTA**, no el número de otra sesión.
2. **Derivá la lista del CÓDIGO o del DISCO, nunca a mano.**
3. **Verificá vos lo barato**: «¿existe X?» se lee, no se delega.
4. **Decile a {{OWNER}} cuántos agentes y qué costo**: refutar la premisa cuesta el doble que un brief mecánico.

## El brief — 4 cláusulas literales

1. **«REFUTÁ la premisa antes de obedecer.»** Si el diagnóstico es falso, **decilo y pará**.
2. **«No encontrar nada es un resultado válido.»** Prohibido inflar con observaciones de estilo.
3. **«Toda ficha declara su CUBO»**: 🔴 daña a un paciente, expone o pierde datos, impide usar la app · 🟡 WCAG, GDPR, ISO 14971, trazabilidad · 🧊 calidad interna o producto sin decidir, **NO es deuda**. La prioridad (P1/P2/P3) NO dice el cubo. Prueba: *si esto sigue roto un año, ¿alguien sale perjudicado, o solo el código es más feo?*
4. **«Traé EVIDENCIA ejecutable, no prosa»**: `archivo::símbolo`, el comando que lo demuestra y qué verías si estuviera sano. Sin forma de reproducirlo, **no se ficha**.

## Clínico o de seguridad ⇒ REFUTADOR independiente (§7.4, obligatorio)

Lo que dispare un cambio en algoritmo clínico, schema, regla de negocio o flujo de seguridad lo refuta **otro** agente antes de tocar código, con **lentes distintos** (correctitud · seguridad · «¿reproduce?»).

## Al recibir

1. **Abrí el `archivo::símbolo` que citan**; si escribieron, el `git diff` REAL. Nunca el resumen.
2. **Recontá con la misma implementación** y reportá el delta.
3. **Clasificá en cubos ANTES de escribir el índice.**
4. **Un hallazgo que no sobrevivió no se ficha**: se reporta descartado y **por qué**.
5. **Cerrá por `/cierre-bloque`**, aunque la ola «solo mire».

## Cuándo NO

Arreglar deuda verificada → `/tandas-agentes` · elegir mejoras con menú → `/mesa-ingenieros` · un símbolo puntual → `/samd-trace` · diagnóstico sin hipótesis → chat principal.
