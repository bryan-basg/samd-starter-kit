---
description: Coordinar varias ventanas de Claude Code sobre el mismo repo — tablero compartido, versiones de documentos sin choques, un proceso pesado a la vez y cómo integrar las ramas.
argument-hint: '<abrir | versiones | integrar | cerrar>'
---

Vas a ordenar el trabajo de esta ventana con las otras. Herramienta: `bash scripts/tablero_ventanas.sh` (`ver` · `declarar` · `versiones` · `pesado` · `cerrar`). **Nada de esto sustituye el OK de {{OWNER}}** para commits, pushes ni procesos pesados.

* **abrir**: `ver` y `versiones`; elegí la base al día con `origin`; decile a {{OWNER}} rama y archivos, y `declarar`. Si otra ventana ya declaró esos archivos, pará y avisá.
* **versiones**: antes de subir la versión de un documento DHF, tomá el siguiente al más alto visto en cualquier rama activa.
* **integrar**: una sola ventana, en una copia nueva, simulando antes con `git merge-tree`; `docs-dhf` conserva los dos lados y renumera.
* **cerrar**: dejá dicho qué quedó, `cerrar <ventana>`, y `/limpiar-copias` si sobran copias.

Procedimiento completo: skill `/coordinar-ventanas`.
