---
name: investigar
description: 'INVOCAR cuando {{OWNER}} pregunte «¿qué dice la evidencia sobre X?», pida investigar un tema clínico, regulatorio o de mercado, o cuando una pieza (documento del DHF, presentación, texto de la app, plan de evaluación clínica) vaya a citar una cifra. Lanza al agente `investigador-evidencia` y a un refutador independiente, exige fuentes científicas u oficiales y recientes, y arma las referencias en APA 7 desde el registro oficial del DOI.'
argument-hint: '<pregunta concreta, ej. "adherencia a apps de registro de glucosa en adultos">'
---

# investigar — evidencia que se pueda creer

El riesgo no es no encontrar: es **citar un dato falso, viejo o mal aplicado**, que puede terminar en `CLINICAL_EVALUATION_PLAN.md` o en la matriz de riesgo. Lo que la refutación suele cazar: la cifra de un **subgrupo** citada como total · otra intervención u **otro país** · un dato **superado** · una fuente **comercial** · el **primer autor** equivocado · el año de la versión adelantada en vez del de la final.

## Pasos

1. **Partí la pregunta en frentes** (epidemiología, intervención, adopción, regulación): un agente `investigador-evidencia` por frente, con la pregunta, el uso previsto ({{INTENDED_USE}}) y la fecha de hoy. Es un brief que verifica antes de afirmar: presupuestalo así y decilo **antes** de lanzar (`/tandas-agentes`); al terminar, anotá el costo real.
2. **Guardá COMPLETO cada informe apenas llega**, fuera de la carpeta temporal: un resumen no lo reemplaza y un auditor no puede leer los registros de un agente. Armá `mapa.json` (`{"<agentId>": {"nombre", "tanda", "archivo": "<ruta del .output del agente>"}}`) y corré:
   `python3 .claude/skills/investigar/scripts/guardar_informes.py <destino> mapa.json`
   Extrae el encargo y el informe literales sin pasar por tu contexto y escribe `INDICE.md`. Uno marcado **CORTADO** se retoma o relanza, no se cita. Acordá el destino con {{OWNER}}.
3. **Clasificá las fuentes**: `python3 .claude/skills/investigar/scripts/clasificar_fuentes.py <informe>` compara cada URL con `fuentes_oficiales.json` (⚠️ = fuera de lista; sale con 1 si hay alguna). Un DOI dentro de la URL de otro sitio también es ⚠️: abrilo en doi.org y citá esa fuente. Un dato clínico o normativo apoyado solo en una ⚠️ queda «no verificado».
4. **Refutación obligatoria**: un segundo `investigador-evidencia`, distinto, recibe el informe y las ⚠️ y tiene que **tumbar** cada dato (cifra exacta en la fuente, algo más nuevo de los últimos 24 meses, población correcta). Veredicto: se sostiene · corregir · cae. **Sin refutación no se cita.**
5. **Referencias APA 7 con el script, nunca a mano**: `python3 .claude/skills/investigar/scripts/apa.py dois.txt <carpeta_cache>` (líneas `clave DOI`; pide el registro oficial a doi.org). Revisá los nombres propios de los títulos y corregilos en un `ajustes.json` (`--ajustes`, claves `keep` y `titulos`). Lo que no tiene DOI (leyes, normas) va a mano, en APA.
6. **Escritura**: espacio antes de % (3.1 %), estadísticos en cursiva, sin cero inicial si no pasa de 1 (*r* = .26), «et al.» desde 3 autores, «y» entre autores. Coma o punto decimal: elegí uno para todo el DHF.
7. **Fichas**: lo que el informe proponga como problema se verifica en el código antes de fichar; lo escribe `docs-dhf`, no el investigador.

## Qué NO hacer

- Citar una cifra que solo apareció en prensa, un blog o una consultora.
- Presentar una asociación como causa, o un dato de otra población como propio.
- Prometer un efecto del producto: sin datos propios es una **hipótesis que se mide**.
- Mandar a las búsquedas datos del proyecto o de personas que no sean públicos.
