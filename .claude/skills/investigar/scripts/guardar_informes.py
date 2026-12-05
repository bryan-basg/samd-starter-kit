"""Guarda COMPLETO el informe final de cada subagente (y el encargo que recibió).

Los informes viven en los registros JSONL de la sesión (`.../tasks/<id>.output`, que
puede ser un enlace a `~/.claude/projects/...`): no son un lugar para guardar
evidencia (la limpieza o un cambio de máquina se los lleva) y son ilegibles para un
auditor. Este script los extrae sin pasar por el contexto del orquestador.

Estado: «completo» SOLO si el agente entregó su informe final (hand-back). Si no, se
guarda su último texto como respaldo y se marca como CORTADO: puede ser una frase a
medias de un agente interrumpido, no un informe.

Uso:
    python3 guardar_informes.py DESTINO mapa.json
`mapa.json`: {"<agentId>": {"nombre": "03_epidemiologia", "tanda": "1-investigacion",
              "archivo": "/tmp/.../tasks/<agentId>.output"}}
"""
import json
import pathlib
import sys
from typing import Optional, Tuple


def extraer(ruta: pathlib.Path) -> Tuple[str, str, Optional[str], Optional[str], bool]:
    """(encargo, informe, inicio, fin, entregó_hand_back)."""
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
    return encargo.strip(), (informe or ultimo_texto).strip(), inicio, fin, bool(informe)


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    destino = pathlib.Path(sys.argv[1])
    mapa = json.loads(pathlib.Path(sys.argv[2]).read_text())
    indice = []
    for aid, meta in mapa.items():
        encargo, informe, inicio, fin, entregado = extraer(meta["archivo"])
        carpeta = destino / meta["tanda"]
        carpeta.mkdir(parents=True, exist_ok=True)
        f = carpeta / f"{meta['nombre']}.md"
        if entregado:
            estado = "completo"
        elif informe:
            estado = "CORTADO (sin hand-back: es su último texto, puede no ser un informe)"
        else:
            estado = "SIN INFORME FINAL"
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
