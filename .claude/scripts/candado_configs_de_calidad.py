#!/usr/bin/env python3
"""Candado de la regla dura 6 (`.claude/rules/orquestacion.md`): aflojar un control de calidad
pasa por el dueño del proyecto.

Hook `PreToolUse` sobre `Edit|Write|MultiEdit|NotebookEdit|Bash`. Si el cambio ESCRIBE en un
control de calidad (config de lint, tipos, cobertura o mutación; los gates del CI; los perdones
de seguridad; el propio candado): en la sesión principal PREGUNTA al dueño («ask»); en un
subagente lo DENIEGA, porque no hay quién conteste y lo correcto es arreglar el código, no bajar
la vara. Documentado en `SOFTWARE_CONFIGURATION_MANAGEMENT_PLAN.md` (fila v1.21).

Qué cuenta como control (adaptalo a tu stack, {{FRONTEND_STACK}} / {{BACKEND_STACK}}):
  * `PROTEGIDOS_RUTA`: rutas exactas donde vive un umbral, un gate o un perdón.
  * `PROTEGIDOS_NOMBRE`: nombres de archivo de config EN CUALQUIER CARPETA. Crear `mypy.ini` o
    `ruff.toml` al lado del protegido lo tapa (las herramientas leen primero el más cercano o el
    de mayor precedencia), así que el nombre se protege, no solo la ruta.
  * `package.json`: solo si cambia un script de calidad (lint, typecheck, test, coverage…); sumar
    una dependencia no es aflojar nada.

Por terminal se mira el DESTINO de cada escritura —redirección `>`, `tee`, `sed -i`, `perl -i`,
`cp`/`mv`/`install`/`ln`, `rm`, `truncate`, `dd of=`, `git checkout|restore|mv|rm`,
`prettier --write`, `open(…, 'w')`, `npm pkg set scripts.…`—, no la mera aparición del nombre: leer
un archivo protegido nunca se frena. Un nombre sin carpeta (tras un `cd`) cuenta igual.

Límite honesto: es un detector por TEXTO, de mejor esfuerzo. Cubre el uso corriente; la evasión
deliberada (variables, comodines, `git apply`, un script que escribe por dentro) no — para eso
están la revisión del diff y el CI. Falla ABIERTO: un error del candado no bloquea el trabajo.
"""
import json
import os
import re
import shlex
import sys
from pathlib import Path, PurePosixPath
from typing import Any, Dict, Iterable, List, Optional

PROTEGIDOS_RUTA = frozenset({
    # Gates de cobertura y mutación del backend.
    "scripts/check_coverage.sh",
    "scripts/check_mutmut_score.py",
    "scripts/run_mutmut.sh",
    # Perdones de seguridad (un tolerado nuevo es aflojar el gate de npm audit).
    "scripts/ci_npm_audit_veredicto.py",
    # Los gates del CI: un paso borrado o con `continue-on-error` es un control menos.
    ".github/workflows/ci.yml",
    ".github/workflows/security-audit.yml",
    ".github/workflows/nightly-mutation.yml",
    ".pre-commit-config.yaml",
    # El candado y su enchufe: sin esto, apagarlo era el atajo.
    ".claude/settings.json",
    ".claude/settings.local.json",
    ".claude/scripts/candado_configs_de_calidad.py",
    ".claude/scripts/candado_suite_completa.py",
    "tests/test_candado_configs_de_calidad.py",
    "tests/test_candado_suite_completa.py",
})
PROTEGIDOS_NOMBRE = re.compile(
    r"^(?:\.?mypy\.ini|\.?ruff\.toml|pyproject\.toml|pytest\.ini|\.coveragerc"
    r"|\.eslintrc(?:\.[a-z]+)?|eslint\.config\.[cm]?[jt]s"
    r"|tsconfig(?:\.[\w-]+)?\.json|vitest\.config\.[cm]?[jt]s"
    r"|stryker\.conf(?:ig)?(?!\.ola)(?:\.[\w-]+)?\.(?:json|[cm]?js)"
    r"|\.semgrepignore|\.trivyignore(?:\.yaml)?)$"
)
# Scripts de `package.json` que son controles de calidad.
_SCRIPT_DE_CALIDAD = re.compile(r"lint|type|test|coverage|mutat|stryker|audit|check")
_IGNORADAS = ("node_modules/", "venv/", ".venv/", ".git/")
_WORKTREE = re.compile(r"^\.claude/worktrees/[^/]+/")

