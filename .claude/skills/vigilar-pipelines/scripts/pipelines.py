#!/usr/bin/env python3
"""Estado de TODOS los workflows de GitHub Actions. Solo lectura (`gh`).

  pipelines.py                 los activos: rojos (desde cuándo y qué paso) y programados MUDOS
  pipelines.py --commit SHA    foto de los flujos de un push (salida 0 verde · 1 rojo · 2 en curso)
  pipelines.py --seguir SHA    imprime solo los cambios y termina cuando terminan todos
                               (2 si en 10 min no arrancó ningún flujo; 3 si el SHA no existe)
"""
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

RAIZ = Path(__file__).resolve().parents[4]
# Rama principal del repo (la que dispara CI y despliegues). El kit usa `main`.
RAMA = os.environ.get("SAMD_RAMA_PRINCIPAL", "main")
ROJOS = {"failure", "timed_out", "startup_failure", "action_required"}
# Una corrida cancelada (reemplazada por un push nuevo) o saltada no es veredicto.
NEUTRAS = {"cancelled", "skipped"}
# GitHub atrasa los programados, y mucho: en el repo del kit, 30 corridas seguidas de un cron
# diario llegaron con 6,5 h a 22,5 h de atraso (refutación del 2026-12-04). Con 6 h de gracia
# el informe daba MUDOS falsos ~15 % de las horas. Antes de este margen no es silencio.
GRACIA = timedelta(hours=float(os.environ.get("SAMD_GRACIA_HORAS", "24")))


def gh(*args: str) -> Any:
    r = subprocess.run(["gh", *args], capture_output=True, text=True, cwd=RAIZ, timeout=90)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[:200] or "gh falló")
    return json.loads(r.stdout or "null")


def momento(texto: str) -> datetime:
    return datetime.fromisoformat(texto.replace("Z", "+00:00"))


_NOMBRES = {n: i for i, n in enumerate(["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"])}
_NOMBRES.update({n: i + 1 for i, n in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])})


def campo(expr: str, minimo: int, maximo: int) -> Set[int]:
    """Valores de un campo cron: `*`, listas, rangos, pasos y nombres (`MON-FRI`, `JAN`)."""
    expr = re.sub(r"[A-Za-z]{3}", lambda m: str(_NOMBRES[m.group().upper()]), expr)
    valores: Set[int] = set()
    for parte in expr.split(","):
        rango, _, paso = parte.partition("/")
        if rango == "*":
            a, b = minimo, maximo
        elif "-" in rango:
            a, b = (int(x) for x in rango.split("-"))
        else:
            a = int(rango)
            b = maximo if paso else a
        valores.update(range(a, b + 1, int(paso or 1)))
    return valores


def ultimo_disparo(cron: str, antes_de: datetime) -> Optional[datetime]:
    """Última vez que el cron debió dispararse antes de `antes_de` (máx. 92 días atrás)."""
    mi, ho, dm, me, ds = cron.split()
    minutos, horas = campo(mi, 0, 59), campo(ho, 0, 23)
    dias, meses = campo(dm, 1, 31), campo(me, 1, 12)
    semana = {d % 7 for d in campo(ds, 0, 7)} if ds != "*" else set(range(7))
    for atras in range(93):
        d = (antes_de - timedelta(days=atras)).replace(second=0, microsecond=0)
        por_mes, por_semana = d.day in dias, (d.weekday() + 1) % 7 in semana
        # Cron estándar: con día del mes Y de la semana fijados, basta uno.
        toca = (por_mes or por_semana) if dm != "*" and ds != "*" else (por_mes and por_semana)
        if d.month not in meses or not toca:
            continue
        for h in sorted(horas, reverse=True):
            for m in sorted(minutos, reverse=True):
                f = d.replace(hour=h, minute=m)
                if f < antes_de:
                    return f
    return None


def texto_de(ruta: str) -> str:
    try:
        return (RAIZ / ruta).read_text(encoding="utf-8")
    except OSError:
        return ""


def crones(texto: str) -> List[str]:
    return [c.strip() for c in re.findall(r"^\s*-\s*cron:\s*[\"']?([^\"'#\n]+)", texto, re.M)]


_DISPAROS_SOLOS = r"(?:push|schedule|workflow_run)"


