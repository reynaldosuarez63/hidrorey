"""Núcleo de HidroRey: no depende de QGIS, solo de numpy y GDAL."""

CREADOR = "Ing. Reynaldo Suarez Lima - Bolivia"


class ErrorHidroRey(Exception):
    """Problema con los datos o la configuración que el usuario puede corregir."""


class Cancelado(ErrorHidroRey):
    """El usuario detuvo el proceso."""
