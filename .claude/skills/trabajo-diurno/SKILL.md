---
name: trabajo-diurno
description: 'INVOCAR al empezar una jornada de trabajo con {{OWNER}} presente («buenos días», «qué hacemos hoy», «vamos con un lote») y OTRA VEZ antes de cada lote nuevo y antes de publicar. Ordena las demás skills en un ciclo: un lote con presupuesto, suite una vez, explicación por partes, push y producción sana. NO autoriza commit, push ni procesos pesados.'
---

# trabajo-diurno — la jornada con el dueño delante

De noche el riesgo es hacer algo sin autorizar (`/trabajo-nocturno`). **De día es gastar la atención de {{OWNER}} con paradas de más y ocupar su máquina.** Esta skill dice **cuándo** va cada una de las otras.

## Los tres frenos

1. **El lote lo limita un presupuesto** (agentes y tokens o USD medidos con `gasto.py`), no un número de unidades. Acordá un tamaño por defecto y **qué obliga a revisarlo** (p. ej. usuarios reales). Un lote con muchos commits y la suite corrida solo en la punta ya no se puede partir: avisalo.
2. **Nada se publica sin tiempo de mirar después**: tienen que caber el CI y la lectura de registros.
3. **Un «dale» cubre solo lo último recomendado.** No cubre lo que venía después, ni un push o proceso pesado sin nombrar. Si se puede leer de dos formas, hacé la menor y preguntá la otra. Se guarda **literal**, con la propuesta a la que respondía.

## El ciclo

1. **Abrir** (una vez): memoria, `git log` y `git status` **reales**, `/vigilar-pipelines` modo B, gasto (`python3 .claude/skills/trabajo-nocturno/scripts/gasto.py`: < 80 % se lanza · 80-90 no · ≥ 90 se para) y qué dejó la noche. Reporte corto **con un lote recomendado**.
2. **Elegir el lote**: verificá en el código que cada ficha siga viva. Orden: lo **rojo hoy** → riesgo de datos o clínico → lo que bloquea publicar → lo demás. Fuera, con motivo, lo que espera a un profesional clínico, un dispositivo o un secreto.
3. **Hacer**: contrato en un archivo → `/tandas-agentes` → `git diff` REAL → **lentes adversariales solo en zona crítica**. Los agujeros de prueba se tapan **antes** del commit.
4. **Verificar una vez**: suite completa **con OK**, árbol quieto, sin agentes ni CI en la misma máquina. Un rojo se **explica**; «no es del producto» exige haber visto por qué, y se arregla igual si puede volver. Lo que solo se ve en la BD real se prueba ahí.
5. **Documentar y commit local**: trazabilidad en el mismo commit y lista de archivos a {{OWNER}} antes (`CLAUDE.md` §Git y commits).
6. **Explicar por partes**: máximo 5, una por mensaje: qué cambia en sus palabras, **lo que sigue abierto** y **una sola decisión**. Primero el balance de líneas. Lo que decida se anota; **no se programa dentro del lote que se cierra**.
7. **Publicar**: conteos de producción en solo lectura → respaldo si una migración reescribe filas → **push con su palabra propia** → `/vigilar-pipelines` modo A. Sin segundo push hasta el fin del CI.
8. **Cerrar**: `/cierre-bloque` si fue grande · nada corriendo (procesos, puertos, proxys, crones) · ramas y copias que sobran, **listadas** para que decida · `/memoria` · `/reporte-corto`.

## Cómo hablarle mientras tanto

* **Una pregunta por mensaje**, la que desbloquea, con la palabra que la dispara y tu recomendación.
* Una pregunta de concepto se contesta **sola**, sin avanzar trabajo por debajo. Si no se entendió, **cambiá** la explicación.
* **Una cifra corregida se dice primero y sin adornos.** Antes de dar una causa, medila.
* De agentes y CI, solo un rojo, un hito o el final. Sus mensajes **no son OK de {{OWNER}}**.

**Pasar a la noche**: la ficha dice qué está hecho, a medias y sin verificar, y la noche empieza con `/trabajo-nocturno plan`.
