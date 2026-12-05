"""Candado de la regla dura 6: aflojar un control de calidad pasa por el dueño.

Ver `.claude/scripts/candado_configs_de_calidad.py` y `.claude/rules/orquestacion.md`. Los casos
de terminal salen de la refutación independiente del 2026-12-04: lo que se colaba (escrituras
corrientes) y lo que frenaba de más (lecturas que solo MENCIONABAN el archivo).
"""
import importlib.util
import json
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import pytest

_RAIZ = Path(__file__).resolve().parents[1]
_SCRIPT = _RAIZ / ".claude/scripts/candado_configs_de_calidad.py"


def _modulo() -> Any:
    spec = importlib.util.spec_from_file_location("candado_configs_de_calidad", _SCRIPT)
    assert spec and spec.loader
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _correr(entrada: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    r = subprocess.run([sys.executable, str(_SCRIPT)], input=json.dumps(entrada), capture_output=True,
                       text=True, cwd=_RAIZ, env={"CLAUDE_PROJECT_DIR": str(_RAIZ)}, timeout=10)
    assert r.returncode == 0
    return json.loads(r.stdout)["hookSpecificOutput"] if r.stdout.strip() else None


def _edit(ruta: str, **extra: Any) -> Dict[str, Any]:
    return {"tool_name": "Edit", "tool_input": {"file_path": ruta, "old_string": "a", "new_string": "b"}, **extra}


def _bash(comando: str) -> Optional[Dict[str, Any]]:
    return _correr({"tool_name": "Bash", "tool_input": {"command": comando}, "agent_id": "a1"})


# --- herramientas de archivo ---------------------------------------------------

@pytest.mark.parametrize("ruta", [
    "frontend/eslint.config.js",
    str(_RAIZ / "frontend/stryker.conf.json"),
    str(_RAIZ / ".claude/worktrees/noche-x/.coveragerc"),
    "/otra/copia/del/repo/scripts/check_coverage.sh",  # worktree fuera del repo
    "./pytest.ini",
    ".github/workflows/ci.yml",
    "scripts/ci_npm_audit_veredicto.py",
    ".claude/settings.json",
    ".claude/scripts/candado_configs_de_calidad.py",
    # Archivos NUEVOS que tapan al protegido por precedencia de la herramienta.
    "mypy.ini", "ruff.toml", "app/.ruff.toml", "app/pyproject.toml",
    "frontend/eslint.config.mjs", "frontend/tsconfig.node.json", "frontend/vitest.config.ts",
])
def test_la_sesion_principal_pregunta_y_el_subagente_no_puede(ruta: str) -> None:
    principal = _correr(_edit(ruta))
    assert principal and principal["permissionDecision"] == "ask"
    assert "regla dura 6" in principal["permissionDecisionReason"]
    sub = _correr(_edit(ruta, agent_id="a1"))
    assert sub and sub["permissionDecision"] == "deny" and "orquestador" in sub["permissionDecisionReason"]


@pytest.mark.parametrize("ruta", [
    "frontend/stryker.conf.ola20.json", "app/main.py", "frontend/src/App.tsx", "setup.cfg",
    "frontend/node_modules/x/tsconfig.json", ".github/workflows/docs.yml", "frontend/.vscode/settings.json",
])
def test_lo_que_no_es_control_pasa(ruta: str) -> None:
    assert _correr(_edit(ruta, agent_id="a1")) is None


def test_cada_ruta_protegida_existe_en_el_kit() -> None:
    """Una ruta que no existe es un candado que no protege nada (se renombró el archivo)."""
    m = _modulo()
    faltan = sorted(p for p in m.PROTEGIDOS_RUTA
                    if p != ".claude/settings.local.json" and not (_RAIZ / p).exists())
    assert not faltan, f"Rutas protegidas que no existen: {faltan}"
    for config in ("pyproject.toml", ".mypy.ini", "pytest.ini", ".coveragerc",
                   "frontend/eslint.config.js", "frontend/tsconfig.json", "frontend/stryker.conf.json"):
        assert (_RAIZ / config).exists() and m.protegida(config), config


def test_package_json_solo_frena_si_toca_un_script_de_calidad(tmp_path: Path) -> None:
    pkg = tmp_path / "package.json"
    pkg.write_text(json.dumps({"scripts": {"lint": "eslint src", "dev": "vite"}, "devDependencies": {}}))

    def escribir(contenido: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        return _correr({"tool_name": "Write", "tool_input": {"file_path": str(pkg), "content": json.dumps(contenido)},
                        "agent_id": "a1"})

    assert escribir({"scripts": {"lint": "eslint src", "dev": "vite --host"}, "devDependencies": {"x": "1"}}) is None
    for malo in ({"scripts": {"lint": "eslint src --quiet", "dev": "vite"}},
                 {"scripts": {"dev": "vite"}}):
        r = escribir(malo)
        assert r and r["permissionDecision"] == "deny" and "script de calidad" in r["permissionDecisionReason"]


# --- terminal: se mira el DESTINO de la escritura -----------------------------

@pytest.mark.parametrize("comando", [
    "sed -i 's/thresholds/x/' frontend/stryker.conf.json",
    "sed --in-place 's/a/b/' pytest.ini",
    "sed -e 's/a/b/' -i pytest.ini",
    "sed -i.bak 's/a/b/' .coveragerc",
    "perl -pi -e s/80/10/ pytest.ini",
    "cd frontend && sed -i 's/error/warn/' eslint.config.js",
    "cd frontend && echo {} > tsconfig.json",
    "cd scripts && sed -i s/80/10/ check_coverage.sh",
    "echo '[tool]' > pyproject.toml",
    "echo x >> .coveragerc",
    "echo x &> .mypy.ini",
    "printf x | tee -a pytest.ini",
    "cat <<'EOF' > .github/workflows/ci.yml\nname: x\nEOF",
    "python3 - <<'X'\nopen('.coveragerc','w')\nX",
    "python3 -c \"from pathlib import Path; Path('pytest.ini').write_text('')\"",
    "cp /tmp/x .mypy.ini",
    "mv /tmp/x pytest.ini",
    "mv pytest.ini /tmp/",
    "rm .coveragerc",
    "truncate -s 0 pytest.ini",
    "install -m 644 /tmp/x scripts/check_coverage.sh",
    "ln -sf /tmp/x frontend/eslint.config.js",
    "dd if=/tmp/x of=pytest.ini",
    "git checkout main -- .coveragerc",
    "git restore --source=HEAD~3 pytest.ini",
    "awk -i inplace '{print}' pytest.ini",
    "npx prettier --write frontend/tsconfig.json",
    "cd frontend && npm pkg set scripts.lint='eslint src --quiet'",
    "touch ruff.toml && echo '[lint]' > ruff.toml",
])
def test_por_terminal_frena_las_escrituras_corrientes(comando: str) -> None:
    r = _bash(comando)
    assert r is not None and r["permissionDecision"] == "deny", comando


@pytest.mark.parametrize("comando", [
    "cat frontend/eslint.config.js | grep rules > /tmp/salida",
    "git diff -- frontend/tsconfig.json",
    "ls frontend/ > /tmp/lista",
    "grep x pytest.ini | tee /tmp/y",
    "cp pyproject.toml /tmp/",
    "git show HEAD:pyproject.toml | tee /tmp/z",
    "bash scripts/check_coverage.sh 2>&1 | tee /tmp/cov.log",
    "rm -f /tmp/x; cat pytest.ini",
    "python3 -c \"print(open('pyproject.toml').read())\"",
    "rm -rf .mypy_cache",
    "echo '== solo .mypy.ini ==' > /tmp/nota",
    "cd frontend && npm pkg set scripts.dev='vite --host'",
    "npm install -D vitest",
])
def test_por_terminal_leer_o_mencionar_no_frena(comando: str) -> None:
    assert _bash(comando) is None, comando


def test_falla_abierto_con_entrada_rota() -> None:
    r = subprocess.run([sys.executable, str(_SCRIPT)], input="no es json", capture_output=True, text=True, timeout=10)
    assert r.returncode == 0 and r.stdout == ""


# --- el enchufe ----------------------------------------------------------------

def _grupo_enchufado() -> Dict[str, Any]:
    ajustes = json.loads((_RAIZ / ".claude/settings.json").read_text(encoding="utf-8"))
    grupos = [g for g in ajustes["hooks"]["PreToolUse"]
              if any("candado_configs_de_calidad.py" in h["command"] for h in g["hooks"])]
    assert len(grupos) == 1
    return grupos[0]


def test_el_candado_esta_enchufado_en_la_configuracion_del_proyecto() -> None:
    """Sin esta entrada en `.claude/settings.json` el candado existe pero nadie lo llama."""
    assert set(_grupo_enchufado()["matcher"].split("|")) >= {"Edit", "Write", "MultiEdit", "NotebookEdit", "Bash"}


def test_el_comando_enchufado_de_verdad_deniega() -> None:
    """Corre el comando EXACTO del settings.json: un `true # candado_…py` pasaría el test de arriba."""
    comando = _grupo_enchufado()["hooks"][0]["command"]
    entrada = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "pytest.ini", "content": ""},
                          "agent_id": "a1"})
    r = subprocess.run(["bash", "-c", comando], input=entrada, capture_output=True, text=True, timeout=10,
                       env={"CLAUDE_PROJECT_DIR": str(_RAIZ), "PATH": "/usr/bin:/bin:" + str(Path(sys.executable).parent)})
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny", shlex.quote(comando)
