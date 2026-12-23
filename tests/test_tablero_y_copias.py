"""Contrato de `scripts/tablero_ventanas.sh` y `scripts/informe_de_copias.sh` (SCMP §2.1, proceso).

El riesgo del informe es clasificar como SEGURA una copia con trabajo que solo existe ahí; el del
tablero, que dos ventanas se pisen. Corre contra un repositorio de git real en `tmp_path`.
"""
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Dict

import pytest

RAIZ = Path(__file__).resolve().parents[1]
TABLERO = RAIZ / "scripts/tablero_ventanas.sh"
INFORME = RAIZ / "scripts/informe_de_copias.sh"

pytestmark = pytest.mark.skipif(
    shutil.which("flock") is None or not Path("/proc/self").exists(),
    reason="los scripts usan flock y /proc (Linux)",
)


class Repo:
    def __init__(self, base: Path) -> None:
        self.base, self.dir = base, base / "repo"
        self.env: Dict[str, str] = {
            **{k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "SAMD_"))},
            "SAMD_VENTANAS_DIR": str(base / "tablero"),
            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "prueba@localhost",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "prueba@localhost",
        }
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(base / "origen")], check=True, env=self.env)
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.dir)], check=True, env=self.env)
        (self.dir / ".gitignore").write_text(".env\nvenv\n__pycache__/\n")
        mapa = self.dir / "docs/00_master/MASTER_MAP.md"
        mapa.parent.mkdir(parents=True)
        mapa.write_text("# Mapa\n\nVersión: v1.4.\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.git("remote", "add", "origin", str(base / "origen"))
        self.git("push", "-q", "origin", "main")

    def git(self, *args: str, en: Path | None = None) -> None:
        subprocess.run(["git", "-C", str(en or self.dir), *args], check=True, env=self.env, capture_output=True)

    def sh(self, script: Path, *args: str) -> "subprocess.CompletedProcess[str]":
        return subprocess.run(["bash", str(script), *args], cwd=self.dir, env=self.env,
                              capture_output=True, text=True, timeout=60)

    def copia(self, nombre: str, *extra: str) -> Path:
        ruta = self.dir / ".claude/worktrees" / nombre
        self.git("worktree", "add", "-q", *(extra or ("-b", nombre)), str(ruta))
        return ruta

    def clase(self, nombre: str) -> str:
        r = self.sh(INFORME)
        assert r.returncode == 0, r.stderr
        return next(x for x in r.stdout.splitlines() if x.startswith(nombre + " "))


@pytest.fixture
def repo(tmp_path: Path) -> Repo:
    return Repo(tmp_path)


# --- informe_de_copias.sh ----------------------------------------------------

def test_copia_limpia_y_publicada_es_segura(repo: Repo) -> None:
    c = repo.copia("limpia")
    (c / "__pycache__").mkdir()
    (c / "__pycache__/x.pyc").write_text("se regenera")
    (c / "venv").symlink_to(repo.dir)
    assert repo.clase("limpia").rstrip().endswith(" SEGURA")


@pytest.mark.parametrize("archivo, motivo", [
    ("nuevo.py", "cambios sin guardar"),
    (".gitignore", "cambios sin guardar"),
    (".env", "ignorados por git"),  # `git worktree remove` lo borraría sin avisar
])
def test_trabajo_que_solo_existe_ahi_es_revisar(repo: Repo, archivo: str, motivo: str) -> None:
    c = repo.copia("sucia")
    previo = (c / archivo).read_text() if (c / archivo).exists() else ""
    (c / archivo).write_text(previo + "algo\n")
    linea = repo.clase("sucia")
    assert "REVISAR" in linea and motivo in linea


def test_commits_locales_seguros_solo_si_hay_rama(repo: Repo) -> None:
    for nombre, extra in (("conrama", ("-b", "conrama")), ("suelta", ("--detach",))):
        c = repo.copia(nombre, *extra)
        (c / "a.txt").write_text(nombre)
        repo.git("add", "a.txt", en=c)
        repo.git("commit", "-qm", nombre, en=c)
    assert "SEGURA*" in repo.clase("conrama")
    assert "REVISAR (commits sin rama)" in repo.clase("suelta")


def test_no_tocar_si_hay_proceso_dentro_o_la_declaro_una_ventana(repo: Repo) -> None:
    c = repo.copia("viva")
    p = subprocess.Popen(["sleep", "30"], cwd=c)
    try:
        assert "NO TOCAR (hay un proceso dentro)" in repo.clase("viva")
    finally:
        p.kill()
        p.wait()
    repo.sh(TABLERO, "declarar", "Ventana (B)", "viva", "frontend")
    assert "NO TOCAR (la declaró «Ventana (B)»)" in repo.clase("viva")


def test_si_no_se_pueden_ver_los_procesos_no_dice_segura(repo: Repo) -> None:
    repo.copia("incierta")
    falso = repo.base / "bin/find"
    falso.parent.mkdir()
    falso.write_text("#!/bin/sh\nexit 1\n")
    falso.chmod(0o755)
    repo.env["PATH"] = f"{falso.parent}:{repo.env['PATH']}"
    assert "REVISAR (no se puede saber si hay un proceso dentro)" in repo.clase("incierta")


def test_un_readlink_que_corta_en_el_primer_error_no_oculta_procesos(repo: Repo) -> None:
    """Lo cazó el CI: con ese `readlink` la copia en uso salía SEGURA."""
    c = repo.copia("viva")
    falso = repo.base / "bin/readlink"
    falso.parent.mkdir()
    falso.write_text("#!/bin/sh\nexit 1\n")
    falso.chmod(0o755)
    repo.env["PATH"] = f"{falso.parent}:{repo.env['PATH']}"
    p = subprocess.Popen(["sleep", "30"], cwd=c)
    try:
        assert "NO TOCAR (hay un proceso dentro)" in repo.clase("viva")
    finally:
        p.kill()
        p.wait()


def test_una_copia_que_git_no_puede_leer_no_es_segura(repo: Repo) -> None:
    c = repo.copia("rota")
    (c / ".git").write_text("gitdir: /no/existe\n")
    assert "REVISAR (git no pudo leerla)" in repo.clase("rota")


# --- tablero_ventanas.sh -----------------------------------------------------

def test_declarar_reemplaza_y_cerrar_quita_solo_la_suya(repo: Repo) -> None:
    repo.sh(TABLERO, "declarar", "A.1", "rama-a", "app/")
    repo.sh(TABLERO, "declarar", "AX1", "rama-x", "docs/")
    repo.sh(TABLERO, "declarar", "A.1", "rama-a2", "tests/")
    ver = repo.sh(TABLERO, "ver").stdout
    assert "rama-a2" in ver and "rama-a ·" not in ver and "rama-x" in ver
    assert "Cerrado" in repo.sh(TABLERO, "cerrar", "A.1").stdout  # el punto es literal, no regex
    ver = repo.sh(TABLERO, "ver").stdout
    assert "rama-a2" not in ver and "rama-x" in ver
    assert "No había" in repo.sh(TABLERO, "cerrar", "A.1").stdout


def test_declaraciones_simultaneas_no_se_pierden(repo: Repo) -> None:
    ps = [subprocess.Popen(["bash", str(TABLERO), "declarar", f"v{i}", f"r{i}", "x"], cwd=repo.dir,
                           env=repo.env, stdout=subprocess.DEVNULL) for i in range(12)]
    assert all(p.wait(timeout=60) == 0 for p in ps)
    ver = repo.sh(TABLERO, "ver").stdout
    assert all(f"v{i} · r{i} ·" in ver for i in range(12))


def test_versiones_muestra_el_choque_entre_ramas(repo: Repo) -> None:
    c = repo.copia("otra")
    (c / "docs/00_master/MASTER_MAP.md").write_text("Versión: v1.5.\n")
    repo.git("commit", "-qam", "sube", en=c)
    lineas = {x.split()[0]: x.split()[1:] for x in repo.sh(TABLERO, "versiones").stdout.splitlines()[1:3]}
    assert lineas["origin/main"][0] == "v1.4" and lineas["otra"][0] == "v1.5"
    assert lineas["otra"][1] == "?"  # un documento sin versión no se inventa


def test_pesado_uno_a_la_vez_y_devuelve_el_codigo(repo: Repo) -> None:
    assert repo.sh(TABLERO, "pesado", "A", "--", "bash", "-c", "exit 7").returncode == 7
    p = subprocess.Popen(["bash", str(TABLERO), "pesado", "A", "--", "sleep", "30"], cwd=repo.dir, env=repo.env,
                         start_new_session=True)
    try:
        for _ in range(100):
            if "OCUPADO: A · sleep 30" in repo.sh(TABLERO, "ver").stdout:
                break
            time.sleep(0.05)
        r = repo.sh(TABLERO, "pesado", "B", "--", "true")
        assert r.returncode == 3 and "sleep 30" in r.stderr
    finally:
        os.killpg(p.pid, 9)
        p.wait()
    assert repo.sh(TABLERO, "pesado", "B", "--", "true").returncode == 0  # el candado muere con su proceso
