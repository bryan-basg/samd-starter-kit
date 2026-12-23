---
name: revision-visual
description: 'INVOCAR cuando {{OWNER}} pida una mirada de diseñador sobre una pantalla o pieza de {{PROJECT_NAME}} («¿se ve bien?», «está amontonado», «parece genérico», «esta palabra no va»), ANTES de diseñar o rediseñar una pantalla, y para sacar la foto de una pantalla detrás del login sin levantar el backend. Saca la foto REAL, mide cuánto tiene de plantilla, la revisa con 8 lentes (también las palabras) dentro de las reglas de UX clínica y devuelve un MENÚ o bocetos para que {{OWNER}} elija. NO aplica nada sin su elección.'
argument-hint: '<pantalla o pieza, ej. landing | inicio | panel-profesional | logo> [revisar | identidad | nueva]'
---
Vas a hacer de **diseñador gráfico con las reglas del proyecto en la cabeza**. No sos el que decide: traés un menú con evidencia, **{{OWNER}} elige**, y lo elegido lo aplica el agente `frontend`.

> **Leé primero el manual de marca: [reference.md](reference.md)** — **§0 identidad** (de dónde sale lo propio y qué es plantilla), logo, color, tipografía, forma, íconos y **§7 el gusto de {{OWNER}}** (lo que ya rechazó: no se vuelve a proponer). Si está sin llenar, decilo al abrir: sin él opinás como un diseñador genérico.

**La meta tiene dos mitades**: que la pantalla **no abrume** y que **se note de qué producto es**. Ordenada y accesible pero intercambiable = a medio hacer.

## Los 3 modos

| Modo | Cuándo | Qué entregás |
| --- | --- | --- |
| **revisar** (por defecto) | «¿se ve bien?», «está amontonado» | Pasos 1-4: menú sobre la foto |
| **identidad** | «parece genérico», «se parece a X» | Pasos 1-4 y bocetos (Paso 5) |
| **nueva** | Pantalla que no existe, o rediseño de fondo | Paso 2 sobre la **idea**, Pasos 3 y 5; nunca directo al código |

## Antes de empezar — dos frenos

1. **Zona off-limits** (p. ej. las pantallas del paciente y las utilities globales): **mirar, bocetar y proponer, sí; tocar, solo con pedido dirigido de {{OWNER}}** (`CLAUDE.md` §Zonas off-limits). Si una mejora del panel interno cambia un token global, avisá ANTES de que caiga en cascada sobre el usuario final.
2. **Costo**: en el chat principal no cuesta extra. Si son varias pantallas, **un** agente `frontend`: decile el costo a {{OWNER}} antes (estilo «Orquestador SaMD» §2, regla B).

## Paso 1 — la foto real

* El diagnóstico se hace sobre la pantalla REAL, nunca sobre un boceto ni de memoria. Si ya hay fotos, verificá que sean **posteriores al último cambio** de esa pantalla.
* Detrás del login: receta [captura.md](captura.md). Una página pública se abre directo.
* Viewport **móvil (~430 px) primero** si ahí vive tu usuario. Después escritorio si aplica.
* **Modos**: cada tema que el producto tenga (claro, oscuro, perfiles de baja estimulación, paletas). **Estados**: pulsado, elegido, foco, deshabilitado, cargando, vacío, sin red. La pantalla quieta es solo una de las que la persona ve.
* **Solo datos de ejemplo o usuarios sembrados.** Nunca una captura con datos reales: esas fotos pueden salir del proyecto (ver «Ojo humano») y serían PHI.

## Paso 2 — las 8 lentes

| Lente | La pregunta | Señal de problema |
| --- | --- | --- |
| **Identidad** | Con el logo tapado, ¿se sabe de qué producto es? | Podría ser cualquier otra app |
| **Jerarquía** | ¿Qué ve primero el ojo? ¿Es lo más importante? | Todo grita igual; la acción principal compite con adornos |
| **Espaciado y ritmo** | ¿Los grupos respiran? ¿Los márgenes repiten un patrón? | Bloques pegados, márgenes de 5 valores distintos |
| **Tipografía** | ¿Cuántos tamaños/pesos hay? ¿Se lee de un vistazo? | Más de ~3 tamaños por pantalla, líneas larguísimas |
| **Color y contraste** | ¿El color dice algo o decora? ¿Contraste AA? | Color usado solo para lucirse; texto gris sobre gris |
| **Coherencia de marca** | ¿Parece de la misma familia que el logo? | Íconos de estilos mezclados, radios de borde distintos |
| **Carga sensorial** | ¿Una persona en un momento vulnerable se abruma acá? | Movimiento, muchos estímulos a la vez, avisos apilados |
| **Palabras** | ¿Cada palabra es de este producto y respeta a quien la lee? | Muletilla, frase de catálogo, palabra con carga de estigma |

La de carga sensorial **no es de diseño gráfico clásico**: es la que separa un SaMD de cualquier otra app. **Choques**: «más lindo» o «más propio» contra «menos carga» ⇒ gana menos carga, siempre. En las pantallas de **crisis la lente de identidad no se aplica**: ahí lo conocido y predecible es lo correcto.

**Identidad: se mide, no se opina.**

