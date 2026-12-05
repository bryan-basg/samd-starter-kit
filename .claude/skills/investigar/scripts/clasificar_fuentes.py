#!/usr/bin/env python3
"""Clasifica cada URL de un informe contra `fuentes_oficiales.json`.

Uso:
    python3 clasificar_fuentes.py informe.md

Imprime cada URL con su clase (🔬 científica · 🏛️ oficial · 🏭 fabricante · ⚠️ fuera de lista)
y sale con 1 si hay alguna ⚠️: esas van al refutador y, si sostienen un dato clínico o
normativo, el dato queda «no verificado».
"""
import json
import pathlib
import re
import sys
from typing import Dict, List, Tuple
from urllib.parse import urlparse

LISTA = pathlib.Path(__file__).resolve().parents[1] / "fuentes_oficiales.json"
URL = re.compile(r"https?://[^\s<>()\[\]\"'`|]+")
DOI = re.compile(r"/10\.\d{4,9}/")
ICONO = {"cientificas": "🔬 científica", "oficiales": "🏛️ oficial", "fabricantes": "🏭 fabricante",
         "doi_suelto": "⚠️ fuera de lista (trae un DOI: abrilo en https://doi.org/ y citá ESA fuente)"}


def cargar() -> Dict[str, List[str]]:
    datos = json.loads(LISTA.read_text(encoding="utf-8"))
    return {k: v for k, v in datos.items() if not k.startswith("_")}


def clase(url: str, lista: Dict[str, List[str]]) -> str:
    dominio = (urlparse(url).hostname or "").lower().removeprefix("www.")
    for nombre, dominios in lista.items():
        if any(dominio == d or dominio.endswith("." + d) for d in dominios):
            return nombre
    # Un DOI en la ruta de un dominio cualquiera (un blog, un redirector) NO convierte la página en
    # científica: el DOI no se resolvió y la página puede decir otra cosa. Va al refutador igual.
    return "doi_suelto" if DOI.search(url) else "fuera"


def clasificar(texto: str, lista: Dict[str, List[str]]) -> List[Tuple[str, str]]:
    vistas = dict.fromkeys(u.rstrip(".,;:") for u in URL.findall(texto))
    return [(clase(u, lista), u) for u in vistas]


def main() -> int:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    filas = clasificar(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"), cargar())
    for c, u in sorted(filas, key=lambda f: f[0] not in ("fuera", "doi_suelto")):
        print(f"{ICONO.get(c, '⚠️ fuera de lista')} | {u}")
    fuera = sum(c in ("fuera", "doi_suelto") for c, _ in filas)
    print(f"\n{len(filas)} fuentes · {fuera} fuera de lista")
    return 1 if fuera else 0


if __name__ == "__main__":
    sys.exit(main())
