"""Unico comando compartido para preparar las fuentes del sitio (local y CI)."""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PASOS = [
    ("Gramatica Latino", "tools/sync_gramatica.py"),
    ("Pagina de la extension", "tools/generar_pagina_extension.py"),
    ("Navegacion y configuracion", "tools/generar_nav.py"),
]


def verificar_lexer() -> None:
    try:
        from pygments.lexers import ClassNotFound, get_lexer_by_name
        get_lexer_by_name("latino")
    except (ImportError, ClassNotFound) as exc:
        raise SystemExit(
            "Falta el alias 'latino' de Pygments. Instala requirements-docs.txt "
            "antes de ejecutar --prepare: " + str(exc)
        ) from exc


def main() -> None:
    if "--prepare" not in sys.argv[1:]:
        raise SystemExit("Uso: python tools/build_docs.py --prepare")
    verificar_lexer()
    for nombre, ruta in PASOS:
        print("[prepare]", nombre, "->", ruta, flush=True)
        subprocess.run([sys.executable, str(RAIZ / ruta)], cwd=RAIZ, check=True)
    print("[prepare] listo. Shiki se carga desde CDN: no se necesita Node.", flush=True)


if __name__ == "__main__":
    main()
