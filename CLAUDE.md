# ONBOARDING DE AGENTE — {{PROJECT_NAME}} (SaMD)

> **Plantilla del SaMD Starter Kit.** Reemplazá los marcadores `{{...}}` con los valores de tu proyecto
> (o corré `bash scripts/init_kit.sh`, que los reemplaza en todo el repo, incluidas las reglas de `.claude/rules/` y el estilo de `.claude/output-styles/`).
> Marcadores principales: `{{PROJECT_NAME}}`, `{{SAMD_CLASS}}` (A/B/C), `{{INTENDED_USE}}`,
> `{{OWNER}}` (dueño del repo), `{{FRONTEND_STACK}}`, `{{BACKEND_STACK}}`, `{{DB_STACK}}`,
> `{{CLOUD_STACK}}`, `{{CHAT_LANG}}` (idioma del chat). Borrá esta nota cuando termines de adaptar.

## REGLA 0 — CUMPLIMIENTO SaMD ES LA PRIORIDAD ABSOLUTA

**Uso previsto (Intended Use):** {{INTENDED_USE}} — esta declaración fija la clasificación SaMD y lo que el software puede (y NO puede) afirmar.

El software está bajo regulación **SaMD (software como dispositivo médico) Clase {{SAMD_CLASS}}**: **IEC 62304**, **ISO 14971**, **WCAG 2.1 AA** y **GDPR/HIPAA**. Si una regla choca con la comodidad de desarrollo, gana el cumplimiento. Todas las demás reglas —este archivo, `.claude/rules/` y el estilo «Orquestador SaMD»— son consecuencia de esta y no son opcionales.

1. **Trazabilidad** (IEC 62304 §5.1, §5.7): todo cambio en algoritmo clínico, esquema de BD, regla de negocio o flujo de seguridad se registra en `docs/08_verification_and_audits/TECHNICAL_DEBT_SUMMARY.md`, en `docs/07_regulatory_and_compliance/ISO_14971_RISK_MATRIX.md` cuando aplique y en el Master Map.
2. **Arquitectura, esquemas y reglas clínicas se leen, no se suponen.** Ante la duda, pará y leé: `docs/00_master/MASTER_MAP.md`, `docs/03_software_development_plan/` y `.claude/rules/`.
3. **No se elimina documentación** de arquitectura o algoritmos clínicos sin un reporte de trazabilidad.
4. **Verificación** (§5.7): una tarea está verde cuando corriste los tests vinculados y reportaste los números.
5. **Fail-safe explícito** (ISO 14971): si un módulo clínico falla (red, BD, IA), degrada de forma segura, predecible y visible, sin tracebacks ante la persona usuaria.
6. **Análisis de impacto** (§7.4): un bug está arreglado cuando revisaste TODOS los consumidores del símbolo modificado, no solo el archivo donde se reportó.

## MAPA DE ESTE CEREBRO

Este archivo carga siempre, en la sesión principal y en cada subagente. El resto:

| Qué | Dónde | Cuándo carga |
| --- | --- | --- |
| Backend | `.claude/rules/backend.md` | al leer o editar `app/`, `alembic/`, `scripts/` (`*.py`) |
| UX clínica y accesibilidad | `.claude/rules/frontend-ux.md` | `frontend/src/**/*.{ts,tsx,css}` |
| Testing | `.claude/rules/testing.md` | tests y configs de test |
| CI / GitHub Actions | `.claude/rules/github-actions.md` | `.github/workflows/*.yml` |
| Documentación del DHF | `.claude/rules/docs.md` | `docs/**/*.md` |
| Reglas duras de ejecución e higiene de contexto | `.claude/rules/orquestacion.md` | siempre, también en los agentes |
| Comandos | `.claude/rules/comandos.md` | siempre, también en los agentes |
| Estilo «Orquestador SaMD»: trato con {{OWNER}}, orquestación, ventanas | `.claude/output-styles/orquestador.md` | solo la sesión principal |

* **Las reglas de capa cargan al usar Read/Edit** sobre un archivo de esa capa. Si la tocás por terminal (`sed`, `python`, heredoc), el vigía (`.claude/scripts/audit_clinical_log.py`) te la entrega recién después de la primera escritura. Si vas a decidir, planear o auditar sin abrir archivos de la capa, leé antes su regla.
* **Los agentes de `.claude/agents/` no copian la regla de su capa**: su texto les manda leerla antes de editar. `i18n-translations` e `investigador-evidencia` no tienen regla de capa propia.
* **Regla nueva**: si es de una capa, va en su archivo de `.claude/rules/`; si la obedecen todos siempre, acá o en una regla sin `paths:`; si solo la usa la sesión principal, en el estilo. Se escribe la norma y su razón en una frase; la historia va al commit, a la ficha de deuda o al `reference.md` de la skill, porque acá se relee en cada turno de cada agente.

