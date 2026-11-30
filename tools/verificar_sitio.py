"""Verifica que el sitio compilado sea consistente con las fuentes."""
from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path
from urllib.parse import urlparse

RAIZ = Path(__file__).resolve().parents[1]
SITIO = RAIZ / "site"
DOCS = RAIZ / "docs"
EXCLUIDAS = {"Referencia_CLI"}
IGNORAR = {"Guía_de_Estilo_del_Manual.md"}
CLASE = 'class="language-latino'
ABSOLUTA = re.compile(r'(?:href|src)="(/[^"]*)"')


def fallar(mensaje: str) -> None:
    print("FALLO:", mensaje, file=sys.stderr)
    raise SystemExit(1)


def base_del_sitio() -> str:
    with (RAIZ / "zensical.toml").open("rb") as archivo:
        config = tomllib.load(archivo)
    return urlparse(config["project"]["site_url"]).path.strip("/")


def contar_fuentes() -> int:
    from pygments.lexers import ClassNotFound, get_lexer_by_name

    try:
        get_lexer_by_name("latino")
    except ClassNotFound:
        fallar("Falta el alias 'latino' de Pygments; instala requirements-docs.txt")

    import markdown
    from zensical.config import DEFAULT_MARKDOWN_EXTENSIONS as EXT

    extensiones = list(EXT)
    configuracion = dict(EXT)
    total = 0
    for archivo in DOCS.rglob("*.md"):
        if any(parte in EXCLUIDAS for parte in archivo.parts) or archivo.name in IGNORAR:
            continue
        html = markdown.markdown(
            archivo.read_text(encoding="utf-8", errors="ignore"),
            extensions=extensiones,
            extension_configs=configuracion,
        )
        total += html.count(CLASE)
    if total == 0:
        fallar("Las fuentes no producen bloques language-latino; el resaltado esta roto")
    return total


def contar_sitio() -> int:
    return sum(
        archivo.read_text(encoding="utf-8", errors="ignore").count(CLASE)
        for archivo in SITIO.rglob("*.html")
    )


def revisar_rutas(base: str) -> None:
    prefijo = "/" + base + "/" if base else "/"
    malas: list[str] = []
    for archivo in SITIO.rglob("*.html"):
        texto = archivo.read_text(encoding="utf-8", errors="ignore")
        for coincidencia in ABSOLUTA.finditer(texto):
            url = coincidencia.group(1)
            if not url.startswith(prefijo):
                malas.append(archivo.relative_to(SITIO).as_posix() + " -> " + url)
    if malas:
        fallar("Rutas absolutas fuera de la subruta: " + "; ".join(malas[:10]))


def main() -> None:
    if not (SITIO / "index.html").is_file():
        fallar("No existe site/index.html; compila antes de verificar")
    esperado = contar_fuentes()
    real = contar_sitio()
    if real != esperado:
        fallar(
            f" Bloques language-latino: fuentes={esperado}, sitio={real}. "
            "El build no reprodujo el resaltado."
        )
    revisar_rutas(base_del_sitio())
    print(f"OK: site/index.html, {real} bloques latino, rutas bajo /{base_del_sitio()}/")


if __name__ == "__main__":
    main()
