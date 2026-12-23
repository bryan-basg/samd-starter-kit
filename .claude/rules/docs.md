---
paths:
  - "docs/**/*.md"
---

# DOCUMENTACIÓN DEL DHF — cómo se escribe en `docs/` (SaMD §5.1 + §5.7)

> Regla de la capa `docs/`; consecuencia de la Regla 0. La obligación de dejar trazabilidad antes de cerrar vive en `CLAUDE.md` §CIERRE DE BLOQUE GRANDE; acá está el cómo. **Si vas a editar `docs/` por script o terminal, leé esto antes**: no carga sola hasta después de la primera escritura. Agentes dueños: `docs-dhf` (escribe) y `samd-audit-trace` (audita).

## Enlaces y anclas

* **Tras mover, renombrar o borrar un `.md`**, ningún PR cierra con enlaces rotos: `bash scripts/check_doc_links.sh`, 0 rotos. Un `grep` de enlaces no verifica nada: los lista, rotos y sanos por igual.
* **Tras renombrar un título**: `python3 scripts/check_doc_anchors.py`, 0 rotas. El link-checker comprueba que exista el archivo y descarta el `#ancla`. El slug es el de GitHub, con acentos conservados: `#refutacion` contra «Refutación» es el error típico.

## Citas al código: por NOMBRE, no por número de línea

* **Forma canónica**: `ruta/archivo.py::símbolo`, `ruta/archivo.py::Clase::metodo` y, para un test, `ruta/test_archivo.py::test_nombre`. Nunca `archivo.py:123`: el número se pudre con cada commit, y una cita que apunta a otra cosa es peor que no tenerla.
* **Lo verifica `python3 scripts/check_doc_citations.py`**, 0 rotas. En `.py` comprueba que el símbolo esté definido; en otros lenguajes, solo que el nombre aparezca. Las citas viejas por número se cuentan pero no se verifican: convertilas al tocar el párrafo, no en masa.
* **`TRACEABILITY_MATRIX_SAMD.md`**: cada `REQ-XXX` apunta a una cita por nombre y a un test que existen HOY. «Validado por…» o «cubierto por la suite» sin ruta ni test no es trazabilidad aceptable.

Los tres verificadores corren también en el CI.

## Poda

La poda corre en el cierre de CADA LOTE, no de cada bloque, y se reporta cuántas secciones se archivaron («0» solo vale si no había elegibles).

* **`TECHNICAL_DEBT_SUMMARY.md`**: va a `TECHNICAL_DEBT_HISTORY.md` toda sección de más de 30 días sin deuda referenciada en el índice de deuda VIVA. Se archiva la sección completa, nunca una entrada suelta.
* **Master Map y matriz de trazabilidad**: su changelog vive en un `_CHANGELOG.md` aparte.
* **`ISO_14971_RISK_MATRIX.md` no se poda**: el cuerpo de cada riesgo es la lista acumulada de controles (ISO 14971 §7-8). Se combina, sin sobrescribir; lo único seguro de añadir es un índice de navegación.

## Presupuesto de escritura

* **Fila del índice de deuda VIVA ≤ 2 líneas**: `ID | prioridad | UNA frase de qué está roto | enlace a su sección`. El análisis y la evidencia van en la sección, nunca en la celda.
* **Sección de cierre de lote ≤ 40 líneas** en el doc vivo: qué se cerró, los números de verificación y el enlace. Lo que exceda **nace directamente en el histórico**; el tope no se sube.
* **Antes de cerrar**: `du -h` del doc tocado y `wc -l` de la sección añadida. Si el doc vivo creció en un cierre que también podaba, explicalo.

Los topes de la memoria del agente viven en `CLAUDE.md` §Presupuesto de escritura, porque aplican también sin tocar `docs/`.
