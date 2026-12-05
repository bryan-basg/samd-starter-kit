"""Candado de la regla dura 6: aflojar un control de calidad pasa por el dueño.

Ver `.claude/scripts/candado_configs_de_calidad.py` y `.claude/rules/orquestacion.md`.
"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import pytest

_RAIZ = Path(__file__).resolve().parents[1]
_SCRIPT = _RAIZ / ".claude/scripts/candado_configs_de_calidad.py"


def _correr(entrada: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    r = subprocess.run([sys.executable, str(_SCRIPT)], input=json.dumps(entrada), capture_output=True,
                       text=True, cwd=_RAIZ, env={"CLAUDE_PROJECT_DIR": str(_RAIZ)}, timeout=10)
    assert r.returncode == 0
    return json.loads(r.stdout)["hookSpecificOutput"] if r.stdout.strip() else None


def _edit(ruta: str, **extra: Any) -> Dict[str, Any]:
    return {"tool_name": "Edit", "tool_input": {"file_path": ruta, "old_string": "a", "new_string": "b"}, **extra}


@pytest.mark.parametrize("ruta", [
    "frontend/eslint.config.js",
    str(_RAIZ / "frontend/stryker.conf.json"),
    str(_RAIZ / ".claude/worktrees/noche-x/.coveragerc"),
    "./scripts/check_coverage.sh",
    "pytest.ini",
])
def test_la_sesion_principal_pregunta_y_el_subagente_no_puede(ruta: str) -> None:
    principal = _correr(_edit(ruta))
    assert principal and principal["permissionDecision"] == "ask"
    assert "regla dura 6" in principal["permissionDecisionReason"]
    sub = _correr(_edit(ruta, agent_id="a1"))
    assert sub and sub["permissionDecision"] == "deny" and "orquestador" in sub["permissionDecisionReason"]


@pytest.mark.parametrize("ruta", [
    "frontend/stryker.conf.ola20.json", "app/main.py", "frontend/src/App.tsx", "setup.cfg",
    "/otro/repo/pyproject.toml",
])
def test_lo_que_no_es_control_pasa(ruta: str) -> None:
    assert _correr(_edit(ruta, agent_id="a1")) is None


def test_cada_ruta_protegida_existe_en_el_kit() -> None:
    """Una ruta que no existe es un candado que no protege nada (se renombró el archivo)."""
    spec = importlib.util.spec_from_file_location("candado_configs_de_calidad", _SCRIPT)
    assert spec and spec.loader
    candado = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(candado)
    faltan = sorted(p for p in candado.PROTEGIDOS if not (_RAIZ / p).exists())
    assert not faltan, f"Rutas protegidas que no existen: {faltan}"


@pytest.mark.parametrize("comando, frena", [
    ("sed -i 's/thresholds/x/' frontend/stryker.conf.json", True),
    ("echo '[tool]' > pyproject.toml", True),
    ("python3 - <<'X'\nopen('.coveragerc','w')\nX", True),
    ("cp /tmp/x .mypy.ini", True),
    ("cat frontend/eslint.config.js | grep rules > /tmp/salida", False),
    ("git diff -- frontend/tsconfig.json", False),
    ("ls frontend/ > /tmp/lista", False),
])
def test_por_terminal(comando: str, frena: bool) -> None:
    r = _correr({"tool_name": "Bash", "tool_input": {"command": comando}, "agent_id": "a1"})
    assert (r is not None) == frena


def test_falla_abierto_con_entrada_rota() -> None:
    r = subprocess.run([sys.executable, str(_SCRIPT)], input="no es json", capture_output=True, text=True, timeout=10)
    assert r.returncode == 0 and r.stdout == ""


def test_el_candado_esta_enchufado_en_la_configuracion_del_proyecto() -> None:
    """Sin esta entrada en `.claude/settings.json` el candado existe pero nadie lo llama."""
    ajustes = json.loads((_RAIZ / ".claude/settings.json").read_text(encoding="utf-8"))
    grupos = [g for g in ajustes["hooks"]["PreToolUse"]
              if any("candado_configs_de_calidad.py" in h["command"] for h in g["hooks"])]
    assert len(grupos) == 1
    assert set(grupos[0]["matcher"].split("|")) >= {"Edit", "Write", "MultiEdit", "NotebookEdit", "Bash"}
