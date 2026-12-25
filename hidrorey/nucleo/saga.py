"""Uso de SAGA GIS por línea de comandos (saga_cmd)."""
import glob
import os
import re
import shutil
import subprocess  # nosec B404: solo ejecuta saga_cmd, sin intérprete de órdenes

import numpy as np
from osgeo import gdal

from . import Cancelado, ErrorHidroRey
from .idioma import tr

EJECUTABLE = "saga_cmd.exe" if os.name == "nt" else "saga_cmd"


def buscar(carpeta=""):
    """Ruta de saga_cmd, o "" si no está. Acepta la carpeta o el ejecutable."""
    if carpeta:
        if os.path.isfile(carpeta):
            return carpeta
        ruta = os.path.join(carpeta, EJECUTABLE)
        if os.path.isfile(ruta):
            return ruta
        raise ErrorHidroRey(tr("No se encontró %s en la carpeta indicada: %s") % (EJECUTABLE, carpeta))
    en_path = shutil.which("saga_cmd")
    if en_path:
        return en_path
    patrones = []
    for var in ("OSGEO4W_ROOT", "ProgramFiles", "ProgramFiles(x86)", "SystemDrive"):
        raiz = os.environ.get(var)
        if raiz:
            raiz = raiz + os.sep if raiz.endswith(":") else raiz
            patrones += [os.path.join(raiz, "apps", "saga*", EJECUTABLE),
                         os.path.join(raiz, "saga*", EJECUTABLE),
                         os.path.join(raiz, "QGIS*", "apps", "saga*", EJECUTABLE)]
    for p in patrones:
        hallados = sorted(glob.glob(p))
        if hallados:
            return hallados[-1]
    return ""


def _correr(orden, cancelado=None):
    extra = {}
    if os.name == "nt":
        extra["creationflags"] = 0x08000000          # sin ventana de consola
    entorno = dict(os.environ, LC_ALL="C") if os.name != "nt" else None
    try:
        p = subprocess.Popen(orden, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,  # nosec B603
                             stdin=subprocess.DEVNULL, env=entorno,
                             cwd=os.path.dirname(orden[0]) or None, **extra)
    except OSError as e:
        raise ErrorHidroRey(tr("No se pudo abrir SAGA (%s): %s") % (orden[0], e))
    while True:
        try:
            salida = p.communicate(timeout=1)[0]
            break
        except subprocess.TimeoutExpired:
            if cancelado and cancelado():
                p.kill()
                p.communicate()
                raise Cancelado(tr("Proceso cancelado."))
    return p.returncode, salida.decode("utf-8", "replace")


def version(ruta):
    m = re.search(r"SAGA Version:\s*([\w.]+)", _correr([ruta, "--version"])[1])
    return m.group(1) if m else "desconocida"


def rellenar(ruta, z, valida, res, carpeta, pendiente=0.01, cancelado=None):
    """Fill Sinks (Wang & Liu), la herramienta ta_preprocessor 4 de SAGA."""
    nf, nc = z.shape
    entrada = os.path.join(carpeta, "saga_dem.sdat")
    salida = os.path.join(carpeta, "saga_lleno.sgrd")
    ds = gdal.GetDriverByName("SAGA").Create(entrada, nc, nf, 1, gdal.GDT_Float32)
    ds.SetGeoTransform((0, res[0], 0, 0, 0, -res[1]))
    banda = ds.GetRasterBand(1)
    banda.SetNoDataValue(-99999)
    banda.WriteArray(np.where(valida, z, -99999).astype(np.float32))
    ds.FlushCache()
    banda = ds = None
    orden = [ruta, "ta_preprocessor", "4", "-ELEV", entrada[:-5] + ".sgrd",
             "-FILLED", salida,
             "-FDIR", os.path.join(carpeta, "saga_dir.sgrd"),
             "-WSHED", os.path.join(carpeta, "saga_cuencas.sgrd"),
             "-MINSLOPE", repr(pendiente)]
    codigo, texto = _correr(orden, cancelado)
    if codigo != 0 or not os.path.exists(salida[:-5] + ".sdat"):
        raise ErrorHidroRey(tr("SAGA no pudo rellenar el DEM:\n") + texto[-1500:])
    ds = gdal.Open(salida[:-5] + ".sdat")
    lleno = ds.ReadAsArray().astype(np.float32)
    ds = None
    for f in glob.glob(os.path.join(carpeta, "saga_*")):
        os.remove(f)
    if lleno.shape != z.shape:
        raise ErrorHidroRey(tr("SAGA devolvió una malla de otro tamaño."))
    return np.where(valida, lleno, z)
