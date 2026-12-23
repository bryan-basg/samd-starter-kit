---
name: rotar-secreto-prod
description: Rota un secreto/llave en producción ({{CLOUD_STACK}} → consumidor → redeploy → verificar); para una llave de cifrado de datos sensibles incluye promover la llave nueva y re-cifrar el backlog. Úsala cuando el usuario pida rotar, renovar o "cambiar" un secreto/API key/llave de cifrado que ya vive en el gestor de secretos de producción, cuando un secreto quedó expuesto en una salida de agente o log, o cuando toque endurecer un cron/scheduler que hoy usa un secreto compartido en texto plano.
---

# rotar-secreto-prod — rotar un secreto en producción

El servicio lee los secretos **solo al arrancar**: rotar sin redeploy no cambia nada. La lista de los que consume el backend vive en su manifiesto de deploy.

**Permisos**: el clasificador no deja al agente subir una versión de un secreto vivo (ni con OK verbal), ni hacer el primer redeploy tras un OK vago. Preparás el comando y lo corre {{OWNER}}.

## Secreto simple (~30 min, sin código)

El ORDEN importa: hay una ventana de error de autenticación.

1. **Versión nueva**, que corre {{OWNER}} **en su propia terminal**, sin que el valor pase por la sesión ni por el historial:
   `read -rs V && [ -n "$V" ] && printf %s "$V" | gcloud secrets versions add <NOMBRE> --data-file=-; unset V`
   No con `!`: ahí `read` no recibe el teclado, y sin la guarda `[ -n … ]` subiría un secreto vacío. Nunca `echo -n "<valor>"`.
2. **Actualizá el consumidor** si el valor viaja también fuera del gestor (p. ej. un cron externo que manda un header), ANTES del redeploy o en la misma ventana.
3. **Forzá la recarga**: `gcloud run services update <servicio> --region=<region> --update-env-vars=RESTART_TRIGGER=$(date +%s)` o equivalente, o re-run del deploy.
4. **Verificá SIN imprimir el valor**: `gcloud secrets versions list <NOMBRE> --limit=3`, health 200 y el flujo que lo usa. Para comparar, una huella corta que corre {{OWNER}}: `… access latest --secret=<NOMBRE> | sha256sum | cut -c1-8`.

## Llave de cifrado de datos sensibles

> ⛔ **Un slot que ya escribió está CONGELADO.** Si hay datos cifrados con `v2`, su material no se cambia nunca más: lo escrito quedaría ilegible. **Cada rotación estrena versión y secreto nuevos** (`v3`, `v4`…). Comprobá en el manifiesto cuáles están vivas y cuál escribe.
>
> ⛔ **La llave va fijada a una versión explícita**, nunca a `latest`, y con la **misma** en el servicio y en el job de migraciones: un job con otra deja datos huérfanos que el health check no ve.

Requiere rotación versionada: blobs con prefijo (`v2:`), registro de llaves y un script de re-cifrado idempotente con dry-run por defecto.

0. **Desplegá primero el código que conoce la versión nueva**, sin la llave, y esperá a que todo el tráfico esté ahí.
1. **{{OWNER}} crea la llave en un secreto DEDICADO y NUEVO**: `openssl rand -base64 48 | tr -d '\n' | gcloud secrets versions add <NOMBRE_LLAVE_NUEVA> --data-file=-`. **No se tocan los anteriores**: descifran lo ya escrito.
2. **Mapeala al servicio Y al job de migraciones en el mismo paso**, fijada a su versión, en modo aditivo, y añadila al manifiesto o el próximo deploy la borra.
3. **Verificá**: health 200, login y una pantalla que lea datos cifrados; sin avisos de desajuste en los registros y sin jobs corridos en la ventana con otra llave.
4. **Re-cifrá lo viejo** por el túnel o proxy seguro, con las variables de producción (**entorno=producción** y **todas** las llaves vivas; con el entorno local, el cifrado puede caer a la llave de desarrollo sin avisar): el script apunta a la versión nueva, dry-run → revisar números → aplicar.
5. **Con lo viejo en 0**, retirá la variable de la llave anterior (decisión aparte) y cerrá la ficha de deuda.

## Reglas duras

- **Termina siempre en redeploy o reinicio**; avisale a {{OWNER}}.
- **Variables de entorno en modo aditivo**, nunca el que reemplaza toda la lista.
- **Un secreto que apareció en la salida de una sesión, un log o un commit se rota.** Ningún paso imprime el valor.
- **Pasar de un secreto compartido a una autenticación más fuerte** (p. ej. tokens firmados por la plataforma) es un cambio de flujo de seguridad: verificación adversarial, tests, trazabilidad, ventana de doble validación y OK explícito de {{OWNER}}.
