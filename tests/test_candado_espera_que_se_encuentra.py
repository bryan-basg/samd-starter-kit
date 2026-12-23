"""Candado de `pgrep -f` que se encuentra a sí mismo (`.claude/scripts/candado_espera_que_se_encuentra.py`).

Una espera `until ! pgrep -f X` no termina nunca, porque el patrón está en la línea del propio
`bash -c`. Los «permitidos» son formas legítimas.
"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parent.parent
_SCRIPT = _RAIZ / ".claude/scripts/candado_espera_que_se_encuentra.py"
sys.path.insert(0, str(_SCRIPT.parent))
_spec = importlib.util.spec_from_file_location("candado_espera_que_se_encuentra", _SCRIPT)
assert _spec is not None and _spec.loader is not None
_candado = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_candado)
motivo_de_bloqueo = _candado.motivo_de_bloqueo

_BLOQUEADOS = [
    "until ! pgrep -f redos.py >/dev/null; do sleep 5; done; tail -1 redos_v4.txt",
    'until ! pgrep -f "lente/(sonda|redos).py" >/dev/null && [ -s r.txt ]; do sleep 3; done',
    'until grep -q "" out.txt 2>/dev/null && ! pgrep -f "tri3.py" >/dev/null; do sleep 5; done',
    'until ! pgrep -f "evaluar.py|detectar2.py" >/dev/null; do sleep 15; done; echo fin',
    "while pgrep -af evaluar.py; do sleep 1; done",
    'pkill -f "uvicorn app.main"',
    "kill $(pgrep -f vite)",
    'pgrep -u dev -f "python sonda.py"',
    "/usr/bin/pgrep --full sabotajes.py",
    "sudo pkill -f vite",
    "if ! timeout 5 pgrep -f redos.py; then echo fin; fi",
    'echo "quedan $(pgrep -f redos.py)"; pid=$(pgrep -f redos.py)',
    "x; pgrep -f redos.py",
]

_PERMITIDOS = [
    'until ! pgrep -f "[r]edos.py" >/dev/null; do sleep 5; done',
    "pgrep -x pytest",
    "pgrep uvicorn",
    'ps aux | grep "[n]oche"',
    'python x.py & pid=$!; while kill -0 "$pid" 2>/dev/null; do sleep 5; done',
    "cat > /tmp/x.sh <<EOF\nuntil ! pgrep -f x; do sleep 1; done\nEOF",
    'grep -rn "pgrep -f" .claude/ | head',
    'echo "no uses pgrep -f redos.py"',
    'pgrep -u dev -f "[p]ython"',
    # Texto en varias líneas que solo lo nombra: frenó un commit real.
    'git commit -m "candado\n\nCandado de pgrep -f que se encuentra a sí mismo y registro."',
    "git log --grep pgrep -f x",
]


@pytest.mark.parametrize("comando", _BLOQUEADOS)
def test_bloquea_la_espera_que_se_encuentra(comando: str) -> None:
    assert motivo_de_bloqueo(comando), comando


@pytest.mark.parametrize("comando", _PERMITIDOS)
def test_deja_pasar_las_formas_que_terminan(comando: str) -> None:
    assert motivo_de_bloqueo(comando) is None, comando


def test_el_defecto_es_real_y_los_corchetes_lo_evitan() -> None:
    """Sin corchetes, `pgrep -f` dentro de `bash -c` encuentra a su propio bash."""
    patron = "zz_candado_unico_kit"
    sin = subprocess.run(["bash", "-c", f"pgrep -f {patron} >/dev/null && echo SE_ENCUENTRA"],
                         capture_output=True, text=True, timeout=10)
    con = subprocess.run(["bash", "-c", f"pgrep -f '[z]{patron[1:]}' >/dev/null || echo NO"],
                         capture_output=True, text=True, timeout=10)
    assert sin.stdout.strip() == "SE_ENCUENTRA"
    assert con.stdout.strip() == "NO"


def _correr(entrada: str) -> str:
    return subprocess.run([sys.executable, str(_SCRIPT)], input=entrada, capture_output=True,
                          text=True, timeout=10).stdout


def test_el_hook_deniega_con_el_motivo_y_la_salida() -> None:
    salida = json.loads(_correr(json.dumps({"tool_input": {"command": _BLOQUEADOS[0]}})))
    hso = salida["hookSpecificOutput"]
    assert hso["permissionDecision"] == "deny"
    assert "kill -0" in hso["permissionDecisionReason"]


def test_el_hook_falla_abierto_y_calla_lo_permitido() -> None:
    assert _correr("esto no es json") == ""
    assert _correr(json.dumps({"tool_input": {"command": _PERMITIDOS[0]}})) == ""


def test_el_hook_esta_enchufado_en_settings() -> None:
    """Saboteá el enchufe: sin esta entrada en `.claude/settings.json`, el candado no corre."""
    hooks = json.loads((_RAIZ / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"]
    comandos = [h["command"] for m in hooks["PreToolUse"] if "Bash" in m["matcher"].split("|")
                for h in m["hooks"]]
    assert any("candado_espera_que_se_encuentra.py" in c for c in comandos)
