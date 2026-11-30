"""Genera la pagina de la extension desde extension/README.md (fuente unica)."""
from pathlib import Path
import re
import shutil

RAIZ = Path(__file__).resolve().parents[1]
README = RAIZ / "extension" / "README.md"
IMAGENES = RAIZ / "extension" / "images"
DOCS = RAIZ / "docs"
DESTINO_IMG = DOCS / "assets" / "extension"
DESTINO_FAVICON = DOCS / "assets" / "images" / "favicon.ico"
SALIDA = DOCS / "extension.md"

REMOTA = re.compile(
    r"https://raw\.githubusercontent\.com/FrkL81/Latino\.NET/main/extension/images/([^)\s]+)"
)
ENLACES = {
    "](docs/)": "](00_Intro.md)",
    "](ejemplos/)": "](https://github.com/FrkL81/Latino.NET/tree/main/ejemplos)",
}


def main() -> None:
    texto = README.read_text(encoding="utf-8")
    n_imagenes = len(REMOTA.findall(texto))
    texto = REMOTA.sub(lambda m: "assets/extension/" + m.group(1), texto)
    texto = texto.replace("](images/", "](assets/extension/")
    texto = texto.replace('src="images/', 'src="assets/extension/')
    for viejo, nuevo in ENLACES.items():
        if viejo not in texto:
            raise SystemExit("Falta el enlace esperado en el README: " + viejo)
        texto = texto.replace(viejo, nuevo)

    DESTINO_IMG.mkdir(parents=True, exist_ok=True)
    DESTINO_FAVICON.parent.mkdir(parents=True, exist_ok=True)
    archivos = sorted(p for p in IMAGENES.glob("*") if p.suffix.lower() in {".gif", ".webm"})
    for archivo in archivos:
        shutil.copy2(archivo, DESTINO_IMG / archivo.name)
    shutil.copy2(IMAGENES / "icon.ico", DESTINO_FAVICON)

    SALIDA.write_text(texto, encoding="utf-8")
    print("Pagina generada:", SALIDA)
    print("Imagenes reescritas:", n_imagenes, "| copiadas:", len(archivos))
    print("Favicon:", DESTINO_FAVICON)
    pendientes = [n for n in REMOTA.findall(SALIDA.read_text(encoding="utf-8"))]
    if pendientes:
        raise SystemExit("Quedaron URLs remotas: " + ", ".join(pendientes))


if __name__ == "__main__":
    main()
