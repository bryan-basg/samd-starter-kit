---
name: diagnostico-state-leak
description: Diagnostica flakys/state-leak entre tests — falla en suite full pero pasa aislado; bisección, orden fijo, sonda contaminante→víctima, error primario. Usala cuando un test o archivo flakea de forma intermitente, cuando la suite falla distinto en cada corrida, o cuando estés por tocar un fixture global de tests para "arreglar" un flaky.
---

# diagnostico-state-leak — flakys por contaminación entre tests

**Reproducí con una sonda ANTES de tocar un fixture global**: corre sobre miles de tests.

## ¿Es fuga de estado?

- **Falla en la suite y PASA aislado** → fuga, no bug real.
- **Cada corrida falla tests DISTINTOS** → un mock global persistió y lo heredó un archivo posterior.
- **Cada mitad pasa y juntas fallan** → acumulación, NO un contaminante único.
- **Pasa aislado en milisegundos y en la suite vence un timeout** → un flujo async del test anterior sigue vivo. **Subir el timeout entierra la causa.**
- Un cambio de ORDEN (archivos nuevos, más workers, sin orden aleatorio) puede destapar una fuga vieja sin que cambie el producto.

## Procedimiento

1. **Fijá el orden** (sin aleatorizar) y corré la suite, no solo los archivos nuevos.
2. **Bisecá por bloques contiguos con 1 víctima conocida.** Las estrategias de reparto entre workers exponen fugas distintas.
3. **Sonda de 2 tests, contaminante → víctima**: confirmá que ese par reproduce. Atajo: renombrá el sospechoso (`*.bak`) y volvé a correr.
4. **Buscá el error PRIMARIO**: detención en el primer fallo (`-x`) y traza completa sobre el subconjunto mínimo. El secundario es disperso (`KeyError`); el primario dice la causa (una llamada de red real porque el mock se desmontó, un 401 en cascada).

## Causas típicas

**Backend**
- Un fixture que reasigna una función de servicio **sin restaurarla**: al resetearse cae al servicio real.
- Un `importlib.reload` con una variable de entorno alterada **sin restaurar** (p. ej. la clave de firma: los tokens previos dejan de validar).
- **Cura**: fijar en el `conftest` lo que el código lee al importar, y fixtures `autouse` con teardown.

**Frontend**
- Mocks de módulos globales (router, i18n, fetch) con **closure local**, que persisten en el worker.
- **Un test que termina sin esperar su propio flujo** (listener de auth, escritura local, timer) y pisa al siguiente. Cura: esperar el estado final; confirmalo quitando la espera, que debe fallar.
- **Tras cada test**: limpiar timers, volver a los reales y desmontar el DOM.
- **Cura de raíz**: no re-mockear lo que ya está en el setup global; mejor un wrapper real (router en memoria). Si no aparece en un tiempo razonable, revertí los tests nuevos y anotá la deuda.

## Reglas duras

- Si otra sesión edita el mismo árbol, PAUSÁ las corridas: los cambios a medio guardar falsean el diagnóstico.
- La SUITE COMPLETA confirma el verde, y pide OK de {{OWNER}} (`.claude/rules/orquestacion.md`, regla dura 2).
