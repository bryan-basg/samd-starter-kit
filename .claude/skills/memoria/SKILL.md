---
name: memoria
description: Actualiza la memoria privada del agente al cerrar una jornada o lote — ficha por tema, una línea en el índice, y compresión de las viejas en la MISMA pasada. Usala al cerrar un lote o jornada de trabajo, cuando haya algo que la próxima sesión necesite para RETOMAR, o cuando el dueño pida "acordate de esto".
---

# memoria — guardar lo aprendido sin inflar el índice

Es la **memoria privada del agente** (carpeta `memory/` con su índice `MEMORY.md`). Guarda fotos y lecciones, no reglas ni inventarios.

## 0. ¿Va a memoria?

| Si es… | Va a… |
| --- | --- |
| Una regla estable | `CLAUDE.md` o `.claude/rules/*.md` |
| Un procedimiento repetible | una skill en `.claude/skills/` (+ su puntero en `.claude/commands/`) |
| Inventario de deuda, cierre, trazabilidad | `docs/08_verification_and_audits/…`, que manda sobre cualquier ficha |
| Estructura del código, historia de un fix | el repositorio ya lo guarda |
| Algo que solo importa en esta conversación | ningún sitio |

**Sí va**: el estado con el que hay que **RETOMAR** y las **lecciones** que costaron caro. Prueba: ¿me haría falta dentro de un mes y no puedo deducirlo del repo?

## 1. La ficha: una por tema, no por sesión

* **Buscá antes si ya existe** (`ls` y `grep`): actualizar es mejor que duplicar. Una ficha **falsa** se borra.
* Frontmatter: `name` (kebab), `description` (una línea, con los números y la lección) y `metadata.type` ∈ `user` · `feedback` · `project` · `reference`.
* **La lección va primero, en una frase.** Fechas absolutas. Números medidos con su fuente («9949 passed», no «todo verde»).
* **Enlazá con `[[slug]]`**. Uno que aún no existe puede marcar algo por escribir; uno mal tecleado solo rompe.
* **Tope ~6 KB** (`CLAUDE.md` §Presupuesto de escritura).
* **`[[…]]` nunca se escribe en `docs/`**: rompe sus verificadores.

## 2. El índice `MEMORY.md`

Se carga **entero en cada sesión**.

* **Una línea por ficha**: `- [Título](archivo.md) — gancho`. Sin contenido ni frontmatter.
* **REGLA DURA: comprimí las viejas en la MISMA pasada en que añadís.** Medí antes y después y reportalo; si creció, seguí comprimiendo. Un lote cerrado y en producción baja a 2-3 líneas con su commit. Las líneas que agrupan varios punteros ya están comprimidas.
* Si está por encima de su límite (~40 KB), la pasada lo deja **más chico** que como estaba.

## 3. Verificación

```bash
M=<ruta de la carpeta memory/ de este proyecto>
wc -c "$M/MEMORY.md"                      # antes y después
grep -oh "\[\[[a-z0-9_-]*\]\]" "$M"/*.md | tr -d '[]' | sort -u | while read -r s; do
  [ -f "$M/$s.md" ] || grep -lqE "^name: *\"?$s\"?$" "$M"/*.md || echo "ENLACE ROTO: [[$s]]"
done
ls -S "$M" | head -5 && du -sh "$M"        # ¿alguna ficha pasó de ~6 KB?
```

## 4. Lo que no se escribe nunca

* **Un estado como hecho presente.** Una ficha es una foto («al cerrar el 2026-08-22 quedaban 2 commits sin subir»). Al leerla, **verificá contra `git log`, el remoto o el código**; las cifras de deuda se cuentan en el índice, no se citan de la ficha.
* **Un logro sin su límite**: lo que quedó sin verificar va en la misma línea.
* **Secretos, credenciales, PHI.**

## Cierre

Reportá fichas creadas, actualizadas y borradas, el tamaño de `MEMORY.md` antes y después (si creció, por qué) y los enlaces rotos.
