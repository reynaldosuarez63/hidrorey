"""HidroRey: división y codificación Pfafstetter de cuencas en QGIS."""


def classFactory(iface):
    from .complemento import HidroRey
    return HidroRey(iface)