# Redirección a archivo: `>`, `>>`, `>|`, `1>`, `&>` (no `2>&1`).
_REDIRECCION = re.compile(r"(?:\d|&)?>>?\|?\s*(['\"]?)([^\s;|&'\"<>()]+)\1")
# Python dentro del comando: `open('x', 'w')` y `Path('x').write_text(...)`.
_PY_OPEN = re.compile(r"open\(\s*(['\"])([^'\"]+)\1\s*,\s*(?:mode\s*=\s*)?['\"][^'\"]*[wax+]")
_PY_WRITE = re.compile(r"Path\(\s*(['\"])([^'\"]+)\1\s*\)\s*\.\s*write_(?:text|bytes)")
_SEGMENTOS = re.compile(r"\|\||&&|[;|\n]|&(?![>\d])")
_PREFIJOS = {"sudo", "env", "command", "time", "nice", "nohup", "xargs", "npx", "exec"}


def relativa(ruta: str, raiz: Path) -> str:
    """Ruta relativa a la raíz del repo; un worktree cuenta como el repo."""
    ruta = ruta.strip().strip("'\"")
    p = Path(ruta)
    if p.is_absolute():
        try:
            ruta = str(p.resolve().relative_to(raiz.resolve()))
        except (ValueError, OSError):
            return ruta
    return _WORKTREE.sub("", ruta.removeprefix("./"))


def protegida(rel: str) -> bool:
    """¿La ruta (relativa, absoluta de otra copia, o nombre suelto tras un `cd`) es un control?"""
    if not rel or any(f"/{d}" in f"/{rel}" for d in _IGNORADAS):
        return False
    if PROTEGIDOS_NOMBRE.match(PurePosixPath(rel).name):
        return True
    return any(rel == p or rel.endswith("/" + p) or p.endswith("/" + rel) for p in PROTEGIDOS_RUTA)


def _no_opciones(args: Iterable[str]) -> List[str]:
    fuera, fin = [], False
    for a in args:
        if fin or not a.startswith("-"):
            fuera.append(a)
        elif a == "--":
            fin = True
    return fuera


def destinos_de_bash(comando: str) -> List[str]:
    """Archivos en los que el comando ESCRIBE (o que borra o mueve)."""
    destinos = [m.group(2) for m in _REDIRECCION.finditer(comando)]
    destinos += [m.group(2) for m in _PY_OPEN.finditer(comando)]
    destinos += [m.group(2) for m in _PY_WRITE.finditer(comando)]
    for segmento in _SEGMENTOS.split(comando):
        try:
            t = shlex.split(segmento, comments=False)
        except ValueError:
            t = segmento.split()
        while t and (t[0] in _PREFIJOS or re.match(r"^\w+=", t[0])):
            t = t[1:]
        if not t:
            continue
        prog, args = PurePosixPath(t[0]).name, t[1:]
        resto = _no_opciones(args)
        if prog == "tee" or prog in {"rm", "unlink", "truncate", "shred", "sponge", "mv"}:
            destinos += resto
        elif prog == "sed" and any(re.match(r"^(-[a-zA-Z]*i|--in-place)", a) for a in args):
            destinos += resto
        elif prog == "perl" and any(re.match(r"^-[a-zA-Z]*i", a) for a in args):
            destinos += resto
        elif prog in {"awk", "gawk"} and "inplace" in args:
            destinos += resto
        elif prog in {"cp", "install", "ln"} and len(resto) >= 2:
            destinos.append(resto[-1])
        elif prog == "dd":
            destinos += [a[3:] for a in args if a.startswith("of=")]
        elif prog == "git" and args and args[0] in {"checkout", "restore", "mv", "rm"}:
            destinos += _no_opciones(args[1:])
        elif prog == "prettier" and ("--write" in args or "-w" in args):
            destinos += resto
        elif prog == "npm" and args[:2] == ["pkg", "set"]:
            if any(a.startswith("scripts.") and _SCRIPT_DE_CALIDAD.search(a.split("=")[0]) for a in args[2:]):
                destinos.append("package.json#scripts")
    return destinos


