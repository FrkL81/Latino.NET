#!/usr/bin/env python3
"""Copia la gramatica TextMate canonica a docs/assets para el resaltado.

Uso: python tools/sync_gramatica.py

La fuente es extension/syntaxes/latino.tmLanguage.json; el destino esta en
.gitignore para no duplicar el vocabulario del lenguaje en el repositorio.
"""
from __future__ import annotations

import shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = RAIZ / "extension" / "syntaxes" / "latino.tmLanguage.json"
DESTINO = RAIZ / "docs" / "assets" / "latino.tmLanguage.json"


def main() -> None:
    if not ORIGEN.is_file():
        raise SystemExit(f"No existe la gramatica fuente: {ORIGEN}")
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ORIGEN, DESTINO)
    print(f"Gramatica sincronizada: {DESTINO} ({DESTINO.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
