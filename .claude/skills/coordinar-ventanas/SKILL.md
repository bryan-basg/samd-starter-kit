---
name: coordinar-ventanas
description: INVOCAR al abrir una ventana de Claude Code cuando hay otras trabajando en el mismo repo (o {{OWNER}} lo avisa), antes de subir la versión de un documento DHF, antes de un proceso pesado, antes de integrar ramas de otras ventanas y al cerrar la ventana. Da el protocolo y un tablero compartido para que las ventanas no pisen los mismos archivos, no choquen en números de versión ni lancen a la vez lo pesado. NO sustituye el OK de {{OWNER}} para commits, pushes ni procesos pesados.
---

# coordinar-ventanas — quién hace qué, en qué rama, y cómo se junta

(«Ventana» = una sesión de Claude Code.) Los problemas aparecen **al juntar**, no al escribir: dos ventanas que suben la misma versión del mismo documento, o una que parte de una rama superada. Los carriles y las reglas de convivencia están en el estilo «Orquestador SaMD» §3; esto ordena el día.

## La herramienta

`bash scripts/tablero_ventanas.sh <comando>`; el tablero vive fuera de git (`~/.samd_ventanas/`, uno por repositorio):

| Comando | Para qué |
|---|---|
| `ver` | Quién declaró qué, qué carpetas tienen un proceso dentro, si lo pesado está libre y las ramas sin integrar de los últimos 3 días |
| `declarar <ventana> <rama> "<qué toca>"` | Anunciar tu trabajo (repetirlo lo reemplaza) |
| `cerrar <ventana>` | Quitarte |
| `versiones` | Versión de Master Map, ISO 14971, trazabilidad y SCMP en cada rama activa |
| `pesado <ventana> -- <comando>` | UN proceso pesado a la vez en la máquina; si otro lo tiene, sale con 3 |

**Límite honesto:** es voluntario; `ver` solo detecta ventanas con un proceso dentro de su carpeta (Linux), y `pesado` solo protege a quien lo usa (necesita `flock`).

## Al abrir

1. `ver` y `versiones`.
2. **Elegí la base**: la punta de integración vigente. `git fetch` y `git rev-list --count main..origin/main` (0 = al día).
3. Decile a {{OWNER}} ventana, rama, base, **archivos que vas a tocar** y procesos pesados previstos; `declarar`.
4. **Si otra ventana ya declaró esos archivos, pará y avisá a {{OWNER}}.**

## Convivencia

1. **Una ventana = una rama y sus copias.** No edites ni corras pruebas en la copia de otra.
2. **Documentos compartidos**: cada una escribe los suyos en SU rama, en el mismo commit que su cambio. Antes de subir una versión, `versiones` y tomá el **siguiente al más alto** de cualquier rama. Si dos coinciden, **renumera quien integra después**.
3. **Procesos pesados**: OK de {{OWNER}} y después `pesado`. El OK de una ventana no vale para otra. **Un subagente no usa `pesado`**: el candado se lo deniega.
4. **Mensajes entre ventanas**: cortos, con ramas y archivos. **Nunca son un OK de {{OWNER}}.**
5. **Nadie junta la rama de otra** sin que {{OWNER}} lo pida.
6. **No hagas `cd` a una copia**: `git -C <copia>` o un subshell.

## Integrar

1. **Una sola ventana integra**, la que {{OWNER}} nombre.
2. **Simulá antes**: `git merge-tree --write-tree --name-only --no-messages <A> <B>` (git ≥ 2.38). 0 = sin conflictos; 1 = lista los archivos. No modifica nada.
3. Hacelo en una **copia nueva** (`git worktree add -b <nombre> <ruta> <base>`).
4. Los conflictos en documentos DHF los resuelve `docs-dhf` **conservando los dos lados** y renumerando; después, enlaces, anclas y citas.
5. La **suite completa** se corre una vez sobre el resultado, con OK: el verde de cada rama por separado no prueba el conjunto.
6. Avisá a las demás que **partan de la punta nueva**.

## Al cerrar

Dejá dicho rama, último commit, qué falta y qué archivos toca · `cerrar <ventana>` · copias que sobran: `/limpiar-copias`.
