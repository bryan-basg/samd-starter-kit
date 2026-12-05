"""Dependabot agrupa menores y parches por ecosistema; mayores y seguridad llegan sueltos.

Ver el encabezado de `.github/dependabot.yml`: el 2026-11-29 se apilaron 9 PRs sueltos.
"""
from pathlib import Path
from typing import Any, Dict

import pytest
import yaml

_CONFIG = Path(__file__).resolve().parents[1] / ".github/dependabot.yml"


def _bloques() -> Dict[str, Any]:
    datos = yaml.safe_load(_CONFIG.read_text(encoding="utf-8"))
    return {u["package-ecosystem"]: u for u in datos["updates"]}


@pytest.mark.parametrize("ecosistema", ["npm", "pip", "github-actions"])
def test_menores_y_parches_van_en_un_solo_grupo(ecosistema: str) -> None:
    grupos = _bloques()[ecosistema].get("groups") or {}
    comodin = [g for g in grupos.values() if g.get("patterns") == ["*"]]
    assert len(comodin) == 1, f"{ecosistema}: falta el grupo que junta todo"
    # Solo menores y parches: una MAYOR dentro del grupo arrastraría una ruptura de API
    # escondida entre veinte parches.
    assert sorted(comodin[0]["update-types"]) == ["minor", "patch"]
    # Sin `applies-to: security-updates`: un CVE no queda rehén del resto del paquete.
    assert comodin[0].get("applies-to", "version-updates") == "version-updates"


def test_react_sigue_yendo_junto_y_primero() -> None:
    """Dependabot asigna cada librería al PRIMER grupo que la nombra: react antes del comodín."""
    grupos = list((_bloques()["npm"].get("groups") or {}).items())
    assert grupos[0][0] == "react"
    assert {"react", "react-dom", "@types/react", "@types/react-dom"} <= set(grupos[0][1]["patterns"])