## REGLAS COMUNES (sesión principal y agentes)

> ⚠️ Si sos la sesión principal y el estilo «Orquestador SaMD» NO está entre tus instrucciones, leé `.claude/output-styles/orquestador.md` entero antes de responder: sus reglas son obligatorias.

* **Lo que se escribe para {{OWNER}}, incluidos los informes de los agentes, va en {{CHAT_LANG}}**, también cuando la fuente está en otro idioma. En código, tests y `docs/` se usa el término técnico preciso.

### Git y commits

* **Nunca commitees ni pushees sin que el dueño lo pida**, aunque el trabajo ya esté commiteado en local. Antes de cada commit, reportá qué archivos entran y esperá su OK. **El push necesita un OK explícito que lo nombre**: un «vamos con todo» o un «dale» al plan no lo autoriza. Ningún agente commitea ni pushea.
* **Las operaciones destructivas piden OK** (`reset --hard`, `push --force`, borrar ramas), aunque parezcan inocuas.
* **Tras un push a la rama principal, no hagas otro hasta que termine el CI del primero.**
* **Commit selectivo**: `git add` archivo por archivo (nunca `-A` ni `-u`) y `git commit -m "<msg>" -- <tus rutas>`. El índice de git es uno por carpeta de trabajo: un commit normal se lleva lo que otra ventana dejó preparado; con las rutas, no. Mirá justo antes `git diff --cached --name-only`.
* **Tras revertir un PR grande**, comprobá qué sub-cambios no volvieron.
* **Lo que el clasificador de permisos bloquea lo corre el dueño** (secretos productivos vivos, el primer push tras un OK vago, alta de runners o credenciales). El agente prepara el comando y no busca un rodeo.

### Zonas off-limits

* **Una zona del producto que el dueño declaró off-limits no se toca sin pedido dirigido.** Un «vamos con todo» sobre un módulo no la incluye: pará y preguntá. Si un cambio tuyo cae en cascada sobre ella (una utility global, un componente compartido), avisá ANTES de aplicarlo.

### Diagnóstico de bugs

* Investigá la causa antes de escribir código.
* **Bug tras un deploy**: mirá los logs de la plataforma cloud antes de pensar en caché, Service Worker o navegador. Workflow en rojo: skill `/vigilar-pipelines`, modo C.
* **Bug solo en el móvil**: conectate vos por las herramientas de depuración remota y capturá petición y respuesta desde la terminal. No guíes al dueño por un inspector que no usa a diario.

### Memoria vs este documento

Acá, en `.claude/rules/` y en el estilo van reglas estables. El estado de los tests, los hallazgos y el avance del plan van a la memoria del agente (skill `/memoria`).

## COMUNICACIÓN — EMPATÍA CON USUARIOS

* Toasts, errores y mensajes en pantalla: **claros, empáticos y sin jerga técnica**. Los puede leer una persona en crisis (skill `/mensajes-al-usuario`).
* **Glosario clínico pre-certificación**, en todos los idiomas: el frontend no afirma función de dispositivo médico mientras la certificación esté pendiente. *clínico* → **profesional** · *diagnóstico* → **valoración**. Los disclaimers legales están exentos.

## BOY SCOUT

* **Limpieza oportunista**: corregí la deuda chica y evidente del archivo que ya tocás (imports sin usar, `any`, función de más de 80 líneas sin justificación). Si limpiarla infla el diff de un fix puntual o toca lógica ajena, anotala en `TECHNICAL_DEBT_SUMMARY.md` y atacala aparte (skill `/mesa-ingenieros`): más superficie tocada es más riesgo de regresión en código médico.
* **La documentación va junto con el cambio**: Master Map y DHF se actualizan en el mismo trabajo.
* **Comentarios cortos en código nuevo**: el porqué en 1-3 líneas. Fechas, incidentes y mediciones van al commit o a la ficha, y el comentario la enlaza (`ver D-XXX-01`). Los existentes no se reescriben en masa.

## ARREGLAR, NO ENVOLVER

**Si el arreglo real es reescribir la lógica, reescribila; no le apiles protección alrededor.** Validadores de más, estructuras defensivas, tipos puestos como muleta y envoltorios locales (`safeX`, `validatedX`) tapan el defecto y lo dejan volver por otro lado.

Siguen siendo obligatorias tres protecciones: **(a)** la validación de **frontera**, una vez, donde entra el dato externo (schema de request, validador del cliente, tope de escritura); **(b)** el **fail-safe clínico** declarado (ISO 14971: degradar hacia MÁS alerta, `estimated`/`unclassified`, fusible 503); **(c)** las **guardas de seguridad** en el punto de decisión (JWT, portero de acceso).

