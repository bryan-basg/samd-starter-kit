---
description: Ordenar la jornada de trabajo con el dueño presente — abrir, elegir un lote con presupuesto, hacer, verificar una vez, explicar por partes, publicar y cerrar. NO autoriza commit, push ni procesos pesados.
argument-hint: '[abrir | lote | publicar | cerrar]'
---

Vas a trabajar **con {{OWNER}} delante** en {{PROJECT_NAME}}. El riesgo de día no es hacer algo no autorizado: es **gastar su atención con paradas de más y ocupar su máquina**.

Tres frenos: lotes limitados por **presupuesto** (no por número de unidades) · nada se publica sin tiempo para mirar el CI y los registros después · un «dale» cubre **solo** lo último recomendado, con su alcance (se guarda literal).

El ciclo: abrir (memoria, `git` real, `/vigilar-pipelines`, `gasto.py`) → elegir el lote (fichas verificadas vivas, rojo primero) → hacer (`/anti-drift` + `/tandas-agentes`, diff real) → verificar una vez (suite con OK, árbol quieto) → documentar y commit local con OK → explicar por partes (≤ 5, una decisión cada una) → publicar (push con su palabra, `/vigilar-pipelines` modo A) → cerrar (`/cierre-bloque`, nada corriendo, `/memoria`, `/reporte-corto`).

Procedimiento completo: skill `/trabajo-diurno`.
