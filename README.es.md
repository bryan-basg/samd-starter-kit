<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/social-preview-dark.png">
  <img src=".github/social-preview.png" alt="SaMD Starter Kit — Software as a Medical Device. Logo: una cruz de salud armada con módulos de software alrededor de una terminal, con un módulo vacío para tu app" width="820">
</picture>

### Kit de arranque para construir un dispositivo software médico (SaMD) con un equipo de agentes de IA.

**13 agentes · 24 skills · 50+ documentos del DHF · 16 workflows de CI**

[![Version](https://img.shields.io/badge/version-2.1.2-informational.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CI](https://github.com/bryan-basg/samd-starter-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/bryan-basg/samd-starter-kit/actions/workflows/ci.yml)
[![Security Audit](https://github.com/bryan-basg/samd-starter-kit/actions/workflows/security-audit.yml/badge.svg)](https://github.com/bryan-basg/samd-starter-kit/actions/workflows/security-audit.yml)
[![IEC 62304](https://img.shields.io/badge/IEC%2062304-software%20lifecycle-blue)](docs/07_regulatory_and_compliance/SOFTWARE_SAFETY_CLASSIFICATION.md)
[![ISO 14971](https://img.shields.io/badge/ISO%2014971-risk%20management-blue)](docs/07_regulatory_and_compliance/ISO_14971_RISK_MATRIX.md)
[![Built with Claude Code](https://img.shields.io/badge/built%20with-Claude%20Code-8A2BE2)](https://claude.com/claude-code)

**[English](README.md) · Español**

[Arranque](#arranque-en-60-segundos) · [Guía de arranque](GETTING_STARTED.md) · [Sitio de docs](https://bryan-basg.github.io/samd-starter-kit/) · [Los 13 agentes](#el-equipo-de-13-agentes) · [Design History File](docs/) · [Ejemplo trabajado](examples/auralog/) · [Discusiones](https://github.com/bryan-basg/samd-starter-kit/discussions) · [Contribuir](CONTRIBUTING.es.md)

</div>

---

Destila la experiencia de un proyecto SaMD Clase B real: un equipo de agentes especializados, el reglamento de cumplimiento, los workflows multi-agente, la estructura de memoria y el Design History File (DHF) regulatorio completo — todo generalizado en plantillas listas para adaptar.

Este repositorio NO es una aplicación. Es el **andamiaje y la metodología** para que vos (y tu agente de IA, como Claude Code) arranquen un SaMD de cero sin reinventar el proceso de cumplimiento, testing y trazabilidad que IEC 62304 + ISO 14971 exigen.

## Arranque en 60 segundos

**Necesitás:** [Git](https://git-scm.com), [Claude Code](https://claude.com/claude-code), Python 3.12 y Node ≥ 24 (para el esqueleto ejecutable). Docker es opcional (tier de BD real con Postgres, `Dockerfile`, `docker-compose.yml`).

```bash
git clone https://github.com/bryan-basg/samd-starter-kit mi-dispositivo-medico
cd mi-dispositivo-medico
rm -rf .git && git init -b main   # SOLO dentro de la carpeta nueva: arranca tu propia historia
bash scripts/init_kit.sh          # interactivo y re-ejecutable: rellena los marcadores {{...}}
```

> [!TIP]
> **Después abrí [`GETTING_STARTED.md`](GETTING_STARTED.md)** — el camino guiado: clasificá tu software (A/B/C), completá los cuatro documentos base en orden, conectá tu stack y aprendé el ciclo diario con el equipo de agentes. Te dice cuáles de los 50+ documentos aplican a *tu* clase, para que no te ahogues en plantillas.

> [!NOTE]
> **Idioma.** El reglamento de los agentes (`CLAUDE.md`, `.claude/`), las plantillas del DHF y las field notes están escritas en **español**, el idioma del proyecto del que se extrajeron; el README y `GETTING_STARTED.md` tienen versión en inglés. El idioma en que te habla el agente lo fija el marcador `{{CHAT_LANG}}` de `init_kit.sh`. Traducir el reglamento y las plantillas es una contribución bienvenida.

> [!TIP]
> **¿Querés enterarte de las versiones nuevas?** La estrella y la bifurcación no avisan. Arriba en esta página, elegí **Watch → Custom → Releases** y GitHub te avisa de cada versión, y de nada más. Si usaste el arranque rápido, tu copia ya no está conectada a este repo: mirá qué cambió en las [versiones publicadas](https://github.com/bryan-basg/samd-starter-kit/releases) o en el [`CHANGELOG`](CHANGELOG.md), y traé lo que te sirva.

## Qué tenés el primer día

- **Un esqueleto que se niega a correr inseguro.** No arranca con secretos públicos o débiles, y ningún error no manejado escribe datos del usuario en el log del servidor.
- **Gates que fallan si no miraron.** Cobertura, enlaces, citas al código, marcadores, traducciones y SBOM rojean con un escaneo vacío; hay tests que anclan cada paso del CI para que ninguno se apague en silencio.
- **Trazabilidad que resuelve.** Cada requisito cita código y un test por nombre, y el CI comprueba que los dos existen hoy.
- **Guardianes de UX clínica.** Contraste de texto, bordes de controles, diseño plano y movimiento reducido se prueban, no solo se documentan.
- **Controles que no dependen de que la IA se acuerde.** Los hooks frenan los procesos pesados en los subagentes y anotan cada cambio a un módulo clínico, venga del editor o de la terminal.

## ¿Para quién es?

- **Una persona o startup** que arranca un software de salud y no quiere descubrir el cumplimiento regulatorio a los golpes.
- **Una medtech / empresa de dispositivos médicos** que quiere un andamiaje de proceso (IEC 62304 + ISO 14971) listo, con trazabilidad por diseño.
- **Equipos que trabajan con agentes de IA** (Claude Code) y quieren un equipo de especialistas con las reglas SaMD precargadas.

## ¿Qué hay adentro?

| Pieza | Path | Qué es |
|---|---|---|
| **Reglamento del agente** | `CLAUDE.md` | El **core**: la "Regla 0" (SaMD es prioridad absoluta) + cómo trabaja el agente, empatía, boy scout, análisis de impacto y cierre de bloque. |
| **Reglas por capa** | `.claude/rules/` | El resto del reglamento: cinco reglas **path-scoped** (backend, UX clínica, testing, CI, docs) que cargan solas al tocar esa capa, más dos transversales (reglas duras de ejecución, comandos). Lo que solo necesita la sesión principal vive en el estilo de salida `.claude/output-styles/orquestador.md`. |
| **Equipo de 13 agentes** | `.claude/agents/` | Especialistas por capa — ver [el equipo](#el-equipo-de-13-agentes). |
| **Skills y comandos** | `.claude/skills/`, `.claude/commands/` | 24 procedimientos reutilizables, p. ej. `/samd-trace` (análisis de impacto antes de declarar algo "arreglado"), `/ola-mutation`, `/cierre-bloque`, `/tandas-agentes` (varios agentes sin que diverjan ni quemen la cuota), `/trabajo-diurno` y `/trabajo-nocturno` (la jornada con vos delante y la noche sin supervisión), `/vigilar-pipelines` (sigue un push hasta producción sana y caza flujos rojos, programados mudos y alertas graves de Dependabot), `/investigar` (evidencia de fuentes científicas u oficiales, refutada y citada en APA 7 desde el DOI), `/coordinar-ventanas` y `/limpiar-copias` (varias sesiones sobre el mismo repo sin pisarse ni perder trabajo), `/mensajes-al-usuario`, `/revision-visual`. |
| **Candados automáticos** | `.claude/settings.json`, `.claude/scripts/` | Controles que no dependen de que el agente se acuerde: un candado `PreToolUse` impide que un **subagente** corra la suite completa o un proceso pesado (mutación, fuzz, E2E) en tu máquina, y el **vigía clínico** (`PostToolUse`) mira lo que cambió en el disco tras cada edición *o comando de terminal*, anota cada cambio a un módulo clínico/crítico (archivo local, fuera de git), le recuerda al agente la trazabilidad pendiente y le entrega las reglas de la capa si la tocó por terminal. Si el vigía falla, lo dice. Un tercer candado **te pregunta** antes de que alguien afloje un control de calidad (config de lint, tipos, cobertura o mutación) y se lo **deniega** a un subagente: lo que se arregla es el código, no la vara. Y dos más: uno frena las esperas con `pgrep -f`/`pkill -f` que se encuentran a sí mismas y no terminan nunca, y otro anota quién interrumpió un turno. |
| **Workflow multi-agente** | `.claude/workflows/` | `samd-review`: revisión del diff por dimensiones de riesgo con verificación adversarial. |
| **Protocolo de desarrollo** | `.agents/workflows/` | Espejo agnóstico al agente del proceso estable. |
| **Memoria** | `memory/MEMORY.md` | Estructura de memoria persistente del agente. |
| **RFCs de ejemplo** | `docs/05_design_decisions/RFC-001..003` | Tres decisiones SaMD reales ya escritas (cifrado en reposo, identidad JWT-only, scheduler externo). |
| **Design History File** | `docs/` | 50+ plantillas regulatorias y de proceso: ISO 14971, trazabilidad SaMD, plan IEC 62304, clasificación, SOUP, evaluación/validación clínica, post-market, IFU, docs de usuario, privacidad, runbooks. También publicado como [sitio de docs](https://bryan-basg.github.io/samd-starter-kit/). |
| **CI/CD funcional** | `.github/workflows/` | 16 workflows — 11 gates heredables (CI, seguridad vía Trivy+Semgrep, mutación vía Stryker, fuzz de API vía schemathesis, DAST vía OWASP ZAP, SBOM, tier Postgres, drift del contrato OpenAPI, auditoría del estado, stale PRs, plantilla de deploy) + 5 de mantenimiento del kit (docs, gates de calidad, guard de placeholders, release, aviso de `main` en rojo). Stack de referencia React+TS / Python+FastAPI. |
| **Esqueleto ejecutable** | `app/` · `frontend/` · `tests/` | Un ejemplo mínimo FastAPI + React/TS que cablea las reglas duras (identidad solo del token, AES-256-GCM en reposo, fail-safe, UI plana y accesible). Corre sin infra y trae sus propios tests (`pytest`, `vitest`) que el CI ejecuta en cada push. Borralo cuando traigas tu app. |
| **Ejemplos trabajados** | `examples/auralog/` · `examples/dosificta/` | Dos dispositivos ficticios con su DHF rellenado: AuraLog (Clase B) y DosiFicta (Clase C, una calculadora de dosis de insulina — muestra qué hace distinto el programador cuando un error puede matar). |

## Cómo encajan las piezas

```mermaid
flowchart TB
    RULES["CLAUDE.md<br/>el reglamento · Regla 0"]
    AGENTS[".claude/agents/<br/>13 especialistas por capa"]
    WF[".claude/workflows/<br/>samd-review"]
    CODE["app/ · frontend/ · tests/<br/>tu aplicación"]
    DHF["docs/<br/>Design History File"]
    CI[".github/workflows/<br/>controles de CI"]
    RULES --> AGENTS
    AGENTS -->|construyen| CODE
    AGENTS -->|registran trazabilidad| DHF
    WF -->|revisión adversarial| CODE
    CODE --> CI
    DHF --> CI
    style RULES fill:#1F6FC6,color:#fff
```

El reglamento configura a los agentes; los agentes construyen tu código **y** mantienen el DHF sincronizado; el workflow de revisión y el CI son los controles. ¿Recién llegás? Empezá por **[`GETTING_STARTED.md`](GETTING_STARTED.md)**.

## La idea: cumplimiento por diseño, no como sprint aparte

La regla central es la **Regla 0**: *toda decisión técnica se subordina al cumplimiento SaMD*. En la práctica, cuatro hábitos que el equipo de agentes hace cumplir solo:

1. **Trazabilidad obligatoria** (§5.1/§5.7): cada cambio clínico/schema/seguridad deja rastro en el DHF en el mismo PR.
2. **Verificación demostrable** (§5.7): nada se declara "verde" sin correr los tests vinculados y reportar números.
3. **Fail-safe explícito** (ISO 14971): cuando algo falla, degrada de forma segura y predecible — nunca en silencio.
4. **Análisis de impacto antes de fixear** (§7.4): un bug se arregla tras revisar TODOS los consumidores del símbolo.

Y unas pocas **reglas duras** que un modelo mejor no anula:

- Nadie commitea ni pushea sin OK explícito del dueño.
- El motor de mutation nunca corre en paralelo con agentes que escriben tests.
- Verificación adversarial obligatoria sobre hallazgos clínicos/seguridad antes de actuar.
- Identidad solo del token (JWT-only) — nunca `user_id` desde el cliente.
- Errores sin tracebacks al usuario — mensajes empáticos + código HTTP correcto.

## El equipo de 13 agentes

<details>
<summary><b>Ver qué cubre cada agente</b> (13 especialistas, uno por capa)</summary>

| Agente | Capa | Usalo para |
|---|---|---|
| `backend` | API + lógica | Routers, services, schemas, auth, auditoría, fusibles de resiliencia, tests. |
| `clinical-algorithms` | Clínico (núcleo SaMD) | Escalas y cuestionarios validados, scoring y bandas de severidad, red de crisis, PHI clínica, idempotencia. |
| `frontend` | UI + cliente | Componentes, hooks, DAOs, sync offline-first, tests de UI, mutation, neuro-UX. |
| `db-architect` | Datos | Schemas, migraciones, pool de conexiones, cifrado en reposo, reglas de acceso. |
| `cloud-ops` | Plataforma | Cómputo, BD gestionada, scheduler, gestor de secretos, hosting, CI/CD, deploys. |
| `qa-mutation` | Testing | Olas de mutation testing, killers de mutantes, configs scoped, ratchet de score. |
| `e2e-integration` | Testing E2E | Flujos de punta a punta, harness y sembrado de usuarios, workflows de humo/regresión, triage de flaky ambiental. |
| `security-samd` | Seguridad | SAST (Trivy+Semgrep+fuzz), cifrado, gestión de claves, JWT-only, auditoría. |
| `samd-audit-trace` | Regulatorio (audita) | Audita un changeset contra IEC 62304 §5.1/§5.7 + ISO 14971. Reporta gaps. |
| `docs-dhf` | Regulatorio (escribe) | Materializa updates del DHF: Master Map, matriz de riesgo, trazabilidad, RFCs. |
| `i18n-translations` | i18n | Locales en todos los idiomas, paridad de claves, anti "copiado sin traducir", glosario clínico pre-certificación. |
| `mobile-native` | Móvil | Empaquetar el cliente web como app nativa (Capacitor/RN/equiv.), plugins/auth/persistencia nativos, push, build/firma/distribución. |
| `investigador-evidencia` | Evidencia externa | «¿Qué dice la evidencia sobre X?»: fuentes científicas u oficiales, lo más reciente, citas APA 7. Solo lee: no puede escribir archivos; lo que propone lo escribe `docs-dhf`. |

</details>

## Field notes y metodología

El kit no son solo plantillas — trae la **experiencia ganada en la trinchera** que hay detrás. Basadas en incidentes reales de producción, generalizadas (sin datos del producto):

<details>
<summary><b>Leer las cuatro field notes</b></summary>

- **[Disciplina de arranque](docs/09_engineering_experience/STARTUP_DISCIPLINE.md)** — qué priorizar los primeros días: cumplimiento antes que código, disciplina de memoria y de shipping, no sobre-construir antes de validar, UX empática como decisión clínica.
- **[Lecciones de producción](docs/09_engineering_experience/PRODUCTION_LESSONS.md)** — qué rompió en producción y qué se aprendió: pool agotado disfrazado de error de auth, el "verde" de migración que miente, footguns de env vars, disciplina offline-first, tests de mutation como contratos.
- **[Arquitectura de referencia](docs/09_engineering_experience/REFERENCE_ARCHITECTURE.md)** — el patrón híbrido offline-first (cliente + API + BD transaccional + nube) con el *porqué* de cada decisión y cuándo **no** usarlo.
- **[Método "Mesa de Ingenieros"](docs/09_engineering_experience/MULTI_AGENT_ENGINEERING_METHOD.md)** — orquestar un equipo de agentes de IA sobre un código regulado sin perder cohesión: el protocolo anti-drift, la verificación adversarial y las reglas duras que un modelo mejor no anula.

</details>

## Estándares cubiertos

IEC 62304 · ISO 14971 · ISO 13485 · IEC 62366 · WCAG 2.1 AA · GDPR + HIPAA.

## Qué NO es

> [!IMPORTANT]
> Este kit es un **andamiaje de proceso**, no asesoría regulatoria ni garantía de certificación. La clasificación, la evidencia clínica y la aprobación de un dispositivo médico requieren el juicio de profesionales regulatorios y, según el mercado, un Organismo Notificado o la autoridad sanitaria correspondiente.

## Origen

Este kit no nació como una plantilla. Se **extrajo de una plataforma SaMD Clase B real, en producción** — una aplicación de salud offline-first construida y operada de punta a punta: backend, capa de datos, nube, CI/CD, el DHF regulatorio y un equipo de agentes de IA llevando el trabajo. Los agentes, reglas, workflows y lecciones que ves acá son lo que de verdad sobrevivió al contacto con la producción y la regulación.

Mantenido por [@bryan-basg](https://github.com/bryan-basg). Si te ahorra aprender estas lecciones a las malas, cumplió su trabajo.

## Contribuir

**¿Estás usando este kit — en una clínica, un servicio de radiología, una startup o un curso?** Contanos en [Discussions → Show and tell](https://github.com/bryan-basg/samd-starter-kit/discussions/categories/show-and-tell). Las preguntas van a [Q&A](https://github.com/bryan-basg/samd-starter-kit/discussions/categories/q-a). El uso real es lo que define la próxima versión.

Ver [CONTRIBUTING.es.md](CONTRIBUTING.es.md). Reportes de seguridad: en privado, ver [SECURITY.md](.github/SECURITY.md). Sé amable: [Código de conducta](CODE_OF_CONDUCT.md).

## Licencia

[MIT](LICENSE). Alcance de lo que este kit es y no es: ver [NOTICE.md](NOTICE.md).