def corre_solo(texto: str) -> bool:
    """¿Lo dispara un push, el calendario u otro flujo? Si no, es de PR o manual.

    Acepta las tres formas del `on:` de GitHub Actions: `on: push`, `on: [push, …]` y el bloque
    con cualquier indentación. Solo mira DENTRO del bloque `on:`, no un job que se llame `push`.
    """
    en_linea = re.search(r"^[\"']?on[\"']?:[ \t]*(\S.*)$", texto, re.M)
    if en_linea and not en_linea.group(1).startswith("#"):
        return bool(re.search(rf"\b{_DISPAROS_SOLOS}\b", en_linea.group(1)))
    bloque = re.search(r"^[\"']?on[\"']?:[ \t]*(?:#.*)?\n((?:[ \t]+.*\n|[ \t]*\n)*)", texto + "\n", re.M)
    if not bloque:
        return False
    sangria = re.search(r"^([ \t]+)\S", bloque.group(1), re.M)
    if not sangria:
        return False
    nivel = re.escape(sangria.group(1))
    return bool(re.search(rf"^{nivel}{_DISPAROS_SOLOS}\s*:", bloque.group(1), re.M))


def pasos_rojos(run_id: int) -> str:
    jobs = gh("run", "view", str(run_id), "--json", "jobs")["jobs"]
    rojos = [
        j["name"][:45] + " → " + (", ".join(s["name"][:50] for s in j["steps"] if s["conclusion"] in ROJOS) or j["conclusion"])
        for j in jobs
        if j["conclusion"] in ROJOS
    ]
    return " · ".join(rojos[:3]) or "sin job rojo (¿cortado antes de arrancar?)"


_CAMPOS = "databaseId,status,conclusion,createdAt,event,headBranch,headSha"


def evaluar(f: Dict[str, Any], ahora: datetime, rojos: List[str], mudos: List[str],
            verdes: List[str], aparte: List[str]) -> None:
    texto = texto_de(f["path"])
    for cron in crones(texto):
        debio = ultimo_disparo(cron, ahora - GRACIA)
        # Consulta propia: las corridas de push y de PR pueden tapar a las programadas.
        programadas = gh("run", "list", "--workflow", str(f["id"]), "--event", "schedule",
                         "--branch", RAMA, "-L", "1", "--json", "createdAt")
        ultima = momento(programadas[0]["createdAt"]) if programadas else None
        if debio and (ultima is None or ultima < debio - timedelta(minutes=10)):
            mudos.append(f"{f['name']}: debió correr {debio:%d-%m %H:%M} UTC; última programada "
                         + (f"{ultima:%d-%m %H:%M}" if ultima else "NINGUNA"))
    corridas = gh("run", "list", "--workflow", str(f["id"]), "--branch", RAMA, "-L", "40", "--json", _CAMPOS)
    hechas = [r for r in corridas if r["event"] != "pull_request" and r["status"] == "completed"
              and r["conclusion"] not in NEUTRAS]
    if not hechas or (texto and not corre_solo(texto)):
        aparte.append(f["name"] + (f" ({hechas[0]['conclusion']} {hechas[0]['createdAt'][:10]})" if hechas else ""))
        return
    u = hechas[0]
    if u["conclusion"] not in ROJOS:
        verdes.append(f"{f['name']} ({u['createdAt'][5:10]})")
        return
    racha = []
    for r in hechas:
        if r["conclusion"] not in ROJOS:
            break
        racha.append(r)
    cortada = "≥" if len(racha) == len(hechas) else ""
    rojos.append(f"{f['name']} [{u['conclusion']}] {u['createdAt'][5:10]} {u['headSha'][:9]} · racha {cortada}{len(racha)} "
                 f"desde {racha[-1]['createdAt'][:10]} · run {u['databaseId']}\n     {pasos_rojos(u['databaseId'])}")


