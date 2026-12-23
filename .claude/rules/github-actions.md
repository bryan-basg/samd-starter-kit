---
paths:
  - ".github/workflows/*.yml"
  - ".github/workflows/*.yaml"
---

# CI / GITHUB ACTIONS (SaMD §5.7 — verificación reproducible)

> Regla de la capa de workflows; consecuencia de la Regla 0. Agente dueño: `cloud-ops`. **Adaptala a tu proveedor de CI real.** Workflow en rojo: logs FRESCOS antes de teorizar y reproducir lo barato en local, porque la caída puede ser ambiental (timeout, OOM, flaky): skill `/vigilar-pipelines`, modo C.

## Todo workflow nuevo

* **`concurrency`, `timeout-minutes` duro por job, filtros por `paths` cuando el repo crece y artefactos con retención de 7-14 días.** Caché de dependencias solo en runners de la nube.
* **Acciones de terceros pineadas al SHA completo**, con el tag como comentario (`uses: org/action@<sha>  # v4.4.0`) y la misma versión en todos los usos: su dueño puede mover un tag (IEC 62304 §8).
* **Sin secretos en texto plano ni impresos en logs.**
* **Una línea base persiste entre corridas** y solo cambia con intención explícita: si la corrida roja la sobrescribe, el gate deja de ver regresiones.
* **La evidencia se sube desde la ruta donde el script la escribe.** Verificá la ruta real: si no coincide, el workflow queda verde sin evidencia.
* **Un gate falla si su objetivo no existe** (URL, ruta, artefacto): aprobar por vacío es un verde falso.

## Que nada muera en silencio

Un gate roto que no aparece en rojo puede llevar meses sin auditar nada.

* **Un job que agota `timeout-minutes`, o que espera un runner apagado, concluye `cancelled`, no `failure`**, y nadie lo lee como rojo. Por eso:
  * **Job centinela** en cada workflow con jobs largos: `needs` de todos los jobs, `if: ${{ !cancelled() }}` (no `always()`), sin `continue-on-error`, y falla si alguno no terminó en `success`. Compara su `needs` contra los jobs declarados en el archivo, para que uno nuevo entre por existir.
  * **El paso que puede colgarse muere ANTES que el job**: presupuesto propio estrictamente menor que el reloj del job. Al cambiar un número, rehacé la cuenta.
* **Cero `continue-on-error` y cero `optional: true`** en los jobs: absorben el rojo. Verificable: `grep -rn "continue-on-error\|optional: true" .github/workflows/`.
* **`cancel-in-progress` se condiciona al evento** (`${{ github.event_name == 'pull_request' }}`): en un cron, la corrida cancelada es la única muestra.
* **La existencia de un cron se verifica en el disco** (`grep -n "cron:" .github/workflows/*.yml`), no en la documentación. La evidencia que depende de que alguien la dispare a mano, en la práctica no se dispara.
* **Antes de quitarle un `|| true` a un escáner, comprobá que el comando sabe fallar**: `semgrep` sale 0 con hallazgos salvo `--error`, y un escáner que muere al arrancar no es «0 hallazgos», es «0 miradas».
* **`concurrency.group` se arma solo con identificadores cortos y fijos** (`github.ref`, `workflow_id`, `run_id`), nunca con nombres ni títulos: se evalúa antes que cualquier `if`, y un valor larguísimo tumba el workflow con 0 jobs y sin centinela.
* **Un rojo en `main` avisa por `.github/workflows/main-en-rojo.yml`**: un Issue por workflow, que se cierra al volver a verde. Tres límites: `cancelled` no avisa; exige `head_repository == github.repository`, porque un fork también puede tener una rama `main`; y `workflow_run` solo usa la versión del archivo en la rama por defecto, así que se prueba recién tras el merge. Guardián: `tests/test_workflow_main_en_rojo.py`.
* **El filtro de rutas incluye lo que LEEN los tests**: un test que abre `CLAUDE.md`, `.claude/**` o `docs/**` no corre si el cambio no dispara su job. Lo deriva del disco `tests/test_ci_dispara_lo_que_leen_los_tests.py`. Si la suite crece mucho, esos tests se mudan a un workflow propio; el filtro no se achica.

## Puerta de fork y Dependabot

Todo job de `self-hosted` que se dispare por PR y ejecute código del repo, **el centinela incluido**, lleva:

`${{ !cancelled() && (github.event_name != 'pull_request' || (github.event.pull_request.head.repo.full_name == github.repository && github.event.pull_request.user.login != 'dependabot[bot]')) }}`

(`!cancelled() &&` es la parte del centinela). Sin ella, la máquina del dueño corre código ajeno. Dependabot se excluye aparte porque su rama es de ESTE repo y trae una dependencia recién publicada sin revisar: ese PR se verifica en la nube.

## Mediciones y umbrales

* **Primero «¿la medición sirve?», después «¿cumple?».** El gate separa «no pude medir» (`NaN`, herramienta caída, página que no cargó) de «no cumple el umbral», con UN reintento, y rojea diciendo cuál fue.
* **Un umbral calibrado en una máquina no vale en otra**: las métricas de CPU varían decenas de veces. Si el gate se muda, no se afloja el umbral: se declara un tope aparte para ese entorno o se ancla el job a donde se calibró.
* **Los jobs que miden van en fila** (`needs:` con `!cancelled()`): medir con la CPU disputada da falsos rojos.

## Runner self-hosted (si lo usás)

* **No mezcles `container:` (root) con jobs en el host**: dejan archivos que el `checkout` siguiente no puede borrar. O todos los jobs usan contenedor, o ninguno.
* **Un runner corre los jobs en serie; varios en la misma máquina, en paralelo y compitiendo por la CPU.** Verificá cuántos hay antes de diagnosticar, y con varios poné en fila los pesados con `needs:`.
* **La caché de GitHub no se usa ahí**: el disco ya es la caché. En un workflow mixto, condicionala a `runner.environment == 'github-hosted'`.
* **Limpiar un directorio de trabajo sucio con archivos de root** necesita administrador: lo corre el dueño.
* **Los crons pesados van a la nube**: con la máquina apagada no corren y nadie se entera.
