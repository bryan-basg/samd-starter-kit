#!/usr/bin/env python3
"""Candado de `pgrep -f` / `pkill -f` que se encuentran a sí mismos.

La herramienta Bash corre cada comando dentro de un `bash -c '<comando>'`: el patrón de
`pgrep -f X` aparece en la línea de ese mismo bash, así que la espera
`until ! pgrep -f X; do sleep 5; done` nunca termina y `pkill -f X` mata su propio shell.
En el proyecto de referencia, una noche dejó 18 esperas colgadas así.
Se permite el patrón con clase de corchetes (`pgrep -f "[r]edos.py"`), que no se encuentra.
Vale para todos (sesión principal y subagentes). Falla ABIERTO.
"""
import json
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candado_suite_completa import _lineas_que_se_ejecutan, _tokens, _tramos  # noqa: E402

_BUSCADORES = frozenset({"pgrep", "pkill"})
_PALABRAS_DE_CONTROL = frozenset({"until", "while", "if", "elif", "else", "!"})
_SUSTITUCION = re.compile(r"\$\(([^()]*)\)|`([^`]*)`")
# Opciones de pgrep/pkill que consumen el token siguiente (no son el patrón).
_CON_VALOR = frozenset({"-d", "-g", "-G", "-P", "-s", "-t", "-u", "-U", "-F", "--signal",
                        "--delimiter", "--pgroup", "--group", "--parent", "--session",
                        "--terminal", "--euid", "--uid", "--pidfile"})


def _patron_que_se_encuentra(args: list[str]) -> str | None:
    """Con `-f`, devuelve el patrón si no lleva clase de corchetes; si no, None."""
    completo, patron, saltar = False, None, False
    for a in args:
        if saltar:
            saltar = False
        elif a in _CON_VALOR:
            saltar = True
        elif a == "--full" or (a.startswith("-") and not a.startswith("--") and "f" in a[1:]):
            completo = True
        elif not a.startswith("-") and patron is None:
            patron = a
    if completo and patron is not None and "[" not in patron:
        return patron
    return None


def motivo_de_bloqueo(comando: str) -> str | None:
    """Devuelve el tramo con un `pgrep -f`/`pkill -f` que se encuentra a sí mismo, o None.

    Solo mira donde se EJECUTA: el comando de cada tramo y el de cada sustitución `$(…)`.
    Nombrarlo en un texto (la segunda línea de un mensaje de commit) no lo corre.
    """
    for linea in _lineas_que_se_ejecutan(comando):
        sustituciones = [m[1] or m[2] for m in _SUSTITUCION.finditer(linea)]
        for trozo in (linea, *sustituciones):
            for tramo in _tramos(trozo):
                toks = _tokens(tramo.strip())
                while toks and toks[0] in _PALABRAS_DE_CONTROL:
                    toks = _tokens(shlex.join(toks[1:]))
                if (toks and toks[0].rsplit("/", 1)[-1] in _BUSCADORES
                        and _patron_que_se_encuentra(toks[1:])):
                    return tramo.strip()
    return None


def main() -> int:
    try:
        entrada = json.load(sys.stdin)
        tramo = motivo_de_bloqueo(entrada.get("tool_input", {}).get("command", ""))
    except Exception:  # falla abierto: ver docstring
        return 0
    if tramo:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": (
                f"⛔ `pgrep -f`/`pkill -f` se encuentra a sí mismo: el patrón está en la línea "
                f"del propio `bash -c` que corre este comando, así que una espera "
                f"`until ! pgrep -f …` no termina nunca y `pkill -f` mata su shell. Bloqueado: "
                f"`{tramo[:160]}`. Usá: (1) el pid guardado: `cmd & pid=$!` y luego "
                f"`while kill -0 \"$pid\" 2>/dev/null; do sleep 5; done`; (2) `wait \"$pid\"` en el "
                f"mismo comando; (3) `run_in_background` y esperar su aviso; o (4) el patrón con "
                f"corchetes, que no se encuentra: `pgrep -f \"[r]edos.py\"`."),
        }}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
