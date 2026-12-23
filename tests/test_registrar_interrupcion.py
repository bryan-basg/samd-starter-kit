"""Hook `Interrupt` (`.claude/scripts/registrar_interrupcion.py`): deja rastro de quién cortó un turno.

El hook guarda la entrada entera del evento y nunca bloquea.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parent.parent
_SCRIPT = _RAIZ / ".claude/scripts/registrar_interrupcion.py"


def _correr(entrada: str, carpeta: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(_SCRIPT)], input=entrada, capture_output=True,
                          text=True, timeout=10, env={"SAMD_VENTANAS_DIR": str(carpeta), "PATH": "", "LD_LIBRARY_PATH": os.environ.get("LD_LIBRARY_PATH", "")})


def test_guarda_la_entrada_entera_con_la_hora(tmp_path: Path) -> None:
    evento = {"hook_event_name": "Interrupt", "session_id": "s1", "quien": "otra sesión"}
    r = _correr(json.dumps(evento), tmp_path)
    assert r.returncode == 0 and r.stdout == ""
    lineas = (tmp_path / "interrupciones.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 1
    guardado = json.loads(lineas[0])
    assert guardado["entrada"] == evento
    assert guardado["cuando"][:4].isdigit()


def test_acumula_y_no_pisa(tmp_path: Path) -> None:
    for i in range(3):
        _correr(json.dumps({"n": i}), tmp_path)
    lineas = (tmp_path / "interrupciones.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(x)["entrada"]["n"] for x in lineas] == [0, 1, 2]


def test_entrada_rota_se_guarda_cruda_y_no_bloquea(tmp_path: Path) -> None:
    r = _correr("esto no es json", tmp_path)
    assert r.returncode == 0 and r.stdout == ""
    guardado = json.loads((tmp_path / "interrupciones.jsonl").read_text(encoding="utf-8"))
    assert guardado["entrada"] == {"crudo": "esto no es json"}


def test_sin_permiso_de_escritura_falla_abierto(tmp_path: Path) -> None:
    bloqueada = tmp_path / "no_es_carpeta"
    bloqueada.write_text("x", encoding="utf-8")
    r = _correr("{}", bloqueada)
    assert r.returncode == 0 and r.stdout == ""


@pytest.mark.parametrize("clave", ["Interrupt"])
def test_el_hook_esta_enchufado_en_settings(clave: str) -> None:
    """Saboteá el enchufe: sin esta entrada en `.claude/settings.json`, nada se registra."""
    hooks = json.loads((_RAIZ / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"]
    comandos = [h["command"] for m in hooks.get(clave, []) for h in m["hooks"]]
    assert any("registrar_interrupcion.py" in c for c in comandos)
