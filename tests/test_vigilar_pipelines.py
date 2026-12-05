"""La skill /vigilar-pipelines: flujos MUDOS, rojos con racha y Dependabot graves sin perdón.

Ver `.claude/skills/vigilar-pipelines/SKILL.md` (SCMP §2.1, proceso).
"""
import importlib.util
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pytest

_RUTA = Path(__file__).resolve().parents[1] / ".claude/skills/vigilar-pipelines/scripts/pipelines.py"


def _modulo() -> Any:
    spec = importlib.util.spec_from_file_location("pipelines", _RUTA)
    assert spec and spec.loader
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# 2026-11-25 es miércoles.
_AHORA = datetime(2026, 11, 25, 21, 0, tzinfo=timezone.utc)


@pytest.mark.parametrize(
    "cron, esperado",
    [
        ("0 8 * * 1,4", (11, 23, 8, 0)),  # lunes y jueves ⇒ el lunes
        ("30 3 * * *", (11, 25, 3, 30)),  # diario
        ("0 22 * * *", (11, 24, 22, 0)),  # hoy aún no toca
        ("0 5 1,15 * *", (11, 15, 5, 0)),  # quincenal
        ("0 5 * * 0", (11, 22, 5, 0)),  # domingo como 0
        ("0 5 * * 7", (11, 22, 5, 0)),  # domingo como 7
        ("*/30 6-8 * * 1-5", (11, 25, 8, 30)),  # pasos y rangos
        ("0 5 1 * 5", (11, 20, 5, 0)),  # día del mes O de la semana
        ("0 5 1 1 *", None),  # enero: fuera de los 92 días
    ],
)
def test_cuando_debio_dispararse(cron: str, esperado: Any) -> None:
    f = _modulo().ultimo_disparo(cron, _AHORA)
    assert (f and (f.month, f.day, f.hour, f.minute)) == esperado


def test_solo_se_juzga_lo_que_corre_solo() -> None:
    m = _modulo()
    assert m.corre_solo("on:\n  schedule:\n    - cron: '0 8 * * 1'\n")
    assert m.crones("on:\n  schedule:\n    - cron: \"0 8 * * 1,4\" # nota\n") == ["0 8 * * 1,4"]
    assert not m.corre_solo("on:\n  pull_request:\n  workflow_dispatch:\n")


def test_crones_con_nombres_y_sin_comillas() -> None:
    m = _modulo()
    assert m.crones("on:\n  schedule:\n    - cron: 0 5 * * 1 # lunes\n") == ["0 5 * * 1"]
    f = m.ultimo_disparo("0 5 * * MON-FRI", _AHORA)
    assert (f.month, f.day) == (11, 25)
    assert m.ultimo_disparo("0 5 1 NOV *", _AHORA).day == 1


def _corrida(fecha: str, conclusion: str, evento: str = "push") -> Dict[str, Any]:
    return {"databaseId": 1, "status": "completed", "conclusion": conclusion, "createdAt": fecha,
            "event": evento, "headBranch": "main", "headSha": "abc123456789"}


def _informe(monkeypatch: Any, capsys: Any, corridas: List[Any], programadas: List[Any]) -> Tuple[int, str]:
    """Recorre `todos()` entero con un `gh` falso: un flujo de push + cron diario."""
    m = _modulo()
    m.datetime = type("Fijo", (datetime,), {"now": staticmethod(lambda tz=None: _AHORA)})

    def gh_falso(*args: str) -> Any:
        if args[:2] == ("workflow", "list"):
            return [{"name": "Nocturno", "state": "active", "path": ".github/workflows/n.yml", "id": 7}]
        if args[:2] == ("run", "list"):
            return programadas if "schedule" in args else corridas
        if args[:2] == ("run", "view"):
            return {"jobs": []}
        raise RuntimeError("sin Dependabot en la prueba")

    monkeypatch.setattr(m, "gh", gh_falso)
    monkeypatch.setattr(m, "texto_de", lambda _: "on:\n  push:\n  schedule:\n    - cron: '0 3 * * *'\n")
    codigo = m.todos()
    return codigo, capsys.readouterr().out


def test_programado_tapado_por_corridas_de_push_no_es_mudo(monkeypatch: Any, capsys: Any) -> None:
    corridas = [_corrida("2026-11-25T20:00:00Z", "success")] * 40
    codigo, salida = _informe(monkeypatch, capsys, corridas, [{"createdAt": "2026-11-25T03:05:00Z"}])
    assert "MUDOS (debían correr y no hay rastro): 0" in salida and codigo == 0


def test_programado_que_no_corrio_si_es_mudo(monkeypatch: Any, capsys: Any) -> None:
    codigo, salida = _informe(monkeypatch, capsys, [_corrida("2026-11-25T20:00:00Z", "success")], [])
    assert "última programada NINGUNA" in salida and codigo == 1


