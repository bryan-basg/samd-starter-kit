"""Scripts de la skill /investigar: clasificar fuentes, referencias APA 7 y guardar informes.

Ver `.claude/skills/investigar/SKILL.md` (SCMP §2.1, proceso). Todo sin red: `apa.py` se prueba
con un registro CSL-JSON ya en la caché.
"""
import importlib.util
import json
from pathlib import Path
from typing import Any, Dict

import pytest

_SCRIPTS = Path(__file__).resolve().parents[1] / ".claude/skills/investigar/scripts"


def _modulo(nombre: str) -> Any:
    spec = importlib.util.spec_from_file_location(nombre, _SCRIPTS / f"{nombre}.py")
    assert spec and spec.loader
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# --- clasificar_fuentes.py ---------------------------------------------------

@pytest.mark.parametrize("url, esperada", [
    ("https://pubmed.ncbi.nlm.nih.gov/12345/", "cientificas"),
    ("https://www.fda.gov/medical-devices/software", "oficiales"),
    ("https://www.anthropic.com/pricing", "fabricantes"),
    ("https://revista-rara.org/article/10.1000/xyz.2023.0167", "doi_suelto"),
    ("https://miblog.medium.com/post/10.1234/abc", "doi_suelto"),  # un DOI en un blog no lo vuelve ciencia
    ("https://doi.org/10.1000/xyz.123", "cientificas"),
    ("https://blog.de-alguien.com/cifras", "fuera"),
    ("https://fda.gov.falso.com/x", "fuera"),
])
def test_clase_por_dominio_y_doi(url: str, esperada: str) -> None:
    m = _modulo("clasificar_fuentes")
    assert m.clase(url, m.cargar()) == esperada


def test_main_avisa_las_de_fuera(tmp_path: Path, capsys: Any, monkeypatch: Any) -> None:
    m = _modulo("clasificar_fuentes")
    informe = tmp_path / "informe.md"
    informe.write_text("Dato (https://who.int/x). Otro [blog](https://medium.com/y). Repetido https://who.int/x.")
    monkeypatch.setattr(m.sys, "argv", ["x", str(informe)])
    assert m.main() == 1
    salida = capsys.readouterr().out
    assert "2 fuentes · 1 fuera de lista" in salida and "⚠️ fuera de lista | https://medium.com/y" in salida
    informe.write_text("Solo https://doi.org/10.1000/xyz.123.")
    assert m.main() == 0


# --- apa.py ------------------------------------------------------------------

def _csl(autores: int) -> Dict[str, Any]:
    return {
        "author": [{"family": f"Apellido{i}", "given": "Ana María"} for i in range(autores)],
        "title": "Remote Monitoring In WHO Regions: A Randomized Trial",
        "container-title": "Journal of Digital Health",
        "volume": "12", "issue": "3", "page": "101-115",
        "issued": {"date-parts": [[2024, 5]]},
        "published-print": {"date-parts": [[2025, 1]]},
        "DOI": "10.1000/xyz.123",
    }


def test_referencia_apa_toma_el_anio_impreso_y_respeta_siglas() -> None:
    cita, ref = _modulo("apa").referencia("k", _csl(3), {})
    assert cita == "Apellido0 et al., 2025"  # año de la publicación final, no el adelantado
    assert ref.startswith("Apellido0, A. M., Apellido1, A. M. y Apellido2, A. M. (2025). ")
    assert "Remote monitoring in WHO regions: A randomized trial." in ref  # mayúscula inicial y tras «:»
    assert "<i>Journal of Digital Health</i>, <i>12</i>(3), 101–115. https://doi.org/10.1000/xyz.123" in ref


def test_mas_de_20_autores_lleva_puntos_suspensivos() -> None:
    _, ref = _modulo("apa").referencia("k", _csl(25), {})
    assert "Apellido18, A. M., . . . Apellido24, A. M. (2025)" in ref


def test_la_cache_evita_pedir_a_la_red(tmp_path: Path, monkeypatch: Any) -> None:
    m = _modulo("apa")
    (tmp_path / "k.json").write_text(json.dumps(_csl(1)))

    def sin_red(*_: Any, **__: Any) -> Any:
        raise AssertionError("pidió a la red con el DOI ya en la caché")

    monkeypatch.setattr(m.urllib.request, "urlopen", sin_red)
    assert m.bajar("10.1000/xyz.123", tmp_path / "k.json")["DOI"] == "10.1000/xyz.123"


# --- guardar_informes.py -----------------------------------------------------

def test_guarda_encargo_e_informe_literales(tmp_path: Path) -> None:
    m = _modulo("guardar_informes")
    registro = tmp_path / "a1.output"
    lineas = [
        {"type": "user", "timestamp": "t0", "message": {"role": "user", "content": "Investigá X."}},
        {"type": "assistant", "timestamp": "t1",
         "message": {"role": "assistant", "content": [{"type": "text", "text": "Informe final con datos."}]}},
    ]
    registro.write_text("\n".join(json.dumps(x) for x in lineas) + "\nno es json\n")
    # Sin hand-back: se guarda el último texto, pero NO cuenta como entregado.
    assert m.extraer(registro) == ("Investigá X.", "Informe final con datos.", "t0", "t1", False)
    lineas.append({"type": "assistant", "timestamp": "t2", "message": {"role": "assistant", "content": [
        {"type": "tool_use", "name": "SubagentHandback", "input": {"message": "Informe entregado."}}]}})
    registro.write_text("\n".join(json.dumps(x) for x in lineas))
    assert m.extraer(registro) == ("Investigá X.", "Informe entregado.", "t0", "t2", True)


def test_un_agente_cortado_no_se_marca_completo(tmp_path: Path, monkeypatch: Any) -> None:
    m = _modulo("guardar_informes")
    registro = tmp_path / "a1.output"
    registro.write_text(json.dumps({"type": "assistant", "timestamp": "t1", "message": {
        "role": "assistant", "content": [{"type": "text", "text": "Leo los diffs primero."}]}}) + "\n")
    (tmp_path / "mapa.json").write_text(json.dumps({"a1": {"nombre": "01_x", "tanda": "1", "archivo": str(registro)}}))
    monkeypatch.setattr(m.sys, "argv", ["x", str(tmp_path / "out"), str(tmp_path / "mapa.json")])
    m.main()
    indice = (tmp_path / "out/INDICE.md").read_text()
    assert "CORTADO" in indice and "| completo |" not in indice
