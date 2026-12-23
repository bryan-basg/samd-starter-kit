# tests/ — Verificación (SaMD §5.7)

Tests del backend + punto de partida de la verificación demostrable que SaMD exige.

Reglas duras (ver `docs/03_software_development_plan/COMPLETE_TESTING_STRATEGY.md`):

- Tests **rigurosos, no de humo**: aserciones específicas sobre valores, llamadas y side effects.
- Mocks asíncronos firmes + aislamiento de estado global por test.
- `hasattr`/duck-typing bajo test → mock con whitelist explícita de atributos.
- Tras cada cambio, correr los tests vinculados y **reportar números** antes de declarar verde.
- Mutation testing es load-bearing: tocar el literal de producción obliga a tocar su killer.

## Ejemplo ejecutable (borralo cuando traigas tu app)

`test_hard_rules.py` verifica el slice de ejemplo de `app/` con pruebas reales (no de humo): identidad desde el token y no desde el body, aislamiento por dueño, cifrado en reposo, error sin traceback y fail-safe 503. `conftest.py` aísla el estado global entre tests.

```bash
pip install -r requirements-dev.txt   # (en la raíz del repo)
pytest                                # todo verde (el resumen final trae el conteo real)
pytest -m security                    # solo los de seguridad
```

Usá estos tests como plantilla del nivel de rigor esperado; reemplazalos por los de tu app real.

### Al borrar el ejemplo, reanclá (no borres) lo que apunta a él

Estos guardianes rojean **a propósito** cuando `app/` cambia; apuntalos a tus archivos:

| Qué rojea | Qué hacer |
| --- | --- |
| `test_audit_clinical_log.py` | Poné tus módulos clínicos en `CLINICAL_PATTERNS` (`.claude/scripts/audit_clinical_log.py`) |
| `test_gasto_trabajo_nocturno.py` | Nada que adaptar; si cambian los precios oficiales, actualizá `PRECIOS` en `.claude/skills/trabajo-nocturno/scripts/gasto.py` y este test |
| `check_doc_citations.py` y `test_citas_del_dhf.py` | Reemplazá en `docs/` las citas a `app/…::símbolo` y a `test_hard_rules.py` por las de tu código |
| `test_scripts_audit_hallucinations.py` | Quitá de `ALLOWLIST` las líneas de archivos que ya no existen |
| `test_scripts_audit_smells.py` | Ajustá la carpeta que audita `scripts/audit_smells.py` |

`conftest.py` tolera que el ejemplo no exista; si existe y está roto, rojea.

## Guardianes del propio kit (NO los borres al traer tu app)

Los demás archivos no prueban `app/`: **vigilan que una regla del kit se siga cumpliendo**. Una regla escrita en prosa que nada comprueba se erosiona sin ruido; un guardián la vuelve verificable (IEC 62304 §5.7).

- `test_workflows_pineados_a_sha.py` — toda acción de `.github/workflows/` pineada a un SHA de 40 caracteres (cadena de suministro, SOUP §8), con una sola versión por acción y la versión legible en comentario. Se deriva de los workflows en disco: uno nuevo entra solo. Si adaptás el kit a menos acciones, bajá `MINIMO_DE_REFERENCIAS`; su trabajo es no aprobar por vacío.
- `test_candado_configs_de_calidad.py` — el candado de la regla dura 6: pregunta al dueño (sesión principal) o deniega (subagente) antes de escribir en un control de calidad, también por terminal (escrituras corrientes que deben frenar y lecturas que NO), y corre el comando exacto enchufado en `.claude/settings.json`. Si renombrás una config o un workflow protegido, actualizá `PROTEGIDOS_RUTA`/`PROTEGIDOS_NOMBRE` en `.claude/scripts/candado_configs_de_calidad.py`: el test exige que cada ruta protegida exista.
- `test_candado_espera_que_se_encuentra.py` — un `pgrep -f`/`pkill -f` que se encuentra a sí mismo se deniega; las formas que sí terminan pasan, y el candado está enchufado en `.claude/settings.json`.
- `test_registrar_interrupcion.py` — el hook `Interrupt` guarda cada interrupción, acumula sin pisar, nunca bloquea y está enchufado.
- `test_vigilar_pipelines.py` — la skill `/vigilar-pipelines`: cuándo debió dispararse cada cron, programados mudos, la cancelada que no es roja, alertas graves de Dependabot sin perdón que pintan el semáforo y la rama principal configurable (`SAMD_RAMA_PRINCIPAL`), las formas de `on:`, el atraso real de los programados, los comentarios que no perdonan y el tope de `--seguir`. Sin red: `gh` va simulado.
- `test_tablero_y_copias.py` — `scripts/tablero_ventanas.sh` (declaraciones que no se pisan, choque de versiones entre ramas, un proceso pesado a la vez) y `scripts/informe_de_copias.sh` (una copia con trabajo que solo existe ahí nunca sale SEGURA). Necesita `flock` y `/proc`: fuera de Linux se salta.
- `test_investigar.py` — los scripts de `/investigar`: clasificar fuentes contra `fuentes_oficiales.json`, un DOI en un blog que no cuenta como ciencia, referencias APA 7 desde el CSL-JSON del DOI (año impreso, siglas, 20+ autores, caché sin red) y guardar informes de subagentes (un agente cortado no queda «completo»).
- `test_dependabot_agrupado.py` — Dependabot junta menores y parches en un PR por ecosistema (npm, pip, Actions), deja fuera mayores y seguridad, y mantiene el grupo `react` primero. Si agregás un ecosistema con muchas librerías, sumale su grupo.
- `test_mutmut_gate.py` — el gate de mutación backend (`scripts/check_mutmut_score.py`), el runner de pytest para mutmut y el cableado de `scripts/run_mutmut.sh` (flag `--CI`, sin `|| true`, versión fijada igual a `requirements-dev.txt`). Si quitás la mutación backend de tu proyecto, quitá este archivo junto con los tres scripts.