def test_la_cancelada_no_es_roja_y_manda_la_anterior(monkeypatch: Any, capsys: Any) -> None:
    corridas = [_corrida("2026-11-25T20:00:00Z", "cancelled"), _corrida("2026-11-25T19:00:00Z", "success")]
    codigo, salida = _informe(monkeypatch, capsys, corridas, [{"createdAt": "2026-11-25T03:05:00Z"}])
    assert "ROJOS: 0" in salida and "VERDES: 1" in salida and codigo == 0
    corridas = [_corrida("2026-11-25T20:00:00Z", "cancelled"), _corrida("2026-11-25T19:00:00Z", "failure")]
    codigo, salida = _informe(monkeypatch, capsys, corridas, [{"createdAt": "2026-11-25T03:05:00Z"}])
    assert "ROJOS: 1" in salida and "[failure]" in salida and codigo == 1


def test_un_flujo_ilegible_no_tumba_el_informe(monkeypatch: Any, capsys: Any) -> None:
    m = _modulo()
    monkeypatch.setattr(m, "texto_de", lambda _: "on:\n  schedule:\n    - cron: '0 3 * * XYZ'\n")
    monkeypatch.setattr(m, "gh", lambda *a: [{"name": "Roto", "state": "active", "path": ".github/workflows/r.yml",
                                              "id": 1}] if a[:2] == ("workflow", "list") else [])
    assert m.todos() == 1
    assert "SIN EVALUAR (no se pudo leer): 1" in capsys.readouterr().out


def test_seguir_corta_si_ningun_flujo_arranca(monkeypatch: Any, capsys: Any) -> None:
    m = _modulo()
    reloj = iter(range(0, 10_000, 45))
    monkeypatch.setattr(m.time, "time", lambda: next(reloj))
    monkeypatch.setattr(m.time, "sleep", lambda _: None)
    miradas = iter(range(100))

    def gh_vacio(*_: str) -> List[Any]:
        assert next(miradas) < 99, "seguir no corta: bucle sin fin"
        return []

    monkeypatch.setattr(m, "gh", gh_vacio)
    assert m.seguir("abc123456789") == 2
    assert "NINGÚN flujo arrancó" in capsys.readouterr().out


def test_del_commit_pregunta_por_el_sha_y_no_por_las_recientes(monkeypatch: Any) -> None:
    m = _modulo()
    pedidos: List[Any] = []

    def gh_falso(*a: str) -> List[Any]:
        pedidos.append(a)
        return [{"event": "push", "headSha": "f" * 40}, {"event": "pull_request", "headSha": "f" * 40}]

    monkeypatch.setattr(m, "gh", gh_falso)
    assert len(m.del_commit("f" * 40)) == 1
    assert "--commit" in pedidos[0] and "f" * 40 in pedidos[0]


def _alerta(paquete: str, severidad: str, ghsa: str, scope: str = "runtime") -> Dict[str, Any]:
    return {
        "security_advisory": {"severity": severidad, "ghsa_id": ghsa, "cve_id": None},
        "dependency": {"package": {"name": paquete}, "manifest_path": "frontend/package-lock.json", "scope": scope},
        "security_vulnerability": {"first_patched_version": {"identifier": "9.9.9"}},
        "created_at": "2026-12-02T10:00:00Z",
    }


def test_solo_las_graves_sin_perdon_cuentan() -> None:
    m = _modulo()
    altas = [
        _alerta("tar", "high", "GHSA-aaaa-bbbb-cccc", scope="development"),
        _alerta("tar", "critical", "GHSA-dddd-eeee-ffff", scope="development"),
        _alerta("zod", "high", "GHSA-mrhx-c7xc-m3w5"),
        _alerta("react-router", "medium", "GHSA-8wpx-2pj4-ggvx"),
    ]
    graves = m.graves_sin_perdon(altas, {"GHSA-mrhx-c7xc-m3w5"})
    assert len(graves) == 1
    assert graves[0].startswith("tar ×2 (desarrollo")


def test_los_perdones_del_ci_se_leen_del_arbol(tmp_path: Path, monkeypatch: Any) -> None:
    m = _modulo()
    (tmp_path / ".trivyignore.yaml").write_text("vulnerabilities:\n  - id: CVE-2026-1234\n")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/ci_npm_audit_veredicto.py").write_text('TOLERADOS = {"GHSA-mrhx-c7xc-m3w5": 1}\n')
    monkeypatch.setattr(m, "RAIZ", tmp_path)
    assert m.perdonados() == {"CVE-2026-1234", "GHSA-mrhx-c7xc-m3w5"}


