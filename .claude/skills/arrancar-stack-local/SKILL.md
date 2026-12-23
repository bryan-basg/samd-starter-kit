---
name: arrancar-stack-local
description: Levanta el stack local completo (emuladores/servicios de {{CLOUD_STACK}} + backend {{BACKEND_STACK}} + frontend {{FRONTEND_STACK}}) y siembra usuarios canónicos con login funcional. Úsala cuando el usuario pida arrancar/levantar/prender el entorno de desarrollo local, o cuando necesites el stack corriendo (emuladores + backend + frontend) para reproducir un bug, probar un cambio o grabar una captura.
---

# arrancar-stack-local — levantar el entorno de desarrollo local

Levantá en este orden, y completá los marcadores la primera vez con los comandos reales de tu proyecto:

```bash
# 1. Emuladores/servicios locales de auth y datos (Firebase emulators, LocalStack, docker-compose de {{DB_STACK}}…)
<comando de arranque de emuladores de {{CLOUD_STACK}}> &

# 2. Backend {{BACKEND_STACK}}, con el entorno virtual activo y sus variables locales
SKIP_MIGRATIONS=true <HOST_DEL_EMULADOR_DE_AUTH>=127.0.0.1:9111 \
  <arranque del backend, ej. uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload> &

# 3. Frontend {{FRONTEND_STACK}}
cd frontend && npm run dev &

# 4. Sembrar usuarios BD <-> emulador de auth (password única de desarrollo)
python3 scripts/maintenance/<script_de_reset_de_usuarios>.py
```

## Qué falla si te saltás algo

- **Sin saltar migraciones**: con heads paralelos sin unir, el backend se queda atascado al arrancar. Esa deuda se anota, no se deja como «magia».
- **Sin el host del emulador de auth**: el backend valida contra el servicio real y rechaza los tokens del emulador. Falta la variable, no código nuevo.
- **Sin sembrar**: quedan passwords viejas o «el email ya existe», y parece que el login no funciona. El script borra del emulador lo que no está en la lista canónica y recrea el resto.
- **`ModuleNotFoundError`**: estás usando el intérprete global, no el del entorno virtual.

## Usuarios de prueba

La tabla vive en el repo, no en la cabeza de nadie: al menos un administrador, un usuario final y uno por cada rol del dominio, todos con la misma password de desarrollo. **El script de siembra es la fuente de verdad**: no inventes emails ni los copies de otro proyecto.

**Trampa**: si el frontend tiene una variable que fuerza un estado especial para «cuentas de tester» (p. ej. repetir el onboarding), no pongas ahí tu cuenta diaria. Si «el onboarding sale aunque la BD diga que se completó», mirá esa variable antes que el código.

## Al terminar

Reportá qué procesos quedaron corriendo y en qué puertos. No dejes procesos colgados sin avisar.