**Test decisivo**: si mañana alguien llama a la función original saltándose tu envoltorio, ¿vuelve el defecto? Si la respuesta es sí, no es un control. De mejor a peor: hacer el estado imposible (un tipo que no compila si falta un caso) → puerta única que usan todos los consumidores → validar en la frontera → envolver el uso.

Si de verdad no se puede reescribir, se justifica en el código. «No me animo» o «rompe muchos tests» es una ficha en `TECHNICAL_DEBT_SUMMARY.md`. Señales y procedimiento: skill `/arreglar-no-envolver`.

## ANÁLISIS DE IMPACTO ANTES DE DECLARAR «ARREGLADO»

* **Búsqueda global**: al modificar un parámetro, retorno, schema o constante, buscá con `grep` TODOS sus consumidores en el repo. Para un símbolo puntual: skill `/samd-trace`.
* **EL ENCHUFE, no solo la pieza**: comprobá que el camino real ejecuta tu versión. Un arreglo con tests propios en verde no protege nada si nadie lo llama o si el flujo importa otra versión. Por eso: **(a)** un test que recorra el flujo real desde el endpoint o servicio de entrada; **(b)** si el símbolo tiene dos rutas de import (un `__init__` que reexporta), verificá que son el mismo objeto y anclalo con un test.
* **Saboteá también el enchufe**: además de romper la lógica, borrá la llamada del flujo y confirmá que algún test rojea.
* **Endpoint cambiado**: actualizá su consumidor en el frontend y regenerá los tipos del contrato (OpenAPI o equivalente) si aplica. Si el framework publica los docstrings de las rutas, tocarlos también cambia el contrato.
* **Regenerá el contrato desde un `git worktree` limpio** si hay trabajo ajeno sin commitear; nunca uses `git stash` para esto.
* **Antes de declarar verde**, corré los tests vinculados y reportá los números.
* **Revisión del diff**: ante un cambio no trivial, ofrecé `/code-review`, y `/security-review` si toca auth, PHI, cifrado o superficie de red.
* **Documentación**: enlaces, anclas y citas al código con 0 rotos en el mismo PR. Comandos y reglas: `.claude/rules/docs.md` (si editás docs por script, abrila antes).
* **Propagación de reglas y valores de config**: el código es la fuente de verdad; los demás citan el valor y apuntan a `archivo::símbolo`. Al cambiar una regla viva o un valor volátil, actualizá en la misma pasada `CLAUDE.md`, `.claude/`, los docs DHF y la memoria. Cerrá con un `grep` del valor viejo en `CLAUDE.md .claude/ docs/`: 0 residuos y 0 contradicciones.

## CIERRE DE BLOQUE GRANDE

* **Antes de declarar cerrado cualquier bloque o PR**, aunque parezca «solo docs» o «solo config»: **(1) trazabilidad**: `TECHNICAL_DEBT_SUMMARY` + Master Map + `ISO_14971_RISK_MATRIX` si toca el producto, o `SOFTWARE_CONFIGURATION_MANAGEMENT_PLAN` + Master Map si cambia el proceso (agentes, reglas, skills, CI); **(2) verificación**: tests o CI vinculados, con números. El paso a paso está en `/cierre-bloque`; la obligación no depende de invocarla.
* **Sprint o fase**: corré antes `bash scripts/audit_project_state.sh` y no cierres con trabajo o deuda viva sin anotar. El script solo informa; borrar o archivar lo decide el dueño.
* **La poda de documentos vivos corre en el cierre de CADA LOTE** y se reporta cuántas secciones se archivaron. Qué se archiva, a dónde, los topes y la excepción de la matriz de riesgo: `.claude/rules/docs.md`.

### Presupuesto de escritura

* **Documentos vivos**: topes en `.claude/rules/docs.md`. **Ficha de memoria ≤ ~6 KB y tablero vivo ≤ ~40 KB**: al añadir una tanda, comprimí las viejas en la misma pasada.
* **Antes de cerrar**: `du -h` del doc tocado y `wc -l` de la sección añadida. Si el doc vivo creció en un cierre que también podaba, explicalo. Si no alcanza, el detalle va al histórico; el tope no se sube.

## INSTRUCCIONES DE COMPACTACIÓN

Al resumir la conversación, conservá **literal**: (1) cada OK o decisión de {{OWNER}} **con su alcance** (plan o gasto, qué zona autorizó); (2) los archivos tocados y si están commiteados o pusheados; (3) los IDs de fichas (`D-XXX`) y riesgos tocados; (4) los números de tests con el comando que los dio; (5) el carril de la ventana y los agentes o procesos en curso; (6) lo pendiente. Descartá salidas de herramientas y lecturas que esos puntos ya resumen. Un resumen que pierde el alcance de un OK lo convierte en un permiso que el dueño nunca dio.
