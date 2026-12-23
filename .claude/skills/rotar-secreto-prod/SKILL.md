---
name: rotar-secreto-prod
description: Rota un secreto/llave en producción ({{CLOUD_STACK}} → consumidor → redeploy → verificar); para una llave de cifrado de datos sensibles incluye promover la llave nueva y re-cifrar el backlog. Úsala cuando el usuario pida rotar, renovar o "cambiar" un secreto/API key/llave de cifrado que ya vive en el gestor de secretos de producción, cuando un secreto quedó expuesto en una salida de agente o log, o cuando toque endurecer un cron/scheduler que hoy usa un secreto compartido en texto plano.
---

# rotar-secreto-prod — Rotación de un secreto en producción

Base: la plataforma cloud lee los secretos desde su gestor de secretos y SÓLO al arrancar el contenedor/proceso (no en caliente), así que rotar sin redeploy no cambia nada en prod. La lista de secretos consumidos por el backend vive en el workflow/manifiesto de deploy del backend (variables típicas: cadena de conexión a base de datos, llave de firma de sesión, credenciales de proveedores externos, llaves de cifrado en reposo).

## Cuándo usarla

- El usuario pide rotar, renovar o reemplazar un secreto/API key/llave de cifrado que ya está vivo en el gestor de secretos de {{CLOUD_STACK}}.
- Un secreto quedó visible en la salida de una sesión de agente, un log o un commit.
- Se necesita promover una llave de cifrado de datos sensibles (ej. `ENCRYPTION_KEY`) y re-cifrar el backlog viejo.
- Se va a migrar un cron/scheduler de un secreto compartido en texto plano a un mecanismo de autenticación más fuerte.

## Gotcha de permisos

El clasificador NO deja a Claude correr el comando que sube una nueva versión de un secreto vivo al gestor de secretos (ni con OK verbal), ni el primer push/redeploy post-OK vago. Pedile a {{OWNER}} el comando con `!` directamente para esos pasos.

## Receta genérica (secreto simple, p.ej. un secreto compartido de un cron) — ~30 min, cero código

El ORDEN importa (hay ventana de error de autenticación si te equivocás):

1. **Nueva versión en el gestor de secretos de {{CLOUD_STACK}}**:
   lo corre {{OWNER}} **en su propia terminal**, sin que el valor pase por la sesión del agente ni por el historial. Equivalente a `read -rs V && [ -n "$V" ] && printf %s "$V" | gcloud secrets versions add <NOMBRE> --data-file=-; unset V` (pega el valor cuando `read` lo pide; no se ve en pantalla). No con `!`: ahí `read` no recibe el teclado, y sin la guarda `[ -n … ]` subiría un secreto vacío. Nunca `echo -n "<valor>"`: queda en el historial.
2. **Actualizar el consumidor** si el valor viaja también fuera del gestor de secretos. Ej. un cron/scheduler externo que manda un header con el secreto en texto plano en la config del job (limitación estructural común en schedulers gestionados) → actualizar esa config con el comando equivalente. Hacerlo ANTES del redeploy o coordinar en la misma ventana.
3. **Forzar reload del servicio** (los secretos sólo se leen al arrancar):
   comando equivalente a `gcloud run services update <servicio> --region=<region> --update-env-vars=RESTART_TRIGGER=$(date +%s)`
   (o re-run del workflow de deploy del backend).
4. **Verificar SIN imprimir el valor**: listar las versiones (`gcloud secrets versions list <NOMBRE> --limit=3` o equivalente: la nueva figura habilitada) + health check 200 + el flujo que usa el secreto responde OK. Si hay que comparar contra el consumidor, una huella corta (`… access latest --secret=<NOMBRE> | sha256sum | cut -c1-8`) que corre {{OWNER}} con `!`.

## Receta llave de cifrado de datos sensibles — rotación versionada

> ⛔ **Un slot que ya escribió está CONGELADO.** Si en producción hay datos cifrados con `v2`, el material de `v2` no se cambia nunca más: poner una llave nueva en el mismo secreto o en la misma variable deja ilegible todo lo escrito con la anterior. **Cada rotación estrena una versión y un secreto nuevos** (`v3`, `v4`…). Antes de empezar, comprobá en el manifiesto de deploy qué versiones están vivas y cuál escribe: una receta que dice «la nueva es v3» caduca el día que se ejecuta.
>
> ⛔ **Toda llave de datos sensibles va fijada a una versión explícita del gestor**, nunca a `latest`, y con la **misma** versión en el servicio y en el job de migraciones: un job con otra llave deja datos huérfanos que el health check no ve.

Si el sistema soporta rotación versionada (blobs con prefijo de versión, ej. `v2:`, registry de llaves legacy vs nueva en el servicio de cifrado, script de re-cifrado idempotente con dry-run por default), la secuencia es:

0. **Desplegá primero el código que conoce la versión nueva**, sin la llave todavía, y esperá a que todo el tráfico esté en esa revisión: mientras la llave no exista, se sigue escribiendo con la anterior.
1. **{{OWNER}} promueve la llave nueva en un secreto DEDICADO y NUEVO** (comando con `!`, el clasificador bloquea esto):
   comando equivalente a `openssl rand -base64 48 | tr -d '\n' | gcloud secrets versions add <NOMBRE_LLAVE_NUEVA> --data-file=-`
   (**sin tocar los secretos de las versiones anteriores**: son los que descifran lo ya escrito).
2. **Mapeala al servicio Y al job de migraciones en el mismo paso**, fijada a su versión y con la variante aditiva del comando; añadila también al manifiesto de deploy, o el próximo deploy la borra.
3. **Verificar**: health 200 + login + una pantalla/endpoint que lea datos cifrados (= cada versión descifra con su llave), sin avisos de desajuste entre versión y llave en los registros, y confirmando que ningún job corrió en la ventana con otra llave.
4. **Re-cifrar el backlog** (blobs viejos siguen cifrados con la llave vieja): vía conexión directa a la base de datos con las env vars de prod (**todas** las llaves vivas, entorno=producción, cadena de conexión apuntando al proxy/túnel seguro):
   revisar que el script apunte a la versión nueva como destino, correrlo en modo dry-run → revisar números → en modo aplicar.
5. **Cuando el backlog viejo llegue a 0**: retirar la variable de llave legacy (decisión aparte, no urgente) y cerrar la deuda técnica correspondiente en tu documento de deuda técnica (cualquier warning de "llave de cifrado igual a otra llave de propósito distinto" en la config debería desaparecer solo).

## Reglas duras

- Rotar SIEMPRE termina en redeploy/restart; sin eso, prod sigue con el valor viejo aunque el gestor de secretos esté actualizado. Avisar a {{OWNER}} del restart.
- El comando de actualizar variables de entorno de tu plataforma cloud puede REEMPLAZAR toda la lista en vez de mezclar; usar siempre la variante aditiva/update, nunca la que reemplaza todo.
- Un secreto que quedó visible en la salida de una sesión de agente conviene rotarlo. Por eso ningún paso de esta receta imprime el valor.
- Para endpoints/flujos clínicos (ej. un cron que dispara notificaciones): si migrás de un secreto compartido a un mecanismo de autenticación más fuerte (ej. tokens firmados por la plataforma en vez de un header estático), es cambio de flujo de seguridad → verificación adversarial + tests + trazabilidad + ventana de doble-validación. Cambio destructivo → OK explícito de {{OWNER}}.
