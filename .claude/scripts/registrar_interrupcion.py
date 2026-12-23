#!/usr/bin/env python3
"""Registra cada turno interrumpido (hook `Interrupt`, Claude Code ≥ 2.1.335).

Para qué: si un trabajo sin supervisión (`/trabajo-nocturno`) amanece detenido, saber si lo
cortó una persona, otra sesión o el sistema. Guarda la entrada entera, sin suponer sus campos.
Escribe una línea JSON por evento en la carpeta del tablero de ventanas, fuera de git
(`SAMD_VENTANAS_DIR`, por defecto `~/.samd_ventanas/interrupciones.jsonl`). Falla ABIERTO y
nunca bloquea: siempre sale 0 sin imprimir nada.
"""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path


def destino() -> Path:
    base = os.environ.get("SAMD_VENTANAS_DIR") or str(Path.home() / ".samd_ventanas")
    return Path(base) / "interrupciones.jsonl"


def registrar(crudo: str, ahora: datetime) -> dict[str, object]:
    try:
        entrada = json.loads(crudo)
    except ValueError:
        entrada = {"crudo": crudo[:2000]}
    linea = {"cuando": ahora.isoformat(timespec="seconds"), "entrada": entrada}
    ruta = destino()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as f:
        f.write(json.dumps(linea, ensure_ascii=False) + "\n")
    return linea


def main() -> int:
    try:
        registrar(sys.stdin.read(), datetime.now(timezone.utc).astimezone())
    except Exception:  # falla abierto: ver docstring
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
