# Modo C — un workflow en rojo

Primero evidencia, después hipótesis (IEC 62304 §7.4).

1. **Logs FRESCOS**: los viejos expiran (HTTP 410). Relanzar el workflow pide el OK de {{OWNER}}; si tiene un modo barato (incremental, dry-run), proponé ese.
2. **Reproducí lo barato en local**: el mismo comando que corre el CI, si tarda segundos o minutos.
3. **¿Ambiente o código?** Memoria agotada, timeout, puerto o lock ocupado, o un test flaky no son una regresión. Repetilo 2-3 veces en local: si con el mismo código a veces pasa, es ambiental.
4. **Si te trajo una ficha de deuda**, verificá que siga viva antes de invertir tiempo.

## Runner propio sucio

- **Síntoma**: el checkout falla con `EACCES` o locks de git que no se borran, porque un job con contenedor (`root`) dejó archivos ajenos.
- **Reset**: borrar el directorio de trabajo del runner para ese repo. Necesita privilegios: lo corre quien administra la máquina.
- **Prevención**: no mezclar jobs con `container:` y jobs en el host (`.claude/rules/github-actions.md`).