def _resultado(herramienta: str, datos: Dict[str, Any], actual: str) -> str:
    """Cómo quedaría el archivo tras Write/Edit/MultiEdit."""
    if herramienta == "Write":
        return str(datos.get("content", ""))
    for c in datos.get("edits") or [datos]:
        viejo, nuevo = str(c.get("old_string", "")), str(c.get("new_string", ""))
        actual = actual.replace(viejo, nuevo) if c.get("replace_all") else actual.replace(viejo, nuevo, 1)
    return actual


def _scripts_de_calidad(texto: str) -> Optional[Dict[str, str]]:
    try:
        scripts = json.loads(texto).get("scripts") or {}
    except (ValueError, AttributeError):
        return None
    return {k: str(v) for k, v in scripts.items() if _SCRIPT_DE_CALIDAD.search(k)}


def afloja_package_json(herramienta: str, datos: Dict[str, Any], real: Path) -> bool:
    """¿Cambia o quita un script de calidad (o deja el archivo ilegible)?"""
    try:
        antes = real.read_text(encoding="utf-8")
    except OSError:
        antes = "{}"
    viejos = _scripts_de_calidad(antes) or {}
    nuevos = _scripts_de_calidad(_resultado(herramienta, datos, antes))
    return nuevos is None or any(nuevos.get(k) != v for k, v in viejos.items())


def motivo(entrada: Dict[str, Any], raiz: Path) -> Optional[str]:
    """El control de calidad que el cambio toca, o None si no toca ninguno."""
    herramienta = entrada.get("tool_name", "")
    datos = entrada.get("tool_input", {}) or {}
    if herramienta == "Bash":
        for d in destinos_de_bash(str(datos.get("command", ""))):
            if d == "package.json#scripts":
                return "package.json (un script de calidad)"
            rel = relativa(d, raiz)
            if protegida(rel):
                return rel
        return None
    ruta = str(datos.get("file_path") or datos.get("notebook_path") or "")
    rel = relativa(ruta, raiz)
    if protegida(rel):
        return rel
    if PurePosixPath(rel).name == "package.json" and "node_modules/" not in rel:
        real = Path(ruta) if Path(ruta).is_absolute() else raiz / ruta
        if afloja_package_json(herramienta, datos, real):
            return f"{rel} (cambia o quita un script de calidad)"
    return None


def main() -> int:
    try:
        entrada = json.load(sys.stdin)
        tocado = motivo(entrada, Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")))
    except Exception:  # falla abierto: ver docstring
        return 0
    if not tocado:
        return 0
    en_subagente = bool(entrada.get("agent_id"))
    texto = (f"🛡️ Candado de la regla dura 6 (.claude/rules/orquestacion.md): `{tocado}` es un control de "
             f"calidad (lint, tipos, cobertura, mutación, gates del CI o el propio candado). Aflojarlo para "
             f"que algo pase en verde está prohibido; lo correcto es arreglar el código. ")
    texto += ("Un subagente no lo cambia: devolvé al orquestador qué querés cambiar y por qué."
              if en_subagente else "El dueño del proyecto decide si este cambio va.")
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny" if en_subagente else "ask",
        "permissionDecisionReason": texto,
    }}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
