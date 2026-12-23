---
description: Seguir un push hasta producción sana, revisar TODOS los workflows (rojos, programados mudos, alertas graves de Dependabot sin perdón) y diagnosticar uno en rojo. Solo lectura.
argument-hint: '[sha del push a seguir — sin argumento: la foto de todos los flujos]'
---

Vas a vigilar los pipelines de {{PROJECT_NAME}}. **Solo lectura**: relanzar, un segundo push o tocar producción piden el OK de {{OWNER}}.

* **Con un SHA** (después de un push): primero la foto de todos (un rojo viejo no se le carga a este envío), después `python3 .claude/skills/vigilar-pipelines/scripts/pipelines.py --seguir <sha>` con `Monitor`, y con cada despliegue en verde, migraciones, el efecto prometido y los registros de la revisión nueva («sin avisos» con cero líneas = sin tráfico, no prueba nada).
* **Sin argumento** («¿cómo está todo?»): `pipelines.py` y reportá en este orden: 🔇 mudos (peor que un rojo) · 🔴 rojos con racha y causa leída del registro · 🚨 Dependabot graves sin perdón (pintan el semáforo) · el resto en una línea.
* **Un workflow en rojo**: seguí `.claude/skills/vigilar-pipelines/rojo.md` — logs frescos, reproducir barato en local, ¿ambiente o código?

Nada de segundo push hasta que termine el CI. Procedimiento completo: skill `/vigilar-pipelines`.
