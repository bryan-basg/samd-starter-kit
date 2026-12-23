---
name: limpiar-copias
description: INVOCAR cuando {{OWNER}} pregunte por las copias de trabajo (git worktree), el espacio que ocupan o quiera borrarlas, y al cerrar una tanda de agentes o una jornada. Primero SOLO informa qué copias tienen trabajo que existe únicamente allí; borra solo con el OK de {{OWNER}}, copia por copia, y nunca borra ramas.
---

# limpiar-copias — borrar copias sin perder trabajo

Las copias de `.claude/worktrees/` las crean los agentes y las ventanas paralelas. **Cerrar una ventana no las borra.** El riesgo de limpiarlas no es el espacio: es **perder trabajo que solo existe en esa carpeta**. Esta skill separa lo que se puede borrar de lo que no.

> Portada del proyecto de referencia (sync 2026-12-23) como **mecanismo**; allá la mayoría de las copias acumuladas tenía cambios sin guardar.

## Reglas duras

1. **Siempre empieza en modo informe**: `bash scripts/informe_de_copias.sh` solo lee. Se puede correr con otras ventanas abiertas.
2. **Borrar exige el OK de {{OWNER}}, copia por copia, con la lista a la vista.** «Limpiá las copias» no autoriza borrar todo: se presentan las `SEGURA` y se espera su respuesta.
3. **Solo la sesión principal borra**, nunca un subagente.
4. **Nunca se borra una rama** (`git branch -D` está prohibido acá). Los commits que solo existen en local viven en la rama: borrar la carpeta no los pierde, borrar la rama sí.
5. **Nunca `--force`** en `git worktree remove`: si git se niega, hay algo dentro y la copia vuelve a `REVISAR`.
6. **No se toca la copia principal ni una marcada `NO TOCAR`.**
7. **Nunca de noche ni sin {{OWNER}} presente**: `/trabajo-nocturno` lista «borrar worktrees, ramas o respaldos» entre lo no autorizado.

## Cómo leer el informe

| Clase | Qué significa | Qué se hace |
|---|---|---|
| `NO TOCAR` | Hay un proceso dentro, o una ventana declaró esa rama en el tablero de `/coordinar-ventanas` | Esperar |
| `REVISAR` | Se perdería algo: cambios sin guardar, archivos que git ignora y no se regeneran (un `.env`, una base local), commits sin rama; o no se pudo comprobar | **No borrar.** Mirar qué es (`git -C <ruta> status --ignored`, `diff --stat`) y decidir con {{OWNER}} |
| `SEGURA*` | Nada sin guardar; tiene commits locales, pero viven en su rama | Se puede borrar la carpeta; la rama se queda |
| `SEGURA` | Nada sin guardar y todo está en GitHub | Se puede borrar |

⚠️ **Por qué cuenta los ignorados**: `git worktree remove` se niega ante cambios sin guardar, pero **borra sin avisar lo que `.gitignore` oculta**.

**Límites honestos:** no sabe si lo «sin guardar» de una copia ya se pasó a otra (eso se compara con el `git diff` real), y no ve a una ventana que no tenga su carpeta de trabajo dentro de la copia ni se haya declarado.

## Pasos para borrar (solo tras el OK)

1. Corré el informe y presentá las `SEGURA` y `SEGURA*` con su tamaño. Las `REVISAR` se explican aparte, nunca mezcladas en la propuesta.
2. Por cada copia aprobada:
   * **Primero los enlaces temporales**, si existen (`venv`, `frontend/node_modules` enlazados a la copia principal): `rm <ruta>/venv` **sin barra final** y solo si `test -L` confirma que es un enlace. ⚠️ Con barra final (`rm -r venv/`) se seguiría el enlace y se borraría el entorno de la copia principal.
   * `git worktree remove "<ruta>"` (sin `--force`).
3. Volvé a correr el informe: confirmá que las `REVISAR` siguen intactas.
4. Reportá: cuántas se borraron, espacio liberado y qué hacer con cada `REVISAR`.

## Cuándo NO usar

* Para decidir qué hacer con el trabajo de una copia `REVISAR`: eso es una conversación sobre el contenido, no una limpieza.
* Para limpiar ramas o el historial de sesiones: son cosas distintas.
