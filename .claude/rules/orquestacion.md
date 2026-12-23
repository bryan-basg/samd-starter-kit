# REGLAS DURAS DE EJECUCIÓN — las obedecen TODOS (SaMD §7.4 y §5.7)

> Carga en cada sesión y en cada subagente, que la relee en cada turno: por eso solo lleva lo que obedecen todos. Cómo se orquesta (delegar, postura, reglas A-F) y cómo conviven varias ventanas: estilo «Orquestador SaMD» §2 y §3 (`.claude/output-styles/orquestador.md`).

## Reglas duras que un modelo mejor NO anula

Son mecánica de las herramientas, factura o contrato regulatorio, no límites del modelo.

1. **El motor de mutación no corre mientras haya agentes escribiendo tests**: congela la lista de tests al arrancar y los nuevos no entran. Orden: agentes → suite verde → mutación.
2. **Los procesos pesados locales piden OK CADA vez**: mutación, fuzz, DAST, suites completas (incluidos el tier de BD real con docker y el stress del pool) y la suite E2E completa. La lista canónica, y los escaneos cortos que NO lo piden, están en `.claude/rules/comandos.md`. «Vamos con todo» cubre el plan, no estos procesos. Ante una herramienta nueva, pedí OK.
   **Un subagente corre solo los tests de su directorio o archivo**, porque su `Bash` usa la máquina de {{OWNER}}, y su brief lo dice; la suite completa la corre el orquestador una vez, al final y con el árbol quieto. El candado `.claude/scripts/candado_suite_completa.py` lo deniega en subagentes, incluidos `pytest tests/ -k <patrón>` (recorre todo) y `tablero_ventanas.sh pesado`. Lee el texto del comando: que algo pase no significa que esté permitido.
3. **Fugas de estado con mocks globales**: los mocks de módulos globales con closure local se filtran entre archivos. La suite COMPLETA es la que confirma el verde; un `worktree` no exime.
4. **Antes de una corrida de mutación completa**: refrigeración OK, navegador cerrado, ningún runner en paralelo, procesos de fondo cerrados, concurrencia = núcleos − 4.
5. **Los tests killer de mutación son un contrato SaMD (§5.7)**: verifican literales empáticos, logs, etiquetas ARIA y fórmulas. Si cambiás el literal de producción, actualizá su killer en el mismo PR. No se afloja un killer sin justificación SaMD documentada.
6. **Aflojar un control de calidad para que algo salga verde está prohibido**: umbrales de cobertura o mutación, reglas de lint, rigor de tipos, avisos-como-error, gates del CI. Se arregla el código; si el control de verdad está mal, lo decide {{OWNER}}, con motivo escrito. El candado `.claude/scripts/candado_configs_de_calidad.py` **pregunta** en la sesión principal y **deniega** en un subagente toda escritura en esos controles (qué protege: `PROTEGIDOS_RUTA` y `PROTEGIDOS_NOMBRE` en el script; adaptalos a tu stack). Puede saltar con un comando que solo nombra esos archivos: para leerlos usá Read. Si lo que te deniega es un cambio real, anotalo en tu informe; no busques otra vía.

## Higiene de contexto

Lo que un comando devuelve se vuelve a pagar en cada turno siguiente.

* **Buscá antes de leer**: primero qué archivos contienen algo (`grep -l`), después solo el tramo que importa (`sed -n 'A,Bp'`, o Read con `offset`/`limit`).
* **No abras entero un documento vivo grande** (`TECHNICAL_DEBT_SUMMARY.md`, un `*_HISTORY*.md`): `grep -n` del ID y lectura del rango.
* **Recortá las salidas**: `git diff --stat` antes del diff completo, tests con `-q` y `| tail`, `grep` con `| head`.
* **No releas** lo que ya leíste, salvo que haya cambiado.

## Antes de cantar verde

* **Mirá el `git status` completo, no solo tus archivos.** Si hay trabajo de otra ventana u otro agente a medio hacer, el type-check y el lint pueden estar leyendo un archivo a mitad de edición: repetilos con el árbol quieto.
* **Los tests que comparten recurso se aíslan por proceso**: dos corridas simultáneas sobre el mismo archivo de base de datos se la borran entre sí. Sufijá el recurso con el PID y verificalo con sabotaje (sin el sufijo, debe romper).
* **Bajá la concurrencia de las suites E2E cuando la máquina está compartida** con otras ventanas o agentes.