def todos() -> int:
    ahora = datetime.now(timezone.utc)
    flujos = gh("workflow", "list", "--all", "--limit", "80", "--json", "name,state,path,id")
    rojos: List[str] = []
    mudos: List[str] = []
    verdes: List[str] = []
    aparte: List[str] = []
    sin_evaluar: List[str] = []
    for f in sorted(flujos, key=lambda x: str(x["name"])):
        if not f["path"].startswith(".github/workflows/"):
            continue
        if f["state"] == "disabled_manually":
            # Apagado a propósito: se informa, pero no es silencio ni pinta el semáforo.
            aparte.append(f"{f['name']} (desactivado a mano)")
            continue
        if f["state"] != "active":
            mudos.append(f"{f['name']}: {f['state']}")
            continue
        # Un flujo que no se puede leer no tumba el informe de los demás.
        try:
            evaluar(f, ahora, rojos, mudos, verdes, aparte)
        except (RuntimeError, subprocess.TimeoutExpired, ValueError, KeyError) as e:
            sin_evaluar.append(f"{f['name']}: {str(e)[:100]}")
    for titulo, lista in (("🔴 ROJOS", rojos), ("🔇 MUDOS (debían correr y no hay rastro)", mudos),
                          ("⚠️ SIN EVALUAR (no se pudo leer)", sin_evaluar)):
        print(f"{titulo}: {len(lista)}")
        for x in lista:
            print("  ·", x)
    print(f"🟢 VERDES: {len(verdes)} — " + " · ".join(verdes))
    print(f"⚪ SOLO PR O MANUAL (no se juzgan; última en la rama principal): {len(aparte)} — " + " · ".join(aparte))
    graves = dependabot()
    return 1 if rojos or mudos or sin_evaluar or graves else 0


# Los perdones ya declarados en los controles de CI: una alerta grave perdonada ahí
# tiene ficha y fecha de caducidad, así que no se vuelve a contar como alarma.
# Adaptá la lista a tus controles: un archivo que no existe se salta.
_ARCHIVOS_PERDON = (".trivyignore.yaml", ".trivyignore", "scripts/ci_npm_audit_veredicto.py")
_ID_AVISO = re.compile(r"GHSA(?:-[0-9a-z]{4}){3}|CVE-\d{4}-\d+")
_GRAVES = {"high", "critical"}


def perdonados() -> Set[str]:
    """IDs perdonados en los controles del CI. Los COMENTARIOS no perdonan: un «vacío desde …:
    GHSA-…» o un ejemplo comentado no es un perdón vigente. La caducidad no se mira acá: la juzga
    el propio control del CI (un tolerado vencido lo pone en rojo)."""
    ids: Set[str] = set()
    for nombre in _ARCHIVOS_PERDON:
        ruta = RAIZ / nombre
        if ruta.exists():
            sin_comentarios = re.sub(r"#.*", "", ruta.read_text(encoding="utf-8"))
            ids.update(_ID_AVISO.findall(sin_comentarios))
    return ids


def graves_sin_perdon(altas: List[Dict[str, Any]], perdon: Set[str]) -> List[str]:
    """Una línea por paquete con alertas high/critical que ningún control perdona."""
    por_paquete: Dict[str, List[Dict[str, Any]]] = {}
    for a in altas:
        aviso = a["security_advisory"]
        if aviso["severity"] not in _GRAVES or {aviso["ghsa_id"], aviso.get("cve_id")} & perdon:
            continue
        por_paquete.setdefault(a["dependency"]["package"]["name"], []).append(a)
    lineas = []
    for nombre, grupo in sorted(por_paquete.items()):
        dep = grupo[0]["dependency"]
        alcance = "desarrollo: no viaja a la app" if dep.get("scope") == "development" else "VIAJA A LA APP"
        parche = grupo[0]["security_vulnerability"].get("first_patched_version") or {}
        desde = min(a["created_at"][:10] for a in grupo)
        lineas.append(f"{nombre} ×{len(grupo)} ({alcance}) · {dep['manifest_path']} · "
                      f"parche {parche.get('identifier', 'SIN PARCHE')} · desde {desde}")
    return lineas


def dependabot() -> List[str]:
    """Imprime el resumen y devuelve las graves sin perdón (que pintan el semáforo)."""
    try:
        altas = gh("api", "repos/{owner}/{repo}/dependabot/alerts?state=open&per_page=100")
        graves = graves_sin_perdon(altas, perdonados())
    except (RuntimeError, KeyError, TypeError, subprocess.TimeoutExpired) as e:
        print("📦 Dependabot: no se pudo leer:", str(e)[:100])
        return []
    n: Dict[str, int] = {}
    for a in altas:
        n[a["security_advisory"]["severity"]] = n.get(a["security_advisory"]["severity"], 0) + 1
    tope = " (⚠️ 100 = tope de una página: puede haber más)" if len(altas) >= 100 else ""
    print(f"📦 Dependabot abiertas: {len(altas)}{tope} {n}")
    print(f"🚨 DEPENDABOT GRAVES SIN PERDÓN: {len(graves)}")
    for x in graves:
        print("  ·", x)
    return graves


