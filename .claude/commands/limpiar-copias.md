---
description: Informar qué copias de trabajo (git worktree) se pueden borrar sin perder nada; borra solo con OK, copia por copia, y nunca borra ramas.
argument-hint: '<informe | borrar "copia1 copia2"> (sin argumento = informe)'
---

Empezá **siempre** por `bash scripts/informe_de_copias.sh` (solo lee).

* `NO TOCAR`: hay alguien trabajando. `REVISAR`: se perdería algo; se explica aparte y no se borra. `SEGURA` / `SEGURA*`: se proponen a {{OWNER}} con su tamaño.
* **Borrar**: solo la sesión principal, solo las que {{OWNER}} aprobó por nombre, con `git worktree remove "<ruta>"` **sin `--force`** (si git se niega, vuelve a `REVISAR`). Antes, quitá los enlaces temporales sin barra final y solo si `test -L` lo confirma.
* **Nunca** `git branch -D`, nunca de noche ni sin {{OWNER}} presente.

Procedimiento completo: skill `/limpiar-copias`.
