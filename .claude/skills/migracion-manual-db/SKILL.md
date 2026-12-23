---
name: migracion-manual-db
description: Aplica una migración de esquema MANUAL contra la base de datos de producción desde local (túnel/proxy al motor gestionado + driver síncrono + comando de migración). Úsala cuando haya que correr un paso de migración diferido, una recuperación, o una rotación de claves/re-cifrado de datos sensibles fuera del deploy automático — nunca como reemplazo del flujo normal de migración en el pipeline.
---

# migracion-manual-db — migración manual contra producción

Aplica una migración a la BD de producción de {{PROJECT_NAME}} ({{DB_STACK}} sobre {{CLOUD_STACK}}) desde local. **Es la excepción**: solo pasos diferidos, recuperación o rotación de claves y re-cifrado. Lo normal es que migre el deploy.

## Datos de conexión (completalos)

- Instancia: `<proyecto>:<región>:<instancia>` · secreto de conexión: `DATABASE_URL`
- Binarios: el proxy de tu nube (p. ej. `cloud-sql-proxy`) y `venv/bin/alembic`

**Por qué se reescribe la URL**: la de producción suele traer un driver **asíncrono** (la herramienta de migración es síncrona y falla con «missing greenlet») y un **socket de la nube** que en local no existe.

## Antes de aplicar: ¿qué hay pendiente, y cifra datos?

El `.env` local no tiene las llaves de producción, y en desarrollo el cifrado suele caer a una llave de reemplazo: una migración que **escriba** columnas cifradas dejaría datos ilegibles, sin ningún error.

1. Con el túnel arriba, `alembic current` y `alembic heads`. Sin diferencia, **no corras `upgrade`**.
2. Leé las pendientes: ¿alguna escribe datos cifrados?
3. **Si alguna lo hace, no uses el `.env` local.** Hacen falta **el entorno de producción** (la variable que lo declara, no solo las llaves) y las llaves vivas, en las mismas versiones que el deploy, puestas por {{OWNER}} sin imprimirlas (`/rotar-secreto-prod`). Sin eso, no se aplica. Prohibido copiar llaves de producción al `.env`.
4. Aplicá hasta una **revisión explícita**; `head` solo si {{OWNER}} lo pidió.

## Procedimiento

```bash
# 1) Proxy en segundo plano, en un puerto distinto al de tu BD local
<binario-proxy-de-tu-nube> --port=5433 <proyecto>:<región>:<instancia> &
PROXY_PID=$!

# 2) Esperar el puerto
until ss -tln | grep -q ':5433 '; do sleep 0.3; done

# 3) URL con driver síncrono + TCP, y aplicar
cd "<ruta-del-repo>"
export DATABASE_URL=$(<comando-de-tu-gestor-de-secretos> access latest --secret=DATABASE_URL | python3 -c "
import sys, re
v = sys.stdin.read().strip()
m = re.match(r'postgresql\+asyncpg://([^:]+):([^@]+)@/([^?]+)\?host=', v)
print(f'postgresql+psycopg2://{m.group(1)}:{m.group(2)}@127.0.0.1:5433/{m.group(3)}')
")
venv/bin/alembic current
venv/bin/alembic upgrade <revisión-objetivo>   # ver «Antes de aplicar»
venv/bin/alembic current                       # confirmar la aplicada

# 4) Cerrar el proxy
kill "$PROXY_PID"
```

## Reglas duras

- **El proxy se cierra SIEMPRE, por su PID**, nunca por nombre: `pkill` se lleva los túneles de otras ventanas.
- **El verde de la migración en el CI no alcanza** si usa otro motor (SQLite por Postgres): cuenta la revisión real en el destino.
- Migración destructiva o que reescribe filas: backup antes.
