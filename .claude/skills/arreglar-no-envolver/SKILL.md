---
name: arreglar-no-envolver
description: INVOCAR ANTES de escribir un validador, un `try`/`except`, un `if` de guarda, un tipo más estricto o un envoltorio sobre código que YA EXISTE — y ante cualquier arreglo que no borre líneas del archivo con el defecto. Da el test decisivo para saber si estás arreglando o solo tapando.
---

# arreglar-no-envolver — ¿arreglás o solo tapás?

## Cuándo se dispara, sin que nadie la invoque

Antes de escribir el código, si se cumple **una**:

1. Vas a escribir un `try`/`except`, un `if x is None`, un `assert`, un tipo más estricto, una función que envuelve a otra o un validador **sobre un dato que ya está dentro del sistema**.
2. Tu arreglo **no borra líneas** del archivo donde vive el defecto.
3. La ficha dice «validar», «blindar», «proteger», «asegurar que no sea nulo», «defensivo».
4. Estás en el archivo del síntoma, no en el del origen.
5. Ya existe una comprobación parecida del mismo dato en otra capa.

No aplica a código nuevo ni a la frontera.

## Lo que NO deroga

Son obligatorias: **(a)** la validación de **frontera**, una vez, donde entra el dato externo; **(b)** el **fail-safe clínico** (ISO 14971: degradar hacia MÁS alerta, `estimated`, `unclassified`, fusible 503), que es conducta del producto; **(c)** las **guardas de seguridad** en el punto de decisión (JWT, portero de acceso, tope de escritura). La legítima corre UNA vez en la frontera; la prohibida se repite encima de la lógica porque nadie confía en lo de abajo.

## Las 6 señales de que estás envolviendo

Con **una sola**, no escribas el parche.

1. **El mismo dato se valida en tres sitios**: el problema es que no nace válido.
2. **Tu `except` no puede nombrar qué falla.** `except Exception: pass` no protege, oculta.
3. **Un tipo más estricto para avisar de algo que el código ya no debería poder hacer**: muchas veces la función hace dos cosas y hay que partirla.
4. **El envoltorio se llama igual con un prefijo** (`safeGetUser`, `validatedParse`): «lo de abajo no se puede usar y no me atreví a tocarlo».
5. **El código crece en el sitio equivocado**: el archivo del defecto queda igual y el de al lado suma 40 líneas.
6. **El defecto puede volver por otra puerta**, si alguien llama a la original sin tu envoltorio.

## Procedimiento

1. **Nombrá el defecto sin la palabra «validar».** Si solo sabés decir «que X no sea nulo», falta entender por qué llega nulo y quién lo produce.
2. **Buscá el productor, no el consumidor**: ¿entrada de usuario? Validá en la frontera, una vez. ¿BD? Quizá falta un `NOT NULL` o un `CHECK`. ¿Otra función nuestra? **Ese** es el defecto.
3. **¿Puede dejar de EXISTIR el estado inválido?** De mejor a peor:

   | Estrategia | Ejemplo |
   |---|---|
   | 1. **Estado imposible** | un `Record<Salida, Estado>` que no compila si falta una salida |
   | 2. **Puerta única derivada** | una función que traduce el dato, usada por TODOS |
   | 3. **Validar en la frontera** | un `max_length` en el schema de entrada |
   | 4. ❌ **Envolver el uso** | un `if` defensivo en cada consumidor |

4. **Si añadís protección, justificala EN EL CÓDIGO.** Valen tres motivos: es la frontera · es fail-safe clínico declarado, con su referencia a la matriz de riesgo · el productor es de terceros. «No me animo» o «rompe muchos tests» es una ficha en `TECHNICAL_DEBT_SUMMARY.md`.
5. **Test decisivo**: llamá a la función original **saltándote tu protección**. Si el defecto vuelve, no cerraste nada.

Patrones que sí son reescribir y anti-patrones típicos: [reference.md](reference.md).

## Qué reportar

Líneas añadidas contra borradas **en el archivo del defecto** · por qué puertas podría volver y cuál cubre tu arreglo · si añadiste protección, bajo cuál de los tres motivos.
