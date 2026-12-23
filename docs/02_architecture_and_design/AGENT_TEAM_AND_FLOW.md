# Equipo de agentes y flujo SaMD

> Plantilla del SaMD Starter Kit. Este documento es la **vista de conjunto** de cómo
> trabaja el kit: quién hace qué (el equipo de 13 agentes, organizado por capa) y bajo
> qué ciclo lo hace (el flujo SaMD gobernado por la **Regla 0**). Fuente de verdad de
> los agentes: `.claude/output-styles/orquestador.md` §2 y `.claude/agents/`; el **core** del reglamento
> es [`CLAUDE.md`](https://github.com/bryan-basg/samd-starter-kit/blob/main/CLAUDE.md).
> Fuente de verdad del ciclo: el
> [Plan de Desarrollo de Software](../03_software_development_plan/SOFTWARE_DEVELOPMENT_PLAN.md).

---

## 1. El equipo de 13 agentes, por capa

El kit reparte el trabajo en **especialistas por capa**: cada agente carga las reglas
SaMD de su capa y trabaja aislado del contexto de las demás (consecuencia de IEC 62304
§7.4 análisis de impacto + §5.7 verificación). Cuando una tarea encaja claramente en una
capa, se delega al especialista en vez de trabajar "a mano alzada".

```mermaid
flowchart TB
    RULES["CLAUDE.md · Regla 0<br/>el cumplimiento SaMD manda"]

    subgraph BUILD["Capas de construcción"]
        direction LR
        subgraph L_DATA["Datos"]
            DB["db-architect<br/><small>schemas · migraciones · pool<br/>cifrado en reposo</small>"]
        end
        subgraph L_API["API + lógica"]
            BE["backend<br/><small>routers · services · auth<br/>audit · fusibles · scheduler</small>"]
        end
        subgraph L_CLIN["Clínico (núcleo SaMD)"]
            CLIN["clinical-algorithms<br/><small>escalas · scoring · bandas<br/>red de crisis · PHI clínica</small>"]
        end
        subgraph L_UI["UI + cliente"]
            FE["frontend<br/><small>componentes · hooks · DAOs<br/>offline-first · neuro-UX</small>"]
        end
        subgraph L_PLAT["Plataforma"]
            CO["cloud-ops<br/><small>compute · BD gestionada<br/>secretos · CI/CD · deploys</small>"]
        end
        subgraph L_NATIVE["Nativo móvil"]
            MN["mobile-native<br/><small>empaquetado nativo · push<br/>build · firma · distribución</small>"]
        end
    end

    subgraph QUALITY["Capas de calidad y cumplimiento"]
        direction LR
        subgraph L_TEST["Testing / mutation"]
            QA["qa-mutation<br/><small>olas de mutation · killers<br/>ratchet de score</small>"]
            E2E["e2e-integration<br/><small>flujos de punta a punta<br/>harness · triage de flaky</small>"]
        end
        subgraph L_SEC["Seguridad regulatoria"]
            SEC["security-samd<br/><small>SAST · cifrado · JWT-only<br/>pentest vs OpenAPI</small>"]
        end
        subgraph L_I18N["Internacionalización"]
            I18N["i18n-translations<br/><small>locales · paridad · plurales<br/>glosario pre-certificación</small>"]
        end
        subgraph L_REG["Regulatorio (DHF)"]
            AUDIT["samd-audit-trace<br/><small>AUDITA el changeset<br/>detecta gaps</small>"]
            DOCS["docs-dhf<br/><small>ESCRIBE los updates<br/>Master Map · matrices · RFCs</small>"]
            INV["investigador-evidencia<br/><small>BUSCA evidencia externa<br/>fuentes oficiales · APA 7</small>"]
        end
    end

    RULES --> BUILD
    RULES --> QUALITY
    BUILD -. "verifica / endurece" .-> QUALITY
    AUDIT -. "reporta gaps a" .-> DOCS
    INV -. "propone fichas a" .-> DOCS

    style RULES fill:#0d9488,color:#fff
    style L_REG fill:#fef3c7
    style L_CLIN fill:#fee2e2
```

**Cómo leer el diagrama.** La **Regla 0** configura a todos los agentes: ninguna capa
queda fuera del cumplimiento. Las **capas de construcción** (Datos, API, Clínico, UI,
Plataforma, Nativo) producen el software; las **capas de calidad y cumplimiento**
(Testing, Seguridad, i18n, Regulatorio) lo verifican, lo endurecen y dejan trazabilidad.
La capa **Clínica** va resaltada a propósito: es el núcleo "dispositivo médico", donde un
error no es un bug sino un riesgo clínico (ISO 14971). Dentro de la capa
Regulatoria hay una división deliberada: `samd-audit-trace` **audita** (detecta qué falta,
no lo escribe) y `docs-dhf` **materializa** esos updates en el DHF. Es la misma separación
auditor/redactor que exige un sistema de gestión de calidad. `investigador-evidencia`
sigue la misma lógica hacia afuera: **busca** evidencia científica u oficial y propone
fichas, pero no puede escribir archivos (sus herramientas no lo permiten); las escribe `docs-dhf`.

| Agente | Capa | Se invoca cuando la tarea es sobre… |
|---|---|---|
| `db-architect` | Datos | Schemas, migraciones, pool de conexiones, cifrado en reposo, performance de queries. |
| `backend` | API + lógica | Routers, services, schemas, auth, audit middleware, fusibles de resiliencia, scheduler, tests. |
| `clinical-algorithms` | Clínico (núcleo SaMD) | Escalas y cuestionarios validados, scoring y bandas de severidad, red de crisis, PHI clínica cifrada, idempotencia. |
| `frontend` | UI + cliente | Componentes, hooks, DAOs HTTP, sync offline-first, cache, tests de UI, mutation, neuro-UX. |
| `cloud-ops` | Plataforma | Compute, BD gestionada, scheduler, gestor de secretos, hosting, CI/CD, deploys, monitoring. |
| `mobile-native` | Nativo móvil | Empaquetado del cliente web en app nativa, plugins nativos, push, build/firma/distribución. |
| `qa-mutation` | Testing / mutation | Olas de mutation testing, killers de mutantes, configs scoped, ratchet de score. |
| `e2e-integration` | Testing E2E / integración | Flujos de punta a punta, harness y sembrado de usuarios, workflows de humo/regresión, triage de flaky ambiental. |
| `security-samd` | Seguridad regulatoria | SAST, cifrado, gestión de claves, JWT-only, audit sin PII, pentest contra el contrato OpenAPI. |
| `i18n-translations` | Internacionalización | Locales en todos los idiomas, paridad, plurales, glosario clínico pre-certificación. |
| `samd-audit-trace` | Regulatorio (audita) | Auditar un changeset contra IEC 62304 §5.1/§5.7 + ISO 14971 antes de cerrar fase/PR. |
| `docs-dhf` | Regulatorio (escribe) | Materializar updates en Master Map, matrices de riesgo y trazabilidad, RFCs. Corre el link-checker. |
| `investigador-evidencia` | Regulatorio (evidencia externa) | Evidencia científica u oficial y reciente para una cifra o decisión (skill `/investigar`), citas APA 7. Solo lee y busca. |

> La frontera de cada agente la fija la `description` de su archivo en `.claude/agents/`; esta tabla la
> resume. Si agregás, quitás o re-asignás un agente, actualizá **ambas** en la misma pasada (anti-drift
> de la fuente de verdad). El criterio para crear un agente nuevo —los **3 síes rotundos**— y las
> reglas A-F de diseño de equipo viven en el estilo `.claude/output-styles/orquestador.md`, §2.

---

## 2. El flujo SaMD bajo la Regla 0

Todo cambio se subordina al cumplimiento SaMD. El ciclo no es lineal "y listo": es un
**lazo cerrado** que parte del uso previsto y vuelve a él a través de la trazabilidad.

```mermaid
flowchart TD
    IU["Uso previsto<br/><small>qué afirma y qué NO afirma el software</small>"]
    CLASS{"Clasificación SaMD<br/>Clase A / B / C<br/><small>IEC 62304 §4.3</small>"}
    RISK["Gestión de riesgo<br/><small>ISO 14971 · matriz de riesgo<br/>fail-safe explícito por módulo</small>"]
    DEV["Desarrollo<br/><small>el agente de la capa construye</small>"]
    IMPACT["Análisis de impacto<br/><small>§7.4 · revisar TODOS los<br/>consumidores del símbolo</small>"]
    VERIF["Verificación<br/><small>§5.7 · tests vinculados corridos<br/>+ números reportados</small>"]
    DHF["DHF / Trazabilidad<br/><small>§5.1 · Master Map · matrices<br/>deuda técnica · RFCs</small>"]
    GATE{"¿Auditoría de<br/>trazabilidad OK?"}

    IU --> CLASS
    CLASS -->|"fija el rigor exigido"| RISK
    RISK --> DEV
    DEV --> IMPACT
    IMPACT --> VERIF
    VERIF -->|"verde demostrable"| DHF
    DHF --> GATE
    GATE -->|"sí · se cierra el cambio"| IU
    GATE -->|"no · faltan updates DHF"| DHF
    VERIF -->|"rojo · degradación segura"| DEV

    style IU fill:#0d9488,color:#fff
    style GATE fill:#fef3c7
    style RISK fill:#fee2e2
```

**Cómo leer el flujo.**

1. **Uso previsto → Clasificación (Clase A/B/C).** La declaración de uso previsto es la
   que fija la clase, y la clase fija *cuánto rigor* exige cada actividad. Más detalle en
   [Software Safety Classification](../07_regulatory_and_compliance/SOFTWARE_SAFETY_CLASSIFICATION.md).
2. **Gestión de riesgo (ISO 14971).** Antes de construir, cada módulo con impacto en la
   persona usuaria recibe su análisis de riesgo y su **fail-safe explícito**: cuando algo
   falla, degrada de forma segura y visible, nunca en silencio. Ver
   [ISO 14971 Risk Matrix](../07_regulatory_and_compliance/ISO_14971_RISK_MATRIX.md).
3. **Desarrollo → Análisis de impacto (§7.4).** Un cambio no termina en el archivo donde
   se tocó: se revisan **todos** los consumidores del símbolo modificado (búsqueda global).
4. **Verificación (§5.7).** Nada se declara "verde" sin correr los tests vinculados y
   **reportar los números**. Si la verificación da rojo, el sistema vuelve a desarrollo con
   degradación segura — no se avanza con un fallo silencioso.
5. **DHF / Trazabilidad (§5.1) → puerta de auditoría.** El cambio recién se cierra cuando
   la trazabilidad está reflejada (Master Map, matrices de riesgo y trazabilidad, deuda
   técnica, RFCs) y la auditoría lo confirma. El lazo vuelve al uso previsto: ningún cambio
   puede expandir lo que el software afirma más allá de su clasificación.

> **Glosario pre-certificación.** Mientras la certificación esté pendiente, el producto se
> describe como una herramienta que ofrece **valoraciones** para **profesionales**, sin
> afirmar una función de dispositivo médico aún no certificada. Este documento describe el
> *proceso de ingeniería*, no un claim clínico.

---

**Navegación:** [Índice del DHF](../README.md) · [Master Map](../00_master/MASTER_MAP.md) · [Visión de Arquitectura](./ARCHITECTURE_OVERVIEW.md) · [Plan de Desarrollo](../03_software_development_plan/SOFTWARE_DEVELOPMENT_PLAN.md)
