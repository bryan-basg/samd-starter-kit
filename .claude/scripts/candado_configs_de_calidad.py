#!/usr/bin/env python3
"""Candado de la regla dura 6 (`.claude/rules/orquestacion.md`): aflojar un control de calidad
pasa por el dueño del proyecto.

Hook `PreToolUse` sobre `Edit|Write|MultiEdit|NotebookEdit|Bash`. Si el cambio toca la config
de lint, tipos, cobertura o mutación: en la sesión principal PREGUNTA al dueño («ask»); en un
subagente lo DENIEGA, porque no hay quién conteste y lo correcto es arreglar el código, no bajar
la vara. Documentado en `SOFTWARE_CONFIGURATION_MANAGEMENT_PLAN.md` §2.1.

Falla ABIERTO: un error del candado no puede bloquear todo el trabajo.

Adaptá `PROTEGIDOS` a tu stack ({{FRONTEND_STACK}} / {{BACKEND_STACK}}): cada ruta es un archivo
donde vive un umbral, una regla o una exclusión que decide si algo sale verde.
"""
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, Optional

PROTEGIDOS = frozenset({
    # Frontend: lint, tipos y mutación.
    "frontend/eslint.config.js",
    "frontend/tsconfig.json",
    "frontend/stryker.conf.json",
    # Backend: lint (ruff vive en pyproject), tipos, avisos-como-error y cobertura.
    "pyproject.toml",
    ".mypy.ini",
    "pytest.ini",
    ".coveragerc",
    "scripts/check_coverage.sh",
    # Backend: piso de mutación.
    "scripts/check_mutmut_score.py",
    "scripts/run_mutmut.sh",
})
_ESCRIBE = re.compile(r"\b(sed|perl)\s+(-\w*\s+)*-i|\btee\b|\btruncate\b|\bcp\b|\bmv\b|\brm\b"
                      r"|write_text|write_bytes|open\(")
_WORKTREE = re.compile(r"^\.claude/worktrees/[^/]+/")


def relativa(ruta: str, raiz: Path) -> str:
    """Ruta relativa a la raíz del repo; un worktree cuenta como el repo."""
    p = Path(ruta)
    if p.is_absolute():
        try:
            ruta = str(p.resolve().relative_to(raiz.resolve()))
        except ValueError:
            return ruta
    return _WORKTREE.sub("", ruta.removeprefix("./"))


def motivo(entrada: Dict[str, Any], raiz: Path) -> Optional[str]:
    """La ruta protegida que el cambio toca, o None si no toca ninguna."""
    herramienta = entrada.get("tool_name", "")
    datos = entrada.get("tool_input", {}) or {}
    if herramienta == "Bash":
        comando = str(datos.get("command", ""))
        escribe = bool(_ESCRIBE.search(comando))
        if not escribe and ">" not in comando:
            return None
        for p in sorted(PROTEGIDOS):
            if p in comando and (escribe or re.search(rf">\s*\S*{re.escape(p)}", comando)):
                return p
        return None
    rel = relativa(str(datos.get("file_path") or datos.get("notebook_path") or ""), raiz)
    return rel if rel in PROTEGIDOS else None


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
             f"calidad (lint, tipos, cobertura o mutación). Aflojarlo para que algo pase en verde está "
             f"prohibido; lo correcto es arreglar el código. ")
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
