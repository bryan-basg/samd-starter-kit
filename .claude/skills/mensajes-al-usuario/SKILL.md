---
name: mensajes-al-usuario
description: INVOCAR ANTES de escribir o cambiar cualquier texto que una persona lea en pantalla cuando algo sale mal o cambia de estado (errores, avisos, sin conexión, estados vacíos, confirmaciones, fallos de sincronización), y al auditar mensajes genéricos tipo «Error desconocido». Da la plantilla de 3 partes, las palabras que no van y los comandos para medirlo. NO autoriza tocar una zona off-limits sin pedido dirigido de {{OWNER}}.
---

# mensajes-al-usuario — qué lee una persona cuando algo falla

Un mensaje de error es lo que lee alguien que ya tuvo un mal momento: «Error 500» o «Error desconocido» le deja la duda más grande —*¿se perdió lo que hice?*—. La base viene de `CLAUDE.md` §COMUNICACIÓN (claros, empáticos, sin jerga) y del glosario pre-certificación.

> Portada del proyecto de referencia (sync 2026-12-23) como **mecanismo**. **Zona off-limits** (`CLAUDE.md` §Zonas off-limits): se redacta y se audita, pero **cambiar** el texto exige pedido dirigido de {{OWNER}}. Lo que encuentre una auditoría se ficha, no se arregla de paso.

## La plantilla de 3 partes

En este orden y en pocas palabras:

1. **Qué pasó**, sin culpar a la persona ni a la técnica: «No pudimos guardar tu cambio», no «Error al guardar» ni «No ingresaste bien…».
2. **Qué pasa con lo suyo**: «Tu texto sigue acá», «queda guardado en este dispositivo». **Solo si es verdad**: comprobalo en el código antes de prometerlo. Si se perdió, decilo con claridad y sin dramatismo.
3. **Qué puede hacer, una sola cosa**: «Probá de nuevo en un momento». Si no tiene que hacer nada, decilo.

## Reglas duras

1. **Nunca texto fijo en el código si el producto tiene i18n**: una clave, en **todos** los idiomas y con paridad (`python3 scripts/check_translations.py`). Nunca copiar el idioma base a otro «para después».
2. **Nunca mostrar el `error.message` ni el `detail` crudo del servidor.** El detalle técnico va al registro (sin PHI); a la pantalla, un texto pensado.
3. **Palabras que no van en un texto para personas**: códigos HTTP (500, 404, 403), «token», «servidor», «backend», «API», «excepción», «null», «JSON», «timeout», «Error desconocido», «Algo salió mal» a secas. Se dice lo que la persona *vive*: «No pudimos conectar», «Tu sesión expiró».
4. **Un solo trato y tono en todo el producto** (tú, vos o usted: decidilo y anotalo). Sin MAYÚSCULAS, sin exclamaciones en un error, sin «¡Ups!» ni humor.
5. **Glosario pre-certificación**: un error tampoco puede afirmar una función de dispositivo médico no certificada.
6. **Estar sin conexión no es un fallo**: tono neutro, y siempre qué pasa con lo hecho.
7. **Un fallo en un flujo de crisis nunca es silencioso** (fail-safe, ISO 14971): el texto dice qué hacer **ahora**, no solo que falló.
8. **Se puede leer con calma** (WCAG 2.2.1, 1.4.1, 4.1.3): no desaparece solo si pide una acción, no depende solo del color, se anuncia al lector de pantalla y no se acumula. Antes de editar `frontend/src`, leé `.claude/rules/frontend-ux.md`.

## Pasos

**Redactar:** ¿es error, sin conexión, aviso o éxito? → escribirlo con las 3 partes → ponerlo en todos los idiomas → usarlo por el canal de avisos del proyecto → correr los verificadores.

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

**Revisar un diff:** en las líneas añadidas, literales dentro de avisos, `error.message` o `detail` mostrados, y claves nuevas que falten en algún idioma.

## Cuándo NO usar

* Textos legales (sus disclaimers están exentos del glosario) y páginas de presentación (`/revision-visual`, lente de palabras).
* Prompts de sistema de una IA: no los lee una persona.

**Límite honesto:** ningún guardián del CI rechaza hoy «token» o «Error desconocido» en un texto; la regla 3 se cumple por esta skill y por revisión.
