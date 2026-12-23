---
paths:
  - "frontend/src/**/*.ts"
  - "frontend/src/**/*.tsx"
  - "frontend/src/**/*.css"
---

# UX CLÍNICA Y ACCESIBILIDAD (SaMD §5.4 + WCAG 2.1 AA + ISO 14971)

> Regla de la capa `frontend/src/`; consecuencia de la Regla 0. Agentes dueños: `frontend` (+ `mobile-native` en lo nativo). **Adaptá los `paths:` a tu estructura** (`{{FRONTEND_STACK}}`).

La persona del otro lado puede estar en un momento vulnerable: **cada decisión de UX es una decisión clínica**.

## Diseño

* **Pantalla nueva o rediseño**: leé antes `.claude/skills/revision-visual/reference.md` §0 y §7. Sin una dirección elegida por {{OWNER}}, no inventes diseño: usá lo que hay y decilo. Un patrón ya validado se copia con su estructura y sus tokens de color, no se imita a ojo.
* **`prefers-reduced-motion` se respeta siempre**; sin animaciones agresivas. Para parte del público el movimiento es un disparador.
* **Contraste WCAG AA en cada par fondo/texto nuevo.** Un efecto prohibido (translucidez, texto sobre imagen) lleva un test-guardia, porque la prohibición escrita no aguanta. El esqueleto trae `frontend/src/__tests__/contraste.test.ts` (texto ≥ 4,5:1; bordes de control y foco ≥ 3:1; un color sin su par rojea) y `frontend/src/__tests__/disenoPlano.test.ts` (sin vidrio translúcido; `prefers-reduced-motion` presente).
* **Si algo se ve transparente sin `backdrop-filter`**, mirá `getComputedStyle`: una variable CSS autorreferente (`--x: var(--x)`) es inválida y deja la superficie transparente; un `grep` no la ve.

## Componentes canónicos

* **Un único `Modal` y un único diálogo de confirmación** para acciones destructivas. No se crean overlays paralelos: divergen en foco, `Escape` y lectura por lector de pantalla.
* **Avisos (toasts) con `id` único**, para que no se acumulen los idénticos.
* **Registro de íconos**: cada nombre del tipo existe también en el mapa. Si falta, el componente devuelve `null` en silencio. Test obligatorio.

## Accesibilidad

* Etiquetas semánticas y ARIA correctas; encabezados en orden, sin saltos de nivel.
* **Sin emoji en los `aria-label` de elementos críticos** (botón de crisis, auto-cuidado, alertas): el lector de pantalla los lee mal. Test de regresión obligatorio.

## Conducta

* **Offline-first cuando el uso previsto lo requiera**: toda mutación pasa por la base local → outbox → sync, sin atajos.
* **Un solo mecanismo de fetch y caché**, no `useEffect` + `fetch`: el artesanal se salta reintentos, invalidación y errores empáticos.
* **Un valor por defecto o interpolado no se presenta como medido**: sin datos, la pantalla dice «sin datos». Es un riesgo clínico.
* **Aviso de red solo en escrituras**; las lecturas que se recuperan de la caché local no avisan.
* **Formularios**: mostrá en línea los errores de todos los campos requeridos; un envío que falla mudo viola el fail-safe.
* **La actualización automática no interrumpe**: aviso no bloqueante, y se aplica en segundo plano o cuando la persona confirma.
* **El almacenamiento del navegador no persiste dentro de un contenedor nativo**: idioma, tokens y preferencias se respaldan en la persistencia nativa (agente `mobile-native`).
* **Nada de jerga técnica en pantalla**: `CLAUDE.md` §COMUNICACIÓN — EMPATÍA CON USUARIOS.
