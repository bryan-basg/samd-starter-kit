---
paths:
  - "app/**/*.py"
  - "alembic/**/*.py"
  - "scripts/**/*.py"
---

# ESTÁNDARES DEL BACKEND (SaMD §5.5)

> Regla de la capa `app/`, `alembic/`, `scripts/`; consecuencia de la Regla 0. Agentes dueños: `backend` (+ `db-architect` para datos y migraciones, `clinical-algorithms` para lógica clínica). **Adaptá los `paths:` y los valores a tu stack** (`{{BACKEND_STACK}}` / `{{DB_STACK}}`): los concretos (pools, tiers, env vars) citan `ruta/archivo.py::símbolo`, no se recopian.

## Identidad y acceso

* **El `user_id` sale solo del token** que decodifica el proveedor de auth, nunca de body, query ni headers propios: es escalada garantizada.
* **IDOR por colisión de ids**: si dos tipos de sujeto (persona y profesional) tienen cada uno su secuencia autoincremental, sus ids se solapan. Un endpoint que filtra por id exige además el tipo concreto (`isinstance` o discriminador), con un test de ids colisionantes que afirme 0 filas o 403.
* **Vínculo no es consentimiento**: exponer datos sensibles de una persona a otra exige consentimiento vigente, verificado explícitamente, porque se puede revocar sin romper el vínculo (GDPR Art. 7.3 / HIPAA).

## Código

* Sin I/O bloqueante en el path de request. Sin `any`; validación de esquemas obligatoria; el type-checker estricto pasa en CI.
* **Errores de API**: mensaje empático y código HTTP correcto; nada de tracebacks, logs, SQL ni nombres de tabla, columna o índice.
* **Cifrado en reposo**: todo campo PII/PHI nuevo va cifrado con AES-256-GCM (o equivalente auditado) desde el primer commit. La clave vive en un gestor de secretos o KMS; nunca hardcodeada ni reusando otra.
* **Variable nueva** en config o leída del entorno: va a `.env.example` (y al del frontend si es suya) con el comentario **en su propia línea**. Detrás del `=` hay lectores que lo toman como VALOR: así una `SECRET_KEY` quedó siendo un texto público.

## Datos, migraciones y despliegue

* **El deploy migra solo**, antes de publicar, y aborta si falla. Tras el deploy, verificá la revisión REAL aplicada en el entorno destino: un CI que migra contra otro motor (SQLite por Postgres) no ve los fallos del de producción.
* **En producción las variables viven en el gestor de secretos**, no en el `.env` del repo. Cuidado con los comandos de deploy que **reemplazan** toda la lista en vez de combinarla.
* **Techo de conexiones**: la suma de TODOS los motores (principal, logs, auditoría, jobs) por el máximo de instancias tiene que ser menor que las conexiones del tier. Cambiar tier, concurrencia o instancias obliga a reevaluarlos juntos.
* **Auditoría**: a la BD van solo las mutaciones (POST/PUT/PATCH/DELETE); las lecturas, a logging estructurado, para no gastar pool. No se revierte sin discutir ese costo.
* **Jobs programados**: scheduler externo a la API (uno embebido se duplica con cada instancia). Si existe el embebido, viene apagado por defecto y se enciende solo en local.
