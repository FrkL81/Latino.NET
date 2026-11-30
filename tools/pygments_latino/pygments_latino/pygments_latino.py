"""Alias de Pygments para los bloques ```latino.

No define colores ni reglas del lenguaje: solo preserva el nombre del fence
para que el resaltado real lo aplique Shiki con la gramatica canonica de
extension/syntaxes/latino.tmLanguage.json en el navegador.
"""
from pygments.lexers.special import TextLexer


class LatinoLexer(TextLexer):
    """TextLexer con el alias `latino` para conservar `language-latino`."""

    name = "Latino"
    aliases = ["latino"]
    filenames = ["*.lat"]