def sha_completo(sha: str) -> Optional[str]:
    """`gh run list --commit` exige el SHA entero; un SHA que no existe da None."""
    r = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{sha}^{{commit}}"],
                       capture_output=True, text=True, cwd=RAIZ)
    return r.stdout.strip() or None


def del_commit(sha: str) -> List[Dict[str, Any]]:
    corridas = gh("run", "list", "--commit", sha, "--limit", "100",
                  "--json", "databaseId,status,conclusion,name,headSha,event,createdAt")
    # Las programadas que GitHub corre DÍAS después sobre el mismo SHA no son de este envío.
    return [r for r in corridas if r["event"] not in ("pull_request", "schedule")]


def linea(r: Dict[str, Any]) -> str:
    return f"{r['conclusion'] or r['status']} | {r['name']} | {r['databaseId']}"


# Si en este tiempo no arrancó ningún flujo, el push no disparó nada (filtros de rutas).
ESPERA_SIN_CORRIDAS = 600
# Tope total: un despliegue que espera aprobación (`environment` con revisores) o un `gh` caído
# para siempre no pueden dejar el seguimiento colgado. Salida 2 = sigue en curso.
TOPE_SEGUIR = int(float(os.environ.get("SAMD_TOPE_SEGUIR_HORAS", "3")) * 3600)


def seguir(sha: str) -> int:
    vistas: Set[str] = set()
    quietas, fallos, inicio = 0, 0, time.time()
    while True:
        if time.time() - inicio > TOPE_SEGUIR:
            print(f"CI SIN TERMINAR tras {TOPE_SEGUIR // 3600} h para {sha[:9]}: algo espera "
                  "(¿una aprobación de `environment`?) o `gh` no responde. Revisalo a mano.", flush=True)
            return 2
        try:
            rs = del_commit(sha)
            fallos = 0
        except (RuntimeError, subprocess.TimeoutExpired, ValueError) as e:
            fallos += 1
            if fallos in (5, 40):
                print(f"gh no responde ({fallos} intentos): {e}", flush=True)
            time.sleep(45)
            continue
        for r in rs:
            # Un aviso disparado por `workflow_run` (p. ej. «main en rojo») corre una vez por flujo: solo interesa si falla.
            if r["status"] != "completed" or (r["event"] == "workflow_run" and r["conclusion"] == "success"):
                continue
            if linea(r) not in vistas:
                vistas.add(linea(r))
                print(linea(r), flush=True)
                if r["conclusion"] in ROJOS:
                    print("   ", pasos_rojos(r["databaseId"]), flush=True)
        if not rs and time.time() - inicio > ESPERA_SIN_CORRIDAS:
            print(f"CI TERMINADO: NINGÚN flujo arrancó para {sha[:9]} en {ESPERA_SIN_CORRIDAS // 60} min", flush=True)
            return 2
        pendientes = [r for r in rs if r["status"] != "completed"]
        quietas = quietas + 1 if rs and not pendientes else 0
        # Dos miradas quietas y 3 min: los `workflow_run` nacen tarde.
        if quietas >= 2 and time.time() - inicio > 180:
            malos = [r["name"] for r in rs if r["conclusion"] in ROJOS]
            print("CI TERMINADO:", f"ROJO {malos}" if malos else f"VERDE ({len(rs)} corridas)", flush=True)
            return 1 if malos else 0
        time.sleep(45)


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] in ("--commit", "--seguir"):
        sha = sha_completo(sys.argv[2])
        if sha is None:
            print(f"No existe el commit {sys.argv[2]} en este repositorio.")
            return 3
        if sys.argv[1] == "--seguir":
            return seguir(sha)
        rs = del_commit(sha)
        for r in sorted(rs, key=linea):
            print(linea(r))
        if not rs or any(r["status"] != "completed" for r in rs):
            return 2
        return 1 if any(r["conclusion"] in ROJOS for r in rs) else 0
    if len(sys.argv) > 1:
        print(__doc__)
        return 3
    return todos()


if __name__ == "__main__":
    sys.exit(main())
