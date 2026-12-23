---
name: limpiar-copias
description: INVOCAR cuando {{OWNER}} pregunte por las copias de trabajo (git worktree), el espacio que ocupan o quiera borrarlas, y al cerrar una tanda de agentes o una jornada. Primero SOLO informa qué copias tienen trabajo que existe únicamente allí; borra solo con el OK de {{OWNER}}, copia por copia, y nunca borra ramas.
---

# limpiar-copias — borrar copias sin perder trabajo

Las copias de `.claude/worktrees/` las crean los agentes y las ventanas, y cerrar una ventana no las borra. El riesgo es **perder trabajo que solo existe en esa carpeta**.

## Reglas duras

1. **Siempre empieza en modo informe**: `bash scripts/informe_de_copias.sh` solo lee.
2. **Borrar exige el OK de {{OWNER}}, copia por copia, con la lista a la vista.** «Limpiá las copias» no autoriza borrar todo.
3. **Solo la sesión principal borra**, nunca un subagente, y nunca de noche ni sin {{OWNER}} presente.
4. **Nunca se borra una rama**: ahí viven los commits que solo existen en local.
5. **Nunca `--force`** en `git worktree remove`: si git se niega, la copia vuelve a `REVISAR`.
6. **No se toca la copia principal ni una marcada `NO TOCAR`.**

## Cómo leer el informe

| Clase | Qué significa | Qué se hace |
|---|---|---|
| `NO TOCAR` | Hay un proceso dentro, o una ventana declaró esa rama en el tablero | Esperar |
| `REVISAR` | Se perdería algo (cambios sin guardar, ignorados que no se regeneran como un `.env`, commits sin rama), o no se pudo comprobar | **No borrar.** Mirar con `git -C <ruta> status --ignored` y decidir con {{OWNER}} |
| `SEGURA*` | Nada sin guardar; sus commits locales viven en su rama | Se puede borrar la carpeta |
| `SEGURA` | Nada sin guardar y todo está en GitHub | Se puede borrar |

Cuenta los ignorados porque `git worktree remove` **borra sin avisar lo que `.gitignore` oculta**.

**Límites honestos:** no sabe si lo «sin guardar» ya se pasó a otra copia (se compara con el `git diff` real), y no ve una ventana sin proceso dentro ni declarada.

## Borrar (solo tras el OK)

1. Presentá las `SEGURA` y `SEGURA*` con su tamaño; las `REVISAR`, aparte.
2. Por cada copia aprobada: **primero los enlaces temporales** (`venv`, `node_modules`) con `rm <ruta>/venv` **sin barra final** y solo si `test -L` lo confirma, porque con barra se borraría el entorno de la copia principal. Después `git worktree remove "<ruta>"`.
3. Volvé a correr el informe: las `REVISAR` siguen intactas.
4. Reportá cuántas se borraron, el espacio liberado y qué hacer con cada `REVISAR`.
