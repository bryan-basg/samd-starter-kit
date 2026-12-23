---
name: mensajes-al-usuario
description: INVOCAR ANTES de escribir o cambiar cualquier texto que una persona lea en pantalla cuando algo sale mal o cambia de estado (errores, avisos, sin conexión, estados vacíos, confirmaciones, fallos de sincronización), y al auditar mensajes genéricos tipo «Error desconocido». Da la plantilla de 3 partes, las palabras que no van y los comandos para medirlo. NO autoriza tocar una zona off-limits sin pedido dirigido de {{OWNER}}.
---

# mensajes-al-usuario — qué lee una persona cuando algo falla

«Error 500» deja la duda más grande: *¿se perdió lo que hice?* La base está en `CLAUDE.md` §COMUNICACIÓN.

> **Zona off-limits** (`CLAUDE.md` §Zonas off-limits): se redacta y se audita, pero **cambiar** el texto exige pedido dirigido de {{OWNER}}. Lo que encuentre una auditoría se ficha, no se arregla de paso.

## La plantilla de 3 partes, en este orden

1. **Qué pasó**, sin culpar a la persona ni a la técnica: «No pudimos guardar tu cambio».
2. **Qué pasa con lo suyo**: «Tu texto sigue acá». **Solo si es verdad**: comprobalo en el código. Si se perdió, decilo con claridad y sin dramatismo.
3. **Qué puede hacer, una sola cosa**: «Probá de nuevo en un momento». Si no tiene que hacer nada, decilo.

## Reglas duras

1. **Nunca texto fijo en el código si hay i18n**: una clave en **todos** los idiomas (`python3 scripts/check_translations.py`), sin copiar el idioma base «para después».
2. **Nunca mostrar `error.message` ni el `detail` crudo.** El detalle técnico va al registro, sin PHI.
3. **Palabras que no van**: códigos HTTP, «token», «servidor», «backend», «API», «excepción», «null», «JSON», «timeout», «Error desconocido», «Algo salió mal» a secas. Se dice lo que la persona *vive*: «Tu sesión expiró».
4. **Un solo trato** en todo el producto (tú, vos o usted). Sin MAYÚSCULAS, exclamaciones, «¡Ups!» ni humor.
5. **Glosario pre-certificación**: un error tampoco afirma una función de dispositivo médico no certificada.
6. **Estar sin conexión no es un fallo**: tono neutro, y qué pasa con lo hecho.
7. **Un fallo en un flujo de crisis nunca es silencioso** (ISO 14971): dice qué hacer **ahora**.
8. **Se puede leer con calma** (WCAG 2.2.1, 1.4.1, 4.1.3): no desaparece solo si pide una acción, no depende solo del color, se anuncia al lector de pantalla y no se acumula.

## Pasos

**Redactar:** elegí el tipo (error, sin conexión, aviso, éxito) → 3 partes → todos los idiomas → canal de avisos del proyecto → verificadores. Antes de editar `frontend/src`, leé `.claude/rules/frontend-ux.md`.

**Auditar** (solo lectura; adaptá las rutas):

```bash
# Literales y errores crudos que llegan a la pantalla
grep -rnE '(toast|notify)\.[a-z]+\(\s*["`'"'"']' frontend/src --include=*.ts --include=*.tsx | grep -v __tests__ | head -20
grep -rnE '\b(error|err|e)\.message' frontend/src --include=*.tsx | grep -v __tests__ | head -20
# Textos genéricos o con jerga en el idioma base
grep -rniE 'desconocid|algo sali|token|servidor|timeout|\b(500|404|403)\b' <carpeta-de-locales>/es | head -20
# Detalles crudos del backend
grep -rnE 'detail=(str\(|f")' app --include=*.py | head -20
```

Cada hallazgo se ficha con su cubo: casi siempre 🟡; 🔴 si una persona en crisis o un profesional puede quedar sin entender qué pasó con algo clínico.

**Revisar un diff:** literales en avisos, `error.message` o `detail` mostrados y claves que falten en algún idioma.

**No aplica** a textos legales, páginas de presentación (`/revision-visual`) ni prompts de IA. **Límite honesto:** ningún guardián del CI rechaza la jerga de la regla 3.
