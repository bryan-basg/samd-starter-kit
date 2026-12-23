---
description: Rota un secreto/llave en producción ({{CLOUD_STACK}} → consumidor → redeploy → verificar); para una llave de cifrado de datos sensibles incluye promover la llave nueva y re-cifrar el backlog.
argument-hint: <nombre del secreto, ej. CRON_SECRET | ENCRYPTION_KEY>
---

Rotación de un secreto en producción. **El valor nunca se imprime ni pasa por la sesión**, un slot de llave que ya escribió no se reutiliza, y lo que el clasificador bloquea lo corre {{OWNER}}.

Seguí el procedimiento completo de la skill: `.claude/skills/rotar-secreto-prod/SKILL.md`.

Pedido: $ARGUMENTS
