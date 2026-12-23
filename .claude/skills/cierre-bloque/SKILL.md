---
name: cierre-bloque
description: Checklist canónico de cierre de un bloque grande (sprint/fase) — foto del estado + actualizar los documentos DHF + link-checker. Úsala cuando el usuario quiera declarar cerrado un sprint, fase o bloque grande de trabajo, antes de dar por "verde" o "terminado" cualquier entrega de ese tamaño.
---

# cierre-bloque — cerrar un sprint o una fase

**No declares cerrado sin la foto de estado.** Lo caro no es el bloque: es quien después asume que algo está en producción cuando quedó en una rama, un stash o un doc viejo.

1. **Foto del estado**: `bash scripts/audit_project_state.sh` (ramas sin unir o solo en disco, stashes, worktrees, cambios sin commitear, deuda abierta, enlaces rotos). Resolvé o anotá lo **VIVO**. El script solo informa: borrar o archivar necesita el OK de {{OWNER}}.
2. **Trazabilidad**: `TECHNICAL_DEBT_SUMMARY` + Master Map + `ISO_14971_RISK_MATRIX` si tocó el producto (algoritmo clínico, schema, regla de negocio, seguridad), o `SOFTWARE_CONFIGURATION_MANAGEMENT_PLAN` + Master Map si cambió el proceso. También los planes, guías o RFC que quedaron viejos.
3. **Poda** de los documentos vivos y cuántas secciones se archivaron (`.claude/rules/docs.md`).
4. **Verificadores de `docs/`, los tres con 0 rotos**, en el mismo PR: `bash scripts/check_doc_links.sh`, `python3 scripts/check_doc_anchors.py` y `python3 scripts/check_doc_citations.py`. Un `grep` de enlaces no sirve: lista los sanos y los rotos por igual.
5. **Números reales**: los tests vinculados al bloque, y la cobertura (IEC 62304 §5.7).
