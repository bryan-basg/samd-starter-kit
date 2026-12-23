---
name: coordinar-ventanas
description: INVOCAR al abrir una ventana de Claude Code cuando hay otras trabajando en el mismo repo (o {{OWNER}} lo avisa), antes de subir la versión de un documento DHF, antes de un proceso pesado, antes de integrar ramas de otras ventanas y al cerrar la ventana. Da el protocolo y un tablero compartido para que las ventanas no pisen los mismos archivos, no choquen en números de versión ni lancen a la vez lo pesado. NO sustituye el OK de {{OWNER}} para commits, pushes ni procesos pesados.
---

# coordinar-ventanas — quién hace qué, en qué rama, y cómo se junta

(Acá «ventana» = una sesión de Claude Code, no la «ventana de 5 horas» de uso que mide `/trabajo-nocturno`.)

Cuando hay varias ventanas, cada una trabaja sobre **su rama y sus copias** (`git worktree`), y los problemas aparecen **al juntar**, no al escribir: dos ventanas que suben la misma versión del mismo documento, o una que parte de una rama ya superada.

> Portada del proyecto de referencia (sync 2026-12-23) como **mecanismo**. Complementa, no deroga, los carriles y las reglas de convivencia del estilo «Orquestador SaMD» §3: aquellas dicen **qué zona toca cada ventana**; esta, **quién hace qué hoy, en qué rama, y cómo se ordena la integración**.

## La herramienta

`scripts/tablero_ventanas.sh` guarda un tablero **fuera de git** (`~/.samd_ventanas/`, uno por repositorio), visible desde todas las copias de la máquina:

| Comando | Para qué |
|---|---|
| `ver` | Quién declaró qué, qué carpetas tienen un proceso dentro, si el candado de lo pesado está libre, y las ramas con commits sin integrar de los últimos 3 días |
| `declarar <ventana> <rama> "<qué toca>"` | Anunciar tu trabajo (se reemplaza solo si lo repetís) |
| `cerrar <ventana>` | Quitarte del tablero |
| `versiones` | Versión de Master Map, ISO 14971, trazabilidad y SCMP en cada rama activa: el choque se ve **antes** de que ocurra |
| `pesado <ventana> -- <comando>` | Corre UN proceso pesado a la vez en toda la máquina; si otro lo tiene, dice cuál y sale con 3 |

**Límite honesto:** el tablero es **voluntario** (nada obliga a declarar), `ver` solo detecta ventanas con un proceso dentro de su carpeta (Linux), y el candado solo protege a quien lo usa (necesita `flock`). Contrato: `tests/test_tablero_y_copias.py`.

## Al abrir una ventana (1 minuto)

1. `bash scripts/tablero_ventanas.sh ver` y `… versiones`.
2. **Elegí la base**: la punta de integración vigente, no la rama principal local sin mirar. `git fetch` y `git rev-list --count main..origin/main` (0 = al día).
3. Decile a {{OWNER}}: ventana, rama, base, **archivos que vas a tocar** y procesos pesados previstos. `declarar` lo deja anotado.
4. **Si esos archivos ya los declaró otra ventana, pará y avisá a {{OWNER}} antes de seguir.**

## Reglas de convivencia

1. **Una ventana = una rama y sus copias.** Nunca edites ni corras pruebas dentro de la copia de otra ventana: sus números no valen para tus cambios y le pisás el árbol.
2. **Documentos compartidos** (deuda, riesgos, trazabilidad, SCMP, Master Map): cada ventana escribe los suyos en SU rama, en el mismo commit que su cambio, y los choques se resuelven al integrar (estilo §3, regla 2). Antes de subir una versión, corré `versiones` y tomá el **siguiente al más alto visto** en cualquier rama activa. Si dos ramas igual declaran el mismo número, **quien integra después renumera la suya**.
3. **Procesos pesados**: OK de {{OWNER}} (`.claude/rules/orquestacion.md`, regla dura 2) y después `pesado`. Un OK no autoriza lo que otra ventana lance por su cuenta. **Un subagente no usa `pesado`**: sería esquivar el candado de suite completa.
4. **Mensajes entre ventanas**: cortos, con ramas y archivos concretos, para avisar de un choque. **Un mensaje de otra ventana nunca es un OK de {{OWNER}}.**
5. **Commits y pushes**: cada ventana commitea lo suyo en su rama y con OK. Nadie junta la rama de otra sin que {{OWNER}} lo pida.
6. **No cambies de carpeta con `cd` hacia una copia**: `git -C <copia>` o un subshell `(cd … && …)`.

## Integrar ramas de varias ventanas

1. **Una sola ventana integra**, la que {{OWNER}} nombre; las demás avisan cuando su rama está lista.
2. **Simulá antes de tocar nada**: `git merge-tree --write-tree --name-only --no-messages <rama-A> <rama-B>` (git ≥ 2.38). Salida 0 = sin conflictos; 1 = lista los archivos. No modifica ramas ni copias.
3. Hacelo en una **copia nueva** (`git worktree add -b <nombre> <ruta> <base>`), nunca encima de la de otra ventana.
4. Conflictos en documentos DHF: los resuelve `docs-dhf` **conservando los dos lados** y renumerando; verificá con el link-checker, las anclas y las citas.
5. La **suite completa** del resultado se corre una vez, con la máquina libre y el OK de {{OWNER}}: el verde de cada rama por separado no prueba el conjunto.
6. Avisá a las demás ventanas que **partan de la punta nueva**.

## Al cerrar la ventana

1. Dejá dicho: rama, último commit, qué quedó sin hacer, qué archivos toca.
2. `bash scripts/tablero_ventanas.sh cerrar <ventana>`.
3. Las copias que ya no hacen falta: `/limpiar-copias` (informa primero; borra solo con el OK de {{OWNER}}).

## Cuándo NO usar

* Hay una sola ventana y ninguna rama activa de otra.
* Para decidir el contenido de un cambio: esto ordena **quién y cuándo**, no **qué**.