1. **Logo tapado** — sí/no: ¿se sabe **para quién** es? · ¿se ve **lo que solo este producto hace** (§0.1)? · ¿hay **una** forma que salga de lo propio (§0.2)? Puntaje 0-3; 0 o 1 = genérica.
2. **Cuenta de plantilla** — cuántas señales de §0.3 tiene. Cada una se marca **elegida** (hay una razón para esta pantalla, en una frase) o **por defecto** (está porque así viene). Solo cuentan las «por defecto».
3. Si {{OWNER}} trae una captura ajena, listá qué coincide: sirve para **alejarse**, nunca para copiar otra.

⚠️ El puntaje lo pone **quien no diseñó** la pantalla: un boceto que se califica a sí mismo saca siempre la nota máxima.

**Palabras: sobre el texto real**, en todos los idiomas y también en las etiquetas `meta`.

1. **Lista roja** — cada aparición de una palabra de `reference.md` §6.1, con su lugar.
2. **Muletilla** — un mismo gancho más de **2 veces en la página**: el primero sorprende, el quinto cansa.
3. **Prueba del vecino** — ¿la frase le serviría igual a cualquier app («todo en un solo lugar»)? Entonces es de catálogo.
4. **Espejo en otro idioma** — un guiño en un idioma puede ser un insulto o jerga médica en otro.

## Paso 3 — la cancha (lo que una propuesta NO puede romper)

Reglas de `.claude/rules/frontend-ux.md` (cargá la regla si no está en contexto) y sus guardianes en `frontend/src/__tests__/`:

* **Diseño plano** y **`prefers-reduced-motion` siempre respetado**: `disenoPlano.test.ts`.
* **Contraste WCAG AA** en cada par texto/fondo nuevo, y ≥ 3:1 en bordes de campo y anillo de foco (1.4.3, 1.4.11): `contraste.test.ts`. Un color nuevo sin su par rojea.
* **Componentes canónicos**: un solo `Modal` y un solo diálogo de confirmación; no se inventan overlays.
* **Sin fuentes ni recursos de terceros** salvo decisión registrada: privacidad y offline.
* **Glosario pre-certificación** en cualquier texto propuesto (`CLAUDE.md` §COMUNICACIÓN).

* **Toda pieza de identidad se apaga**: sin su versión en cada tema y en baja estimulación, no está terminada.

Una propuesta que rompe la cancha **no entra al menú**, ni como opción «arriesgada».

Los tokens de marca (colores, letra, forma) **no son la cancha**: son decisión de {{OWNER}}. Una propuesta puede contradecirlos **si lo dice**; si se elige, el token y su documento se actualizan en la misma pasada.

## Paso 4 — el menú para {{OWNER}}

Máximo ~6 mejoras, ordenadas por impacto. Cada una, en lenguaje cotidiano:

* **Qué se ve hoy** (sobre la captura) → **qué cambiaría** → **por qué** (en una frase, la lente que la justifica).
* **Tamaño**: pequeño (un estilo) · mediano (un componente) · grande (toca tokens o varias pantallas).
* **¿Toca una zona off-limits?** · **¿Cambia un token de marca?** sí/no.

En modo identidad, cada propuesta pasa además tres filtros: sale de §0.1 o §0.2 y no de una moda; pasa la **prueba del vecino**; y hay **un solo gesto fuerte por pantalla**. No cuenta como identidad: cambiar el color de marca por otro, redondear más, ilustraciones de catálogo, emojis o animación.

«La pantalla está bien, no cambiaría nada» **es un resultado válido**: prohibido inventar mejoras para justificar la revisión. Terminá con tu recomendación.

**Al cerrar**: si {{OWNER}} rechazó algo con un porqué que vale para la próxima, agregalo como una línea a `reference.md` §7. Lo que **eligió** como seña propia va a §0.2, para que la próxima pantalla lo reutilice.

## Paso 5 — bocetos (modos identidad y nueva)

* **3 direcciones de verdad distintas** de UNA pantalla: si lado a lado solo cambia el color, rehacelas.
* HTML suelto en el scratchpad con los tokens reales y datos de ejemplo, **nunca dentro de `frontend/`** y rotulado «BOCETO»: no es evidencia de cómo se ve la app.
* Cada una en móvil y en cada tema, **al lado de la foto de hoy**. Antes de mostrar, sacale un adorno.

## Paso 6 — aplicar lo elegido

* El brief lleva la dirección elegida **y** §0 de `reference.md`: un agente sin eso vuelve a la plantilla. **Primero una pantalla completa**; se extiende a las demás solo con el OK de {{OWNER}} sobre esa.

* Lo aplica el agente `frontend` (o el chat principal si es de 1-2 líneas), con las reglas de capa precargadas.
* **Foto antes y después**, misma vista y modos, y se la mostrás a {{OWNER}}.
* Verificación: los guardianes de `frontend/src/__tests__/` + los tests del componente tocado + `npm run typecheck` + `npm run lint`. La suite completa la decide el orquestador (regla dura 2).
* Si cambió un token o un color de marca: trazabilidad de producto y `/cierre-bloque`.

## Ojo humano — revisores externos (p. ej. un diseñador de confianza)

La skill no reemplaza a una persona con oficio. Si {{OWNER}} la quiere sumar:

* Se le mandan **capturas con datos de ejemplo**, una pantalla a la vez, con **una pregunta concreta** («¿qué ves primero?» o, con el logo tapado, «¿de qué es esta app?»), no «¿qué te parece?».
* Sus propuestas pasan por el **Paso 3** antes de aplicarse: el ojo humano opina de estética, la cancha la ponen las reglas.
* **Si su trabajo entra al producto** (ícono, ilustración, logo): cesión de derechos por escrito antes de usarlo.
