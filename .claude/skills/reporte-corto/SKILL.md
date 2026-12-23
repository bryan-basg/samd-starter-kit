---
name: reporte-corto
description: INVOCAR ANTES de escribir el mensaje con el que le cerrás a {{OWNER}} una tarea, un paso o una tanda (también cuando resumís lo que devolvió un agente o cómo terminó un CI). Da el formato corto —qué pasó, qué necesita de él, qué recomendás— y la lista de lo que NO se cuenta (el procedimiento común).
---

# reporte-corto — {{OWNER}} lee el resultado, no el camino

El cierre cabe en un celular: **~6 líneas como máximo**, sin títulos ni tablas.

```
✅ <qué quedó hecho, con el dato que lo prueba: hash, «188 tests ✅», «CI 6/6 ✅»>
⚠️ <solo si algo salió distinto o apareció un riesgo nuevo>
⏳ <solo si algo sigue corriendo o esperando>
👉 <solo si necesito algo de vos, con la palabra exacta que lo dispara>
💡 Recomiendo: <una frase>.
```

Una tarea limpia son 2 líneas (✅ + 💡).

**Sí entra**: el resultado con su número · lo que salió **distinto** (un rojo, una sorpresa, un supuesto falso) · lo que espera su **decisión** · un **riesgo nuevo** clínico, de seguridad, de datos o de costo.

**No entra**: cómo lo hiciste (comandos, hooks, `git add`) · reglas que cumpliste · rutas y citas de código, salvo que tenga que abrirlas · lo que ya sabe · verificaciones normales una por una («0 enlaces rotos»).

> ⚠️ Esto acota lo que se **cuenta**, no lo que se **hace**: trazabilidad, verificación y poda siguen siendo obligatorias, y su evidencia vive en `docs/` y en el commit. **Callar un rojo, un riesgo o una verificación que no pudo correrse no es brevedad, es ocultar.**

**Modo tutor en una línea**: el término que necesita **para decidir** lleva una analogía corta; el resto se ofrece.

## Puede ser largo solo en 3 casos

1. **Lectura guiada del diff** antes de un commit con código: una línea por cambio y el balance de líneas.
2. **Hallazgo clínico o de seguridad, incidente en producción o algo que se rompió.**
3. **{{OWNER}} pide el detalle.**

## Ejemplo

```
✅ Commit `dfadb7a` guardado en tu PC (los 3 documentos de la capa 0). No lo subí.
⏳ El CI anterior sigue corriendo en tu PC.
💡 Recomiendo: cuando termine, decime «subí los docs»; la medición va después y pide tu OK.
```

Un informe de agente o de CI pasa por el mismo filtro: 80 líneas suyas son ≤ 6 tuyas.
