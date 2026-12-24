<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/social-preview-dark.png">
  <img src=".github/social-preview.png" alt="SaMD Starter Kit — Software as a Medical Device. Logo: a health cross assembled from software modules around a terminal, with one empty module for your app" width="820">
</picture>

### A starter kit to build Software as a Medical Device (SaMD) with a team of AI agents.

**13 agents · 24 skills · 50+ DHF documents · 16 CI workflows**

[![Version](https://img.shields.io/badge/version-2.1.2-informational.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CI](https://github.com/bryan-basg/samd-starter-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/bryan-basg/samd-starter-kit/actions/workflows/ci.yml)
[![Security Audit](https://github.com/bryan-basg/samd-starter-kit/actions/workflows/security-audit.yml/badge.svg)](https://github.com/bryan-basg/samd-starter-kit/actions/workflows/security-audit.yml)
[![IEC 62304](https://img.shields.io/badge/IEC%2062304-software%20lifecycle-blue)](docs/07_regulatory_and_compliance/SOFTWARE_SAFETY_CLASSIFICATION.md)
[![ISO 14971](https://img.shields.io/badge/ISO%2014971-risk%20management-blue)](docs/07_regulatory_and_compliance/ISO_14971_RISK_MATRIX.md)
[![Built with Claude Code](https://img.shields.io/badge/built%20with-Claude%20Code-8A2BE2)](https://claude.com/claude-code)

**English · [Español](README.es.md)**

[Quickstart](#60-second-quickstart) · [Getting started](GETTING_STARTED.md) · [Docs site](https://bryan-basg.github.io/samd-starter-kit/) · [The 13 agents](#the-13-agent-team) · [Worked example](examples/auralog/) · [Discussions](https://github.com/bryan-basg/samd-starter-kit/discussions) · [Contributing](CONTRIBUTING.md)

</div>

---

This kit distills the experience of a real SaMD Class B project: a team of specialized AI agents, the compliance ruleset, multi-agent workflows, the persistent memory structure, and a complete regulatory Design History File (DHF) — all generalized into ready-to-adapt templates.

This repository is **not an application**. It is the **scaffolding and methodology** so that you (and your AI coding agent, such as Claude Code) can start a SaMD from scratch without reinventing the compliance, testing, and traceability process that **IEC 62304 + ISO 14971** demand.

## 60-second quickstart

**You need:** [Git](https://git-scm.com), [Claude Code](https://claude.com/claude-code), Python 3.12 and Node ≥ 24 (for the runnable skeleton). Docker is optional (real-Postgres test tier, `Dockerfile`, `docker-compose.yml`).

```bash
git clone https://github.com/bryan-basg/samd-starter-kit my-medical-device
cd my-medical-device
rm -rf .git && git init -b main   # run ONLY inside the new folder: starts your own history
bash scripts/init_kit.sh          # interactive & re-runnable: fills the {{...}} placeholders
```

> [!TIP]
> **Then open [`GETTING_STARTED.md`](GETTING_STARTED.md)** — the guided path: classify your software (A/B/C), fill the four foundation documents in order, wire your stack, and learn the daily loop with the agent team. It tells you which of the 50+ documents actually apply to *your* class, so you don't drown in templates.

> [!NOTE]
> **Language.** This README and `GETTING_STARTED.md` are in English, but the agent ruleset (`CLAUDE.md`, `.claude/`), the DHF templates and the field notes are written in **Spanish**, the language of the project they were extracted from. The language the agent uses when talking to you is set by the `{{CHAT_LANG}}` placeholder in `init_kit.sh`. Translations of the rules and templates are a welcome contribution.

> [!TIP]
> **Want to hear about new versions?** A star or a fork won't notify you. At the top of this page, choose **Watch → Custom → Releases** and GitHub will notify you of each release, nothing else. If you used the quickstart, your copy is no longer linked to this repo: see what changed in the [releases](https://github.com/bryan-basg/samd-starter-kit/releases) or the [`CHANGELOG`](CHANGELOG.md), and bring over what you need.

## What you get on day one

- **A skeleton that refuses to run unsafely.** It won't start with public or weak secrets, and no unhandled error writes user data to the server log.
- **Gates that fail when they didn't look.** Coverage, doc links, code citations, placeholders, translations and the SBOM go red on an empty scan; tests pin every CI step so none can be switched off silently.
- **Traceability that resolves.** Every requirement cites code and a test by name, and CI checks that both exist today.
- **Clinical UX guardians.** Text contrast, control borders, flat design and reduced motion are tested, not just documented.
- **Controls that don't depend on the AI remembering.** Hooks stop subagents from running heavy processes on your machine and log every change to a clinical module, whether it came from the editor or the terminal.

## Who is this for?

- **A solo founder or startup** building health software who doesn't want to discover regulatory compliance the hard way.
- **A medtech / medical-device company** that wants a ready process scaffold (IEC 62304 + ISO 14971) with traceability by design.
- **Teams working with AI agents** (Claude Code) who want a crew of specialists with the SaMD rules pre-loaded.

## What's inside

| Piece | Path | What it is |
|---|---|---|
| **Agent ruleset** | `CLAUDE.md` | The **core**: "Rule 0" (SaMD is the absolute priority) + how the agent works, empathy, boy scout, impact analysis and block closure. |
| **Per-layer rules** | `.claude/rules/` | The rest of the ruleset: five **path-scoped** rules (backend, clinical UX, testing, CI, docs) that load only when that layer is touched, plus two cross-cutting ones (hard execution rules, commands). What only the main session needs lives in the output style `.claude/output-styles/orquestador.md`. |
| **Team of 13 agents** | `.claude/agents/` | Per-layer specialists — see [the team](#the-13-agent-team). |
| **Skills & commands** | `.claude/skills/`, `.claude/commands/` | 24 reusable procedures, e.g. `/samd-trace` (impact analysis before declaring anything "fixed"), `/ola-mutation`, `/cierre-bloque`, `/tandas-agentes` (several agents without drift or runaway cost), `/trabajo-diurno` and `/trabajo-nocturno` (the working day with you present, and the unattended night), `/vigilar-pipelines` (follow a push to healthy production and catch red, silent scheduled and Dependabot-critical workflows), `/investigar` (evidence from scientific or official sources, refuted and cited in APA 7 from the DOI), `/coordinar-ventanas` and `/limpiar-copias` (several sessions on one repo without collisions or lost work), `/mensajes-al-usuario` (what a person reads when something fails), `/revision-visual`. |
| **Mechanical hooks** | `.claude/settings.json`, `.claude/scripts/` | Guardrails that don't depend on the agent remembering: a `PreToolUse` lock stops a **subagent** from running the full suite or a heavy process (mutation, fuzz, E2E) on your machine, and the **clinical watcher** (`PostToolUse`) checks what changed on disk after every edit *or terminal command*, logs each change to a clinical/critical module (local file, outside git), reminds the agent of the traceability it owes and hands it the layer's rules when the layer was touched from the terminal. If the watcher fails, it says so. A third lock **asks you** before anyone loosens a quality control (lint, type, coverage or mutation config) and **denies** it to a subagent: the fix is the code, not a lower bar. Two more: one blocks `pgrep -f`/`pkill -f` waits that match themselves and never end, and one records who interrupted a turn. |
| **Multi-agent workflow** | `.claude/workflows/` | `samd-review`: diff review across risk dimensions with adversarial verification. |
| **Development protocol** | `.agents/workflows/` | Agent-agnostic mirror of the stable process. |
| **Memory** | `memory/MEMORY.md` | The agent's persistent memory structure. |
| **Example RFCs** | `docs/05_design_decisions/RFC-001..003` | Three real SaMD decisions already written (encryption at rest, JWT-only identity, external scheduler). |
| **Design History File** | `docs/` | 50+ regulatory & process templates: ISO 14971, SaMD traceability, IEC 62304 plan, safety classification, SOUP, clinical evaluation/validation, post-market, IFU, user docs, privacy, runbooks. Also published as a [docs site](https://bryan-basg.github.io/samd-starter-kit/). |
| **Working CI/CD** | `.github/workflows/` | 16 workflows — 11 inheritable gates (CI, security via Trivy+Semgrep, mutation via Stryker, API fuzz via schemathesis, DAST via OWASP ZAP, SBOM, Postgres tier, OpenAPI contract-drift, project-state audit, stale PRs, deploy template) + 5 kit-maintenance (docs, quality gates, placeholder guard, release, red-`main` alert). Reference stack: React+TS / Python+FastAPI. |
| **Runnable skeleton** | `app/` · `frontend/` · `tests/` | A minimal FastAPI + React/TS example wiring the hard rules (token-only identity, AES-256-GCM at rest, fail-safe, flat accessible UI). Runs with zero infra and ships with its own tests (`pytest`, `vitest`) that CI runs on every push. Delete it when you bring your own app. |
| **Worked examples** | `examples/auralog/` · `examples/dosificta/` | Two fictional devices with their DHF filled in: AuraLog (Class B) and DosiFicta (Class C, an insulin-dose calculator — shows what the developer does differently when a bug can kill). |

## How the pieces fit together

```mermaid
flowchart TB
    RULES["CLAUDE.md<br/>the ruleset · Rule 0"]
    AGENTS[".claude/agents/<br/>13 layer specialists"]
    WF[".claude/workflows/<br/>samd-review"]
    CODE["app/ · frontend/ · tests/<br/>your application"]
    DHF["docs/<br/>Design History File"]
    CI[".github/workflows/<br/>CI gates"]
    RULES --> AGENTS
    AGENTS -->|build| CODE
    AGENTS -->|record traceability| DHF
    WF -->|adversarial review| CODE
    CODE --> CI
    DHF --> CI
    style RULES fill:#1F6FC6,color:#fff
```

The ruleset configures the agents; the agents build your code **and** keep the DHF in sync; the review workflow and CI are the gates. New here? Start with **[`GETTING_STARTED.md`](GETTING_STARTED.md)**.

## The idea: compliance by design, not as a separate sprint

The core rule is **Rule 0**: *every technical decision is subordinate to SaMD compliance*. In practice, four habits the agent team enforces on its own:

1. **Mandatory traceability** (§5.1/§5.7): every clinical/schema/security change is recorded in the DHF in the same PR.
2. **Demonstrable verification** (§5.7): nothing is declared "green" without running the linked tests and reporting numbers.
3. **Explicit fail-safe** (ISO 14971): when something fails, it degrades safely and predictably — never silently.
4. **Impact analysis before fixing** (§7.4): a bug is fixed after reviewing ALL consumers of the symbol, not just the file where it was reported.

And a handful of **hard rules** that a better model does not override:

- No one commits or pushes without the owner's explicit OK.
- The mutation engine never runs in parallel with agents writing tests.
- Adversarial verification is mandatory on clinical/security findings before acting.
- Identity comes only from the token (JWT-only) — never `user_id` from the client.
- Errors never expose tracebacks to the user — empathetic messages + correct HTTP code.

## The 13-agent team

<details>
<summary><b>See what each agent covers</b> (13 specialists, one per layer)</summary>

| Agent | Layer | Use it for |
|---|---|---|
| `backend` | API + logic | Routers, services, schemas, auth, audit, resilience fuses, tests. |
| `clinical-algorithms` | Clinical (SaMD core) | Validated scales and questionnaires, scoring and severity bands, crisis network, clinical PHI, idempotency. |
| `frontend` | UI + client | Components, hooks, DAOs, offline-first sync, UI tests, mutation, neuro-UX. |
| `db-architect` | Data | Schemas, migrations, connection pool, at-rest encryption, access rules. |
| `cloud-ops` | Platform | Compute, managed DB, scheduler, secret manager, hosting, CI/CD, deploys. |
| `qa-mutation` | Testing | Mutation testing waves, mutant killers, scoped configs, score ratchet. |
| `e2e-integration` | E2E testing | End-to-end flows, harness and per-worker user seeding, smoke/regression workflows, environmental flaky triage. |
| `security-samd` | Security | SAST (Trivy+Semgrep+fuzz), encryption, key management, JWT-only, audit. |
| `samd-audit-trace` | Regulatory (audits) | Audits a changeset against IEC 62304 §5.1/§5.7 + ISO 14971. Reports gaps. |
| `docs-dhf` | Regulatory (writes) | Materializes DHF updates: Master Map, risk matrix, traceability, RFCs. |
| `i18n-translations` | i18n | Locales across all languages, key parity, anti "copied-untranslated" auditing, pre-certification clinical glossary. |
| `mobile-native` | Mobile | Packaging the web client as a native app (Capacitor/RN/equiv.), native plugins/auth/storage, push, build/sign/distribution. |
| `investigador-evidencia` | External evidence | "What does the evidence say about X?": scientific or official sources, newest first, APA 7 citations. Read-only: it cannot write files; `docs-dhf` writes what it proposes. |

</details>

## Field notes & methodology

The kit isn't only templates — it carries the **hard-won experience** behind them. These are based on real production incidents, generalized (no product specifics):

<details>
<summary><b>Read the four field notes</b></summary>

- **[Startup discipline](docs/09_engineering_experience/STARTUP_DISCIPLINE.md)** — what to prioritize in the first days: compliance before code, memory and shipping discipline, avoiding over-building before validation, empathetic UX as a clinical decision.
- **[Production lessons](docs/09_engineering_experience/PRODUCTION_LESSONS.md)** — what broke in production and what we learned: pool exhaustion masquerading as auth failures, the migration "green" that lies, env-var footguns, offline-first discipline, mutation tests as contracts.
- **[Reference architecture](docs/09_engineering_experience/REFERENCE_ARCHITECTURE.md)** — the hybrid offline-first pattern (client + API + transactional DB + cloud) with the *why* behind each decision and when **not** to use it.
- **[The "Engineers' Table" method](docs/09_engineering_experience/MULTI_AGENT_ENGINEERING_METHOD.md)** — orchestrating a team of AI agents on a regulated codebase without losing coherence: the anti-drift protocol, adversarial verification, and the hard rules a better model doesn't override.

</details>

## Standards covered

IEC 62304 (medical software lifecycle) · ISO 14971 (risk management) · ISO 13485 (QMS) · IEC 62366 (usability) · WCAG 2.1 AA (accessibility) · GDPR + HIPAA (health data privacy/security).

## What this is NOT

> [!IMPORTANT]
> This kit is a **process scaffold**, not regulatory advice and not a guarantee of certification. Safety classification, clinical evidence, and approval of a medical device require the judgment of regulatory professionals and, depending on the market, a Notified Body or the relevant health authority.

## Origin

This kit didn't start as a template. It was **extracted from a real, in-production Class B SaMD platform** — an offline-first health application built and operated end to end: backend, data layer, cloud, CI/CD, the regulatory DHF, and a team of AI agents driving the work. The agents, rules, workflows and lessons here are what actually survived contact with production and regulation.

Maintained by [@bryan-basg](https://github.com/bryan-basg). If it saves you from learning these lessons the hard way, it did its job.

## Contributing

**Using this kit — in a clinic, a radiology department, a startup or a course?** Tell us in [Discussions → Show and tell](https://github.com/bryan-basg/samd-starter-kit/discussions/categories/show-and-tell). Questions go to [Q&A](https://github.com/bryan-basg/samd-starter-kit/discussions/categories/q-a). Real-world feedback is what shapes the next version.

See [CONTRIBUTING.md](CONTRIBUTING.md). Security reports: privately, see [SECURITY.md](.github/SECURITY.md). Be kind: [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[MIT](LICENSE). Built distilling the experience of a real Class B SaMD project. Scope of what this kit is and is not: see [NOTICE.md](NOTICE.md).
