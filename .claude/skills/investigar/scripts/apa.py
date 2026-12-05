"""Referencias APA 7 en español desde el registro oficial de cada DOI.

Uso:
    python3 apa.py dois.txt CACHE [--ajustes ajustes.json]

`dois.txt`: una línea `clave DOI` por fuente. `CACHE`: carpeta donde se guarda el
CSL-JSON de cada DOI (no se vuelve a pedir si ya está). `ajustes.json` (opcional):
{"keep": {"clave": ["Nombre", "Propio"]}, "titulos": {"clave": "Título exacto."},
 "paginas": {"clave": "875–880"}, "articulo": {"clave": "CD011119"}}

Imprime la cita en el texto y la referencia (HTML con <i>) de cada fuente,
ordenadas como pide APA. Revisá a ojo los nombres propios de los títulos.
"""
import html
import json
import pathlib
import re
import sys
import urllib.request
from typing import Any, Dict, List, Optional, Set, Tuple

# Siglas y nombres propios que nunca bajan a minúscula. Sumá los de tu dominio clínico;
# los de una sola fuente van en `ajustes.json` (clave `keep`).
PROTEGIDAS = {"ADHD", "CBT", "MMWR", "PROMs", "PHQ-9", "GAD-7", "FDA", "WHO", "COVID-19", "AI", "EU"}
LETRA = re.compile(r"[A-Za-zÁÉÍÓÚáéíóúÑñ]")


def bajar(doi: str, destino: pathlib.Path) -> Any:
    if destino.exists():
        return json.loads(destino.read_text())
    req = urllib.request.Request(f"https://doi.org/{doi}",
                                 headers={"Accept": "application/vnd.citationstyles.csl+json"})
    with urllib.request.urlopen(req, timeout=25) as r:
        datos = json.loads(r.read())
    # Se guarda solo lo que ya parseó: una página de error no queda en la caché.
    destino.write_text(json.dumps(datos, ensure_ascii=False))
    return datos


def sentence(t: str, keep: Set[str]) -> str:
    """Mayúscula solo inicial (APA), respetando siglas y nombres propios de `keep`."""
    t = html.unescape(t).strip().replace("‐", "-")
    out, first = [], True
    for w in t.split(" "):
        res = []
        for i, sg in enumerate(re.split(r"([-/])", w)):
            core = re.sub(r"[^\wÁÉÍÓÚáéíóúñÑ]", "", sg)
            if first and i == 0:
                m = LETRA.search(sg)
                if m and sg[m.start()].islower():
                    sg = sg[:m.start()] + sg[m.start()].upper() + sg[m.start() + 1:]
            elif core and core[0].isupper() and core[1:].islower() and core not in keep:
                j = sg.index(core[0])
                sg = sg[:j] + sg[j].lower() + sg[j + 1:]
            res.append(sg)
        w = "".join(res)
        out.append(w)
        first = w.endswith(":") or w.endswith("?")
    return " ".join(out)


def inicial(g: str) -> str:
    r = ""
    for p in re.split(r"(\s+|-)", g.strip()):
        if p == "-":
            r = r.rstrip() + "-"
        elif p.strip():
            r += p[0] + ". "
    return r.strip()


def autor(a: Dict[str, Any]) -> Optional[str]:
    if a.get("literal") or a.get("name"):
        return str(a.get("literal") or a["name"])
    fam = a.get("family", "").strip()
    if not fam:
        return None
    if fam.isupper() and len(fam) > 3:
        fam = fam.title()
    return f"{fam}, {inicial(a['given'])}" if a.get("given") else fam


def autores(xs: List[str]) -> str:
    if len(xs) == 1:
        return xs[0]
    if len(xs) <= 20:
        return ", ".join(xs[:-1]) + " y " + xs[-1]
    return ", ".join(xs[:19]) + ", . . . " + xs[-1]


def anio(j: Dict[str, Any]) -> Any:
    for k in ("published-print", "issued"):
        v = j.get(k) or {}
        if v.get("date-parts"):
            return v["date-parts"][0][0]


def referencia(clave: str, j: Dict[str, Any], aj: Dict[str, Any]) -> Tuple[str, str]:
    xs = [x for x in (autor(a) for a in j.get("author", [])) if x]
    loc = f"<i>{html.unescape(j.get('container-title', ''))}</i>"
    if j.get("volume"):
        loc += f", <i>{j['volume']}</i>"
    if j.get("issue"):
        loc += f"({j['issue']})"
    pag, art = j.get("page"), j.get("article-number")
    if clave in aj.get("articulo", {}):
        loc += f", Artículo {aj['articulo'][clave]}"
    elif clave in aj.get("paginas", {}):
        loc += ", " + aj["paginas"][clave]
    elif pag and "-" in str(pag):
        loc += ", " + str(pag).replace("-", "–")
    elif art:
        loc += f", Artículo {art}"
    elif pag:
        loc += f", {pag}"
    titulo = j["title"] if isinstance(j["title"], str) else j["title"][0]
    keep = PROTEGIDAS | set(aj.get("keep", {}).get(clave, []))
    t = aj.get("titulos", {}).get(clave) or sentence(titulo, keep)
    if not t.endswith((".", "?")):
        t += "."
    y = anio(j)
    if not xs:
        # APA 7, sin autor: el título pasa al lugar del autor.
        corto = " ".join(t.rstrip(".").split()[:4])
        return f"«{corto}», {y}", f"{t} ({y}). {loc}. https://doi.org/{j['DOI']}"
    a1 = xs[0].split(",")[0]
    if len(xs) == 1:
        cita = f"{a1}, {y}"
    elif len(xs) == 2:
        cita = f"{a1} y {xs[1].split(',')[0]}, {y}"
    else:
        cita = f"{a1} et al., {y}"
    return cita, f"{autores(xs)} ({y}). {t} {loc}. https://doi.org/{j['DOI']}"


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    dois, cache = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    cache.mkdir(parents=True, exist_ok=True)
    aj = {}
    if "--ajustes" in sys.argv:
        aj = json.loads(pathlib.Path(sys.argv[sys.argv.index("--ajustes") + 1]).read_text())
    filas = []
    for linea in dois.read_text().splitlines():
        if not linea.strip():
            continue
        clave, doi = linea.split()[:2]
        try:
            filas.append((clave, *referencia(clave, bajar(doi, cache / f"{clave}.json"), aj)))
        except Exception as e:  # el DOI no resolvió: se dice, no se inventa
            filas.append((clave, "NO RESOLVIÓ", f"{doi} — {e}"))
    for clave, cita, ref in sorted(filas, key=lambda f: f[2].lower()):
        print(f"{clave}\t({cita})\t{ref}")


if __name__ == "__main__":
    main()