def test_consulta_la_rama_principal_configurada(monkeypatch: Any, capsys: Any) -> None:
    """Un repo con `main` consultado como `master` da «sin corridas»: verde falso por silencio."""
    monkeypatch.setenv("SAMD_RAMA_PRINCIPAL", "trunk")
    m = _modulo()
    pedidos: List[Tuple[str, ...]] = []

    def gh_falso(*a: str) -> Any:
        pedidos.append(a)
        if a[:2] == ("workflow", "list"):
            return [{"name": "CI", "state": "active", "path": ".github/workflows/ci.yml", "id": 1}]
        if a[:2] == ("run", "list"):
            return []
        raise RuntimeError("sin Dependabot en la prueba")

    monkeypatch.setattr(m, "gh", gh_falso)
    monkeypatch.setattr(m, "texto_de", lambda _: "on:\n  push:\n  schedule:\n    - cron: '0 3 * * *'\n")
    m.todos()
    ramas = [a[a.index("--branch") + 1] for a in pedidos if "--branch" in a]
    assert ramas and set(ramas) == {"trunk"}


def test_una_grave_sin_perdon_pinta_el_semaforo(monkeypatch: Any, capsys: Any) -> None:
    m = _modulo()
    alerta = [_alerta("tar", "high", "GHSA-aaaa-bbbb-cccc")]
    monkeypatch.setattr(m, "gh", lambda *a: [] if a[:2] == ("workflow", "list") else alerta)
    monkeypatch.setattr(m, "perdonados", lambda: set())
    assert m.dependabot() and "VIAJA A LA APP" in capsys.readouterr().out
    # Sin ningún flujo rojo ni mudo, la alerta sola pone la salida en 1.
    assert m.todos() == 1


# --- Hallazgos de la refutación independiente del 2026-12-04 -------------------

def test_el_atraso_real_de_github_no_es_silencio(monkeypatch: Any, capsys: Any) -> None:
    """Cron diario a las 03:00 y su corrida aún no llegó a las 21:00 (GitHub atrasó 22,5 h en el kit)."""
    codigo, salida = _informe(monkeypatch, capsys, [_corrida("2026-11-25T20:00:00Z", "success")],
                              [{"createdAt": "2026-11-24T23:30:00Z"}])
    assert "MUDOS (debían correr y no hay rastro): 0" in salida and codigo == 0


@pytest.mark.parametrize("texto, esperado", [
    ("on: push\njobs:\n", True),
    ("on: [push, pull_request]\n", True),
    ("on:\n    push:\n        branches: [main]\n", True),
    ("'on':\n  schedule:\n    - cron: '0 3 * * *'\n", True),
    ("on: [pull_request, workflow_dispatch]\n", False),
    ("on:\n  pull_request:\njobs:\n  push:\n    runs-on: x\n", False),
    ("on:\n  workflow_dispatch:\n    inputs:\n      push:\n        type: string\n", False),
])
def test_corre_solo_entiende_las_formas_de_on(texto: str, esperado: bool) -> None:
    assert _modulo().corre_solo(texto) is esperado


def test_un_comentario_no_perdona(tmp_path: Path, monkeypatch: Any) -> None:
    m = _modulo()
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/ci_npm_audit_veredicto.py").write_text(
        "# Vacío desde el 2026-11-19: GHSA-fc5q-39xc-vjpf (picomatch) dejó de informarse.\nTOLERADOS = {}\n")
    monkeypatch.setattr(m, "RAIZ", tmp_path)
    assert m.perdonados() == set()


def test_commit_ignora_las_programadas_de_dias_despues(monkeypatch: Any) -> None:
    m = _modulo()
    monkeypatch.setattr(m, "gh", lambda *a: [{"event": "push", "headSha": "f" * 40},
                                            {"event": "schedule", "headSha": "f" * 40}])
    assert [r["event"] for r in m.del_commit("f" * 40)] == ["push"]


def test_seguir_tiene_tope_total_si_algo_espera_para_siempre(monkeypatch: Any, capsys: Any) -> None:
    m = _modulo()
    reloj = iter(range(0, 10**6, 600))
    monkeypatch.setattr(m.time, "time", lambda: next(reloj))
    monkeypatch.setattr(m.time, "sleep", lambda _: None)
    esperando = [{"status": "waiting", "conclusion": None, "name": "Deploy", "databaseId": 1,
                  "event": "push", "headSha": "f" * 40}]
    miradas = iter(range(1000))

    def gh_esperando(*_: str) -> List[Any]:
        assert next(miradas) < 999, "seguir no corta: bucle sin fin"
        return esperando

    monkeypatch.setattr(m, "gh", gh_esperando)
    assert m.seguir("f" * 40) == 2
    assert "SIN TERMINAR" in capsys.readouterr().out


def test_desactivado_a_mano_no_pinta_el_semaforo(monkeypatch: Any, capsys: Any) -> None:
    m = _modulo()
    monkeypatch.setattr(m, "gh", lambda *a: [{"name": "Viejo", "state": "disabled_manually",
                                              "path": ".github/workflows/v.yml", "id": 1}]
                        if a[:2] == ("workflow", "list") else [])
    assert m.todos() == 0
    assert "desactivado a mano" in capsys.readouterr().out
