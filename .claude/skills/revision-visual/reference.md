# Manual de marca de {{PROJECT_NAME}} — el criterio de `/revision-visual`

> **Plantilla: llenala con tu producto.** El código es la fuente de verdad: este manual describe el CRITERIO y apunta al archivo; los valores se leen ahí, no se copian acá (anti-drift, `CLAUDE.md` §ANÁLISIS DE IMPACTO). Si un archivo citado cambió, gana el archivo y se corrige este manual.

## 0. Identidad — de dónde sale lo propio

> Seguir reglas correctas (plano, un acento, una letra) no alcanza: si **ninguna regla pide que se parezca a tu producto**, termina pareciéndose a cualquiera.

### 0.1 Lo que solo este producto hace — la materia prima

Toda decisión visual propia sale de acá; si una idea no se conecta con ninguna, es adorno.

1. `<qué hace distinto, en una frase>`
2. `<…>` (3 a 5, no más)

### 0.2 Señas propias — lo que ya existe para reutilizar

| Seña | Fuente | Estado |
| --- | --- | --- |
| `<forma, dibujo o componente reconocible>` | `<ruta>` | `<dónde se usa hoy>` |

**Elegidas por {{OWNER}} como seña oficial**: *(ninguna todavía)*. No aplicar una sin su elección.

### 0.3 Señales de plantilla — las que se cuentan

Ninguna está prohibida: cuenta la que está **por defecto** (nadie puede decir en una frase por qué está en ESTA pantalla).

1. Título centrado con ícono al lado y debajo una frase gris que repite el título.
2. Ícono dentro de un círculo de tinte suave, repetido por bloque.
3. Todo partido en tarjetas iguales, sin importar qué es más importante.
4. Número grande + etiqueta chica + porcentaje (el «KPI» de panel).
5. Barra de progreso o gráfico de fábrica como único dibujo.
6. Todo en píldora: buscador, filtros, pestañas y botones con la misma forma.
7. Fila = título + etiquetas de colores + lápiz + «⋯».
8. Pantalla vacía o de entrada que solo pide datos, sin decir nada del producto.
9. Un color plano como único recurso de marca: lo quitás y no queda nada.
10. Etiqueta EN MAYÚSCULAS sobre el título; una palabra del titular en otro color.

⚠️ Las plantillas «con personalidad» también son plantilla: crema con serifa y terracota, negro con verde ácido, manchas de degradado violeta.

### 0.4 Dónde va la fuerza y dónde no

* **Con gesto propio**: inicio, entrada, pantallas vacías, resúmenes.
* **Calladas**: formularios, ajustes, listas largas, consentimientos.
* **Nunca**: crisis.

## 1. El logo

* **Fuente**: `<ruta del SVG maestro y sus variantes>`.
* **Reglas**: no se deforma, no se recolorea a mano, no se le agregan sombras ni brillos. Si tiene degradado, vive **en el logo**; no se esparce por la interfaz como decoración.

## 2. Color

* **Dónde viven los tokens**: en el esqueleto, `:root` de `frontend/src/App.css`.
* **¿El usuario puede cambiar la paleta o el tema?** `<sí/no>`. Si puede, una propuesta se revisa al menos en 2: la que solo se ve bien en una está mal.
* **Criterio**: el color **dice algo** (marca, estado, selección), no decora. El rojo, solo para peligro real: en un producto de salud, un rojo de adorno asusta.

## 3. Tipografía

* **Familia**: `<cuál y dónde se declara>`. El esqueleto usa las del sistema (sin terceros: privacidad y offline).
* **Criterio**: una sola familia por pantalla; jerarquía con **tamaño y peso**, no con fuentes nuevas.

## 4. Forma, profundidad e íconos

* **Radios y sombras**: `<tokens>`. Diseño **plano**: la sombra separa capas, no adorna.
* **Íconos**: `<set y molde>`. Un ícono nuevo sigue el molde; no se trae de otra librería.

## 5. Perfiles y accesibilidad

* `<perfiles de usuario que cambian movimiento, interlineado, foco…>`. Una propuesta se piensa **para todos**: si solo funciona con animación, rompe a quien pidió movimiento reducido.

## 6. Páginas públicas (landing)

* `<rutas>`. Es **la vidriera**: admite algo más de expresión, con la misma cancha (contraste, movimiento reducido, diseño plano, glosario).

### 6.1 Palabras en la lista roja — lente de palabras

No están prohibidas: están **en observación**, y cada aparición necesita una razón que se diga en una frase. La lista crece usándola (fecha + quién la marcó).

* **Órgano por persona** — «cabeza», «cerebro», «mente» para hablar de alguien. Mejor **la persona** o **su forma de funcionar**.
* **Roto / arreglar / normal** — aunque sea para negarlo, instala la idea.
* **Etiqueta como identidad** — el diagnóstico usado como sustantivo. Respetá cómo se nombra cada comunidad; ante la duda, «personas con…».
* **Épica** — «guerrero», «luchar contra», «superpoder»: a quien está en un mal día lo deja peor.
* **Promesa clínica** — «curar», «tratar», «terapia», «diagnóstico»: chocan con el glosario pre-certificación.
* **Frases de catálogo** — «todo en un solo lugar», «potenciá tu productividad».

### 6.2 La voz

* **Trato** por público (tú, vos o usted) y por idioma: `<decidilo acá>`. **Cálido no es coloquial**: la calidez sale de lo que se dice, no de la jerga.

## 7. El gusto de {{OWNER}} — se llena usándola

Cada vez que {{OWNER}} **rechaza** una propuesta y dice por qué, el porqué entra acá como una línea (fecha + regla). Así la skill no vuelve a proponerlo. Lo que pasa una sola vez no entra.

* *(vacío — se llena en el primer uso)*

## 8. Calibración con un revisor humano

Para medir si la skill ve lo que ve un diseñador:

1. Misma captura, misma pregunta concreta, **a ciegas**: ni la skill ve la respuesta del revisor ni al revisor se le muestra el menú antes.
2. Comparar en tres columnas: **coinciden** · **solo lo vio el humano** (falta una lente → se agrega al `SKILL.md`) · **solo lo propuso la skill y el humano lo descarta** (anotar por qué → §7).
3. Se anota solo el aprendizaje que se repite o que cambia una regla.
