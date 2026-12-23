---
name: samd-trace
description: Análisis de impacto SaMD §7.4 — busca consumidores de un símbolo/archivo y propone tests a correr antes de declarar verde. Úsalo antes de declarar "arreglado" cualquier cambio que toque un símbolo compartido (función, schema, endpoint, constante).
---

# samd-trace — análisis de impacto (IEC 62304 §7.4)

Un bug está arreglado SOLO tras revisar **todos los consumidores** del símbolo, no solo el archivo donde se reportó.

Si el pedido es vago, pedilo más específico antes de buscar.

1. **Definición**: `grep -rn "def <símbolo>\|class <símbolo>\|const <símbolo>"`, su firma y su tipo.
2. **Consumidores directos**: `grep -rn "<símbolo>"` en `frontend/`, `app/` y `tests/`. Listá cada archivo.
3. **Indirectos**: si es un schema o endpoint, su DAO en el frontend y los tipos generados; si se reexporta, las dos rutas de import.
4. **Tests vinculados**: los que ejercitan el símbolo. Si faltan, es falta de cobertura **bloqueante**.
5. **Documentación** (si es clínico: riesgo, crisis, permisos, scheduler, dispatcher, motores clínicos): TECHNICAL_DEBT_SUMMARY, ISO_14971_RISK_MATRIX si toca el fail-safe, MASTER_MAP.
6. **Entregá el comando exacto** que corre los tests vinculados.

Cambio de API pública → regenerar los tipos en el frontend. Cambio de schema → verificar la revisión aplicada en el destino. Salida en {{CHAT_LANG}}, en viñetas y con rutas exactas.
