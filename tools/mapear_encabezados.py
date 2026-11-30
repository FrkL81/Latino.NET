#!/usr/bin/env python3
"""Mapea la jerarquia de encabezados de docs/ a AUXi/arbol_encabezados_docs.txt.

Uso:
    python tools/mapear_encabezados.py
    python tools/mapear_encabezados.py --salida RUTA --docs RUTA

Ignora los bloques de codigo cercados con ``` o ~~~ (incluidos los de 4+
backticks) y excluye Referencia_CLI/, que el .gitignore marca como herramienta
interna no versionada. Por defecto escribe en el AUXi hermano del repo, fuera
del arbol versionado.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOCS_POR_DEFECTO = RAIZ / "docs"
SALIDA_POR_DEFECTO = RAIZ.parent / "AUXi" / "arbol_encabezados_docs.txt"
EXCLUIDAS = {"Referencia_CLI"}

FENCE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^[ \t]{0,3}(#{1,4})[ \t]+(.+?)[ \t]*#*[ \t]*$")
NUMERO = re.compile(r"(\d+)")


def natural_key(texto: str) -> list:
    """Orden alfabetico/numerico: 09.18 va antes que 09.25 y 09 antes que 10."""
    return [
        int(trozos) if trozos.isdigit() else trozos.lower()
        for trozos in NUMERO.split(texto)
    ]


def iter_archivos(docs: Path):
    """Rutas .md versionables de docs/, en orden natural y sin excluidas."""
    archivos = [
        p for p in docs.rglob("*.md")
        if not any(parte in EXCLUIDAS for parte in p.relative_to(docs).parts)
    ]
    return sorted(archivos, key=lambda p: natural_key(p.relative_to(docs).as_posix()))


def extraer_encabezados(ruta: Path) -> list[tuple[int, str]]:
    """Devuelve (nivel, texto) para H1-H4, omitiendo lo que este dentro de fences."""
    encontrados = []
    cerca = None  # (caracter, longitud) del fence abierto
    with ruta.open("r", encoding="utf-8-sig", errors="replace") as fh:
        for linea in fh:
            linea = linea.rstrip("\r\n")
            if cerca:
                match = FENCE.match(linea)
                if (match and match.group(1)[0] == cerca[0]
                        and len(match.group(1)) >= cerca[1]
                        and not match.group(2).strip()):
                    cerca = None
                continue
            match = FENCE.match(linea)
            if match:
                cerca = (match.group(1)[0], len(match.group(1)))
                continue
            match = HEADING.match(linea)
            if match:
                encontrados.append((len(match.group(1)), match.group(2).strip()))
    return encontrados


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docs", type=Path, default=DOCS_POR_DEFECTO)
    parser.add_argument("--salida", type=Path, default=SALIDA_POR_DEFECTO)
    args = parser.parse_args()

    archivos = iter_archivos(args.docs)
    total_encabezados = 0
    bloques = []
    for archivo in archivos:
        rel = archivo.relative_to(args.docs).as_posix()
        encabezados = extraer_encabezados(archivo)
        total_encabezados += len(encabezados)
        bloques.append("=" * 80)
        bloques.append(f"ARCHIVO: {rel}")
        bloques.append("=" * 80)
        for nivel, texto in encabezados:
            bloques.append("  " * max(1, nivel - 1) + f"[H{nivel}] {texto}")
        bloques.append("")

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    with args.salida.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(bloques))

    print(f"Archivos procesados: {len(archivos)}")
    print(f"Encabezados extraidos: {total_encabezados}")
    print(f"Salida: {args.salida}")


if __name__ == "__main__":
    main()
