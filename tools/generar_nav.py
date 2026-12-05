#!/usr/bin/env python3
"""Genera zensical.toml con un nav derivado de los archivos reales de docs/.

Uso:
    python tools/generar_nav.py

Las rutas se toman del filesystem (no se escriben a mano) y se verifica que
cada .md versionado, salvo los excluidos en zensical.toml, aparezca en el nav.
"""
from __future__ import annotations

import fnmatch
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"
SALIDA = RAIZ / "zensical.toml"
EXCLUIDOS = {"Guía_de_Estilo_del_Manual.md"}
NUMERO = re.compile(r"(\d+)")
PREFIJO = re.compile(r"^[\d.]+[_\s-]*")
ACRONIMOS = {"api": "API", "sql": "SQL", "zip": "ZIP", "pdf": "PDF", "web": "Web"}

BASE = '''[project]
site_name = "Latino.NET — Documentación Oficial"
site_description = "Documentación oficial del lenguaje de programación Latino.NET basado en .NET 10."
site_author = "Franklin A. Lara P. & Latino.NET Contributors"
site_url = "https://frkl81.github.io/Latino.NET/"
repo_url = "https://github.com/FrkL81/Latino.NET"
repo_name = "FrkL81/Latino.NET"
docs_dir = "docs"
exclude_docs = """
Referencia_CLI/**
Guía_de_Estilo_del_Manual.md
"""
extra_css = ["stylesheets/shiki-latino.css", "stylesheets/portada.css", "stylesheets/nav-iconos.css"]
extra_javascript = ["javascripts/shiki-highlighter.js"]

'''

TEMA = """
[project.theme]
language = "es"
custom_dir = "overrides"
favicon = "assets/images/favicon.ico"
features = [
  "navigation.sections", "navigation.top", "navigation.tracking",
  "toc.follow", "search.highlight", "search.suggest",
  "content.code.copy"
]

[[project.theme.palette]]
scheme = "slate"
toggle.icon = "lucide/sun"
toggle.name = "Cambiar a modo claro"

[[project.theme.palette]]
scheme = "default"
toggle.icon = "lucide/moon"
toggle.name = "Cambiar a modo oscuro"
"""


def natural_key(texto: str) -> list:
    return [int(p) if p.isdigit() else p.lower() for p in NUMERO.split(texto)]


def q(texto: str) -> str:
    """Cadena basic de TOML; JSON con ensure_ascii=False es compatible."""
    return json.dumps(texto, ensure_ascii=False)


def titulo(ruta: Path) -> str:
    nombre = PREFIJO.sub("", ruta.stem).replace("_", " ").strip()
    palabras = [ACRONIMOS.get(p.lower(), p.capitalize()) for p in nombre.split()]
    return " ".join(palabras)


def raiz_ordenada(patterns: list[str]) -> list[Path]:
    encontrados = [p for p in DOCS.glob("*.md")
                   if p.name not in EXCLUIDOS
                   and any(fnmatch.fnmatch(p.name, pat) for pat in patterns)]
    return sorted(encontrados, key=lambda p: natural_key(p.name))


def render(nav: list, indent: int = 0) -> list[str]:
    lineas = []
    for texto, valor in nav:
        if isinstance(valor, str):
            lineas.append("  " * indent + f"{{ {q(texto)} = {q(valor)} }},")
        else:
            lineas.append("  " * indent + f"{{ {q(texto)} = [")
            lineas.extend(render(valor, indent + 1))
            lineas.append("  " * indent + "] },")
    return lineas


def construir_nav() -> list:
    """Orden pedagogico canonico, derivado del filesystem."""
    def grupo(nombre: str, patrones: list[str]):
        return (nombre, [(titulo(p), p.relative_to(DOCS).as_posix())
                         for p in raiz_ordenada(patrones)])

    nav = [
        ("Inicio", "index.md"),
        ("Introducción", "00_Intro.md"),
        ("Extensión para VS Code", "extension.md"),
        grupo("Sintaxis Básica y Fundamentos", ["01_*.md", "02_*.md", "03_*.md"]),
        grupo("Paradigmas de Programación", ["04_*.md", "05_*.md", "06_*.md"]),
        grupo("Herramientas y Modularidad", ["07_*.md", "08_*.md"]),
    ]

    cap09 = DOCS / "09_Más_Sintaxis_Errores_Lib"
    if cap09.is_dir():
        sueltos = sorted((p for p in cap09.glob("*.md")),
                         key=lambda p: natural_key(p.name))
        formulas_dir = cap09 / "09.18_plugin_formulas"
        formulas = (sorted((p for p in formulas_dir.glob("*.md")),
                           key=lambda p: natural_key(p.name))
                    if formulas_dir.is_dir() else [])
        hijos = [(titulo(p), p.relative_to(DOCS).as_posix()) for p in sueltos]
        if formulas:
            hijos.append(("Fórmulas", [(titulo(p), p.relative_to(DOCS).as_posix())
                                       for p in formulas]))
        nav.append(("Sintaxis Avanzada y Librerías", hijos))

    nav.append(grupo("Técnicas Avanzadas y Concurrencia",
                     ["10_*.md", "11_*.md", "12_*.md"]))
    nav.append(grupo("Ecosistema y Arquitectura",
                     [f"{n:02d}_*.md" for n in range(13, 20)]))

    mantra = DOCS / "_Mantra_De_Latino.NET_.md"
    if mantra.exists():
        nav.append(("Filosofía del Lenguaje", mantra.relative_to(DOCS).as_posix()))

    nav.append(grupo("Referencia Técnica", [f"{n:02d}_*.md" for n in range(95, 100)]))

    adr = DOCS / "decisiones" / "ADR.md"
    if adr.exists():
        nav.append(("Decisiones de Diseño", adr.relative_to(DOCS).as_posix()))
    return nav


def main() -> None:
    nav = construir_nav()
    destinos = set()

    def recolectar(items):
        for _, valor in items:
            if isinstance(valor, str):
                destinos.add(valor)
            else:
                recolectar(valor)

    recolectar(nav)
    esperados = {p.relative_to(DOCS).as_posix() for p in DOCS.rglob("*.md")
                 if not any(parte == "Referencia_CLI" for parte in p.relative_to(DOCS).parts)
                 and p.name not in EXCLUIDOS}
    faltan, sobran = esperados - destinos, destinos - esperados
    print(f"Archivos esperados: {len(esperados)} | destinos en nav: {len(destinos)}")
    if faltan or sobran:
        print("FALTAN en nav:", sorted(faltan))
        print("SOBRAN en nav:", sorted(sobran))
        sys.exit(2)

    bloque = "nav = [\n" + "\n".join(render(nav)) + "\n]\n"
    SALIDA.write_text(BASE + bloque + TEMA, encoding="utf-8", newline="\n")
    print(f"Generado: {SALIDA}")


if __name__ == "__main__":
    main()
