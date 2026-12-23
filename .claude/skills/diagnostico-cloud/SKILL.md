---
name: diagnostico-cloud
description: Diagnóstico en Cloud Logging / Monitoring del backend en prod — latencia de streams, fallas de un asistente conversacional en vivo, alertas y medición de GitHub Actions. Usala cuando el síntoma sea "el chat/asistente no responde", "se siente lento", una alerta de monitoring dudosa, o «hice un cambio y no se ve en producción», «se borran efectos», «la web y la app no coordinan», antes de teorizar desde el código.
---

# diagnostico-cloud — registros y monitoring de producción

**Solo lectura** sobre {{CLOUD_STACK}}, salvo que {{OWNER}} pida un cambio. Confirmá primero, contra la consola o la CLI, el **nombre real del servicio** y su región (los scripts viejos pueden nombrar otro), el proyecto y la instancia de {{DB_STACK}}; anotalos acá.

- **«Hice un cambio y no se ve»**, «se borran cosas», «la web y la app no coinciden»: [no-se-ve.md](no-se-ve.md).
- **Un workflow en rojo**: `/vigilar-pipelines`, modo C.

## Chat o stream lento

**La métrica HTTP genérica ENGAÑA con streams**: mide hasta que el handler retorna, no hasta el último fragmento. Hace falta un evento propio al terminar, con:

- **tiempo al primer token** (lo que se siente «pegado»), con un objetivo explícito. Si lo supera seguido, sospechá de: consultas a la BD al armar el contexto, un prompt pesado, arranque en frío o los filtros del proveedor;
- **duración total**, aparte;
- **motivo de la degradación** cuando cae a un modo de respaldo (parseo, schema inválido, lista vacía, límite del proveedor) y los reintentos.

## Asistente en vivo que «no responde»

Antes de culpar al micrófono o a los permisos:

1. **Errores de tabla o esquema inexistente**: una migración que no llegó a producción revienta una dependencia y el canal queda esperando sin avisar.
2. **Variables del proveedor de IA** faltantes o mal puestas: cae a modo mock o a una API no habilitada. Viven solo en la nube: `gcloud run services describe <SERVICIO> --region=<REGION>` o equivalente. Si una API vieja está deshabilitada a propósito para que falle ruidosamente, anotá cuál y por qué.

## Alertas

Listá las políticas y los canales existentes antes de crear otros, y reusá el canal de incidentes. El uptime apunta al endpoint que **valida la base de datos**, no a un `/health` superficial.

## CI

```bash
gh run list --branch <rama-principal> --limit 10
gh run view <RUN_ID> --json conclusion,status,name
```

Si el endpoint de duración da 0 o valores sin sentido, sumá la duración real por job.

## Cierre

Reportá el hallazgo con rutas y campos concretos y el comando exacto del arreglo. **No cambies nada en producción sin OK explícito**; las variables, siempre en modo **aditivo**, nunca el que reemplaza toda la lista.
