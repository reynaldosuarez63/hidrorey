"""Idioma de los resultados: español (el de los textos del código) o inglés."""
from .ingles import TEXTOS

IDIOMAS = ("es", "en")
_estado = {"resultados": "es"}


def fijar(idioma):
    _estado["resultados"] = idioma if idioma in IDIOMAS else "en"


def actual():
    return _estado["resultados"]


def tr(texto, idioma=None):
    """El texto en el idioma pedido, o en el de los resultados."""
    return TEXTOS.get(texto, texto) if (idioma or actual()) == "en" else texto


def ambos(texto):
    """El texto en los dos idiomas, para reconocerlo en datos ya escritos."""
    return texto, TEXTOS.get(texto, texto)
