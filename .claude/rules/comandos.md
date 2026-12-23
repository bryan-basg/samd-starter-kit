# COMANDOS CORE

> Carga siempre. Guía completa de la suite: `docs/03_software_development_plan/TESTING_TOOLS.md`. **Adaptá los comandos a tu stack real** (`{{FRONTEND_STACK}}` / `{{BACKEND_STACK}}`).

```bash
# Tablero de salud rápido (~1 min, sin OK). Los de backend, con el entorno virtual activo.
mypy .                                     # tipos backend
ruff check app/                            # lint backend
cd frontend && npm run typecheck           # tipos frontend
cd frontend && npm run lint                # lint frontend: usá los mismos flags que el CI (p. ej. --max-warnings=0)

# Desarrollo y tests
cd frontend && npm run dev
cd frontend && npm run test                # suite frontend
pytest -q                                  # suite backend
pytest --cov=app --cov-report=term-missing # cobertura canónica
bash scripts/run_local_ci.sh               # CI local antes de un push (corre las suites: pide OK)

# Escaneos CORTOS: corren SIN OK
bash scripts/run_trivy.sh                  # CVEs de lockfiles + config del Dockerfile (~30 s)
bash scripts/run_semgrep.sh                # SAST (~2 min)

# PESADOS: OK de {{OWNER}} CADA VEZ (orquestacion.md, regla dura 2). También las suites completas de arriba.
bash scripts/run_stryker.sh                # mutación frontend
bash scripts/run_mutmut.sh                 # mutación backend
bash scripts/run_schemathesis.sh           # fuzz de la API contra el contrato OpenAPI
bash scripts/run_zap_dast.sh               # DAST
bash scripts/run_pytest_postgres.sh        # tier de BD real con docker
bash scripts/check_coverage.sh             # suite COMPLETA con cobertura: la del job backend del CI
bash scripts/run_flaky_check.sh            # la suite N veces, para cazar flaky
```

* **Dónde está el corte**: cualquier cosa más larga que el SAST pide OK. Las tandas de agentes también paran y preguntan entre una y otra (skill `/tandas-agentes`).
* **Al terminar una prueba**, cerrá los emuladores y servidores que levantaste y liberá sus puertos.
* Stack local completo con datos sembrados: skill `/arrancar-stack-local`.
