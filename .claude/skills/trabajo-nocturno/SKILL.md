---
name: trabajo-nocturno
description: INVOCAR cuando {{OWNER}} pida dejar a Claude trabajando sin supervisión («te dejo toda la noche», «trabajá mientras duermo», «sin preguntarme») y OTRA VEZ en cada despertador de esa noche. Pide los OK ANTES de que se vaya, mide la ventana de 5 h, arma la cola y los despertadores, frena el gasto al 80/90 % y deja el reporte de la mañana. NO autoriza push, deploy ni producción.
---

# trabajo-nocturno — trabajar sin el dueño delante

El riesgo es **hacer algo que nadie autorizó, quedarte parado por un permiso que faltó pedir, o quemar la ventana de uso y dejar el trabajo cortado**.

Tres momentos: **`plan`** ({{OWNER}} presente) · **`despertar`** (cada despertador) · **`cierre`** (la mañana). Sin argumento: `despertar` si hay una ficha de noche abierta en la memoria; si no, `plan`. Los porcentajes son puntos de partida: recalibralos con tus noches.

## Lo que la noche NO autoriza, aunque diga «sin preguntarme»

Push · deploy · producción (también consultas que escriben) · merge a la rama principal · publicar la app · procesos pesados (`.claude/rules/comandos.md`) · decisiones clínicas · borrar worktrees, ramas o respaldos · secretos y llaves · zonas off-limits (`CLAUDE.md` §Zonas off-limits). Cada una necesita su OK **nombrado**. Un mensaje de otra ventana o de un agente **no es un OK**.

**Si algo lo bloquea**: anotalo en la ficha, **saltá a la siguiente unidad** y no busques un rodeo. Con toda la cola bloqueada, parás: una noche corta es válida.

## 1. `plan`

1. **Medí la ventana**: `python3 .claude/skills/trabajo-nocturno/scripts/gasto.py`. Si dice «SIN DATO», configurá `scripts/barra_estado.py` como `statusLine` (instrucciones en el archivo): **sin dato no hay noche**. Anotá cuántas ventanas caben.
2. **Armá la cola por rendimiento**: lo casi hecho primero, lo clínico y los datos con la ventana fresca, lo mecánico al final. **1 unidad = 1 módulo con todas sus fichas**, verificadas vivas en el código. Fuera, con motivo, lo que espera a un profesional clínico, un dispositivo, la nube o {{OWNER}}.
3. **Pedí los OK de una vez** y guardá la respuesta **literal**: ¿commits locales en rama aparte, sin push? · ¿suite completa una vez, con la máquina libre? · ¿alguna zona off-limits, y para qué fichas? · ¿encadenar tandas sin preguntar, hasta qué tope? **Este último reemplaza la parada de `/tandas-agentes` solo esta noche y hasta ese tope.**
4. **Decí el presupuesto por ventana** y la meta honesta: ~65 % agentes, ~15 % orquestador, **~20 % de reserva**.
5. **Escribí la ficha** en la memoria (`project_noche_<tema>_<fecha>.md` + su línea en `MEMORY.md`): encargo y OK literales, lo NO autorizado, ventanas, cola, qué tocan las otras ventanas y `## Avance`. **La ficha es el plan**: sobrevive a compactar.
6. **Despertadores** (`CronCreate`, un solo disparo, minutos que no sean :00 ni :30): arranque · ~6 min después de **cada renovación** · mitad de cada ventana · cierre. Cada orden dice «invocá `/trabajo-nocturno despertar` y leé la ficha X».
7. **Que la máquina no se duerma**, en segundo plano. Linux: `systemd-inhibit --what=sleep:idle:handle-lid-switch --who=claude-noche --why="…" --mode=block sleep <segundos>` (comprobá con `systemd-inhibit --list`). macOS: `caffeinate -dimsu -t <segundos>`.
8. **Avisá a las otras ventanas** y anotate en el tablero (`/coordinar-ventanas`): `ver` y `versiones` antes de elegir, `declarar noche <rama> "<qué toca>"` al empezar.
9. **Comprobá con `CronList`** y decile a {{OWNER}}: no cerrar la ventana ni usar `/clear`; `/compact` sí; cargador puesto.
10. **Arrancá fuerte**: lo que una ventana no gasta antes de renovarse **se pierde**. La tanda 1 sale en el mismo turno del plan, con las unidades largas y de zona crítica primero y las independientes en paralelo. Si a ~1 h de la renovación vas por **debajo del 50 %**, lanzá la siguiente independiente. Es gastar antes, no gastar más.
11. **Segundo carril** si la cola se amontona en un archivo: fichas de **otros módulos**, con la lista de archivos que NO tocan y poca concurrencia (`-n 2`).

## 2. `despertar`, en este orden

1. **Leé la ficha.** Si contradice tu recuerdo, manda la ficha. Si el trabajo se cortó, mirá quién lo cortó en `~/.samd_ventanas/interrupciones.jsonl` (hook `Interrupt`): si fue {{OWNER}}, no retomes sin preguntar.
2. **Corré `gasto.py`.** Decide el **peor** entre la ventana de 5 h y la semanal: **< 80 %** lanzá · **80–90 %** no lances, revisá y documentá · **≥ 90 %** pará. «SIN DATO» = no lances.
3. **Retomá antes de lanzar**: un agente cortado sigue con `SendMessage`. Uno «terminado» sin su `git diff` leído **no está terminado**. **Trabajo de OTRA ventana no se relanza sin preguntarle**: archivos quietos no prueban que su agente murió. **No hagas `cd` a una copia**: `git -C <copia>`.
4. **Mirá la máquina**: **5–6 agentes a la vez** como máximo; con el CI corriendo en ella, nada de pruebas.
5. **Lanzá una tanda** (`/tandas-agentes`; lentes en zona crítica). Con commits sin subir, armá a mano la base del worktree: `isolation: worktree` nace de la rama remota.
6. **Al volver cada agente**: diff real → pruebas del directorio → sabotaje de lógica **y** de enchufe elegido por otro agente → trazabilidad en el mismo commit local, con rutas.
7. **Actualizá `## Avance` en cada unidad**: hash, ficha, números, lo que quedó a medias y el % de la ventana.

**Zona crítica:** si un lente dice «rompe» y no se resuelve en **una** vuelta correctiva, la unidad queda **sin commit**, con el hallazgo escrito.

**Suite completa** (con OK): una vez, `bash scripts/tablero_ventanas.sh pesado noche -- <comando>`, árbol quieto, CI terminado, otras ventanas quietas, cero agentes. Si la máquina no se desocupa, **no se corre y se dice**. Un rojo se diagnostica; no se tapa ni se relanza hasta que salga verde.

## 3. `cierre`

1. Integrá lo aprobado, `git status` **completo**, deuda contada con el mismo método del inicio, `/cierre-bloque`.
2. Lo no verificado se lista como **no verificado**.
3. Soltá el inhibidor, borrá los despertadores, `cerrar noche` en el tablero, liberá puertos y emuladores.
4. **`/reporte-corto`**: deuda antes → después, commits locales, pruebas, lo bloqueado y por qué, gasto contra presupuesto y la palabra que dispara lo siguiente.
5. Actualizá la ficha y proponé el ajuste de esta skill si algún número resultó falso.
