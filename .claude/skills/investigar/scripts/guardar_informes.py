"""Guarda COMPLETO el informe final de cada subagente (y el encargo que recibió).

Los informes viven solo en los registros temporales de la sesión
(`/tmp/.../tasks/<id>.output`, JSONL) y se borran al reiniciar. Este script los
extrae sin pasar por el contexto del orquestador.

Uso:
    python3 guardar_informes.py DESTINO mapa.json
`mapa.json`: {"<agentId>": {"nombre": "03_epidemiologia", "tanda": "1-investigacion",
              "archivo": "/tmp/.../tasks/<agentId>.output"}}
"""
import json
import pathlib
import sys
from typing import Optional, Tuple


def extraer(ruta: pathlib.Path) -> Tuple[str, str, Optional[str], Optional[str]]:
    encargo, informe, ultimo_texto, inicio, fin = "", "", "", None, None
    for linea in pathlib.Path(ruta).read_text().splitlines():
        try:
            j = json.loads(linea)
        except json.JSONDecodeError:
            continue
        ts = j.get("timestamp")
        if ts:
            inicio = inicio or ts
            fin = ts
        msg = j.get("message")
        if not isinstance(msg, dict):
            continue
        cont = msg.get("content")
        if j.get("type") == "user" and not encargo:
            if isinstance(cont, str):
                encargo = cont
            elif isinstance(cont, list):
                encargo = "\n".join(c.get("text", "") for c in cont if c.get("type") == "text")
        if isinstance(cont, list):
            for c in cont:
                if c.get("type") == "tool_use" and c.get("name") == "SubagentHandback":
                    informe = c.get("input", {}).get("message", informe)
                elif msg.get("role") == "assistant" and c.get("type") == "text" and c.get("text", "").strip():
                    ultimo_texto = c["text"]  # respaldo si el agente no entregó hand-back
    return encargo.strip(), (informe or ultimo_texto).strip(), inicio, fin


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    destino = pathlib.Path(sys.argv[1])
    mapa = json.loads(pathlib.Path(sys.argv[2]).read_text())
    indice = []
    for aid, meta in mapa.items():
        encargo, informe, inicio, fin = extraer(meta["archivo"])
        carpeta = destino / meta["tanda"]
        carpeta.mkdir(parents=True, exist_ok=True)
        f = carpeta / f"{meta['nombre']}.md"
        estado = "completo" if informe else "SIN INFORME FINAL (el agente no entregó hand-back)"
        f.write_text(f"# {meta['nombre']}\n\n- Agente: `{aid}` · tanda: {meta['tanda']}\n"
                     f"- Inicio: {inicio} · fin: {fin}\n- Estado: {estado}\n\n"
                     f"## Encargo recibido\n\n{encargo}\n\n## Informe final (literal)\n\n{informe}\n",
                     encoding="utf-8")
        indice.append(f"| {meta['tanda']} | [{meta['nombre']}]({meta['tanda']}/{meta['nombre']}.md) | {estado} | {len(informe.split())} palabras |")
    (destino / "INDICE.md").write_text(
        "# Índice de informes completos\n\n| Tanda | Informe | Estado | Largo |\n|---|---|---|---|\n"
        + "\n".join(sorted(indice)) + "\n", encoding="utf-8")
    print("\n".join(sorted(indice)))


if __name__ == "__main__":
    main()
