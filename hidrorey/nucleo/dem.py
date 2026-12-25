"""Preparación del DEM: descarga, recorte, reproyección y quemado de ríos."""
import math

import numpy as np
from osgeo import gdal, ogr, osr

from . import ErrorHidroRey
from .idioma import tr

NODATA = -99999.0
COPERNICUS = ("/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{0}/{0}.tif")


def srs_epsg(epsg):
    s = osr.SpatialReference()
    s.ImportFromEPSG(epsg)
    s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return s


def srs_wkt(wkt):
    s = osr.SpatialReference()
    s.ImportFromWkt(wkt)
    s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return s


def transformar(geom, origen, destino):
    g = geom.Clone()
    if not origen.IsSame(destino):
        g.Transform(osr.CoordinateTransformation(origen, destino))
    return g


def zona_utm(geom, srs):
    """Código EPSG de la zona UTM (WGS 84) donde está el centro de la geometría."""
    c = transformar(geom, srs, srs_epsg(4326)).Centroid()
    zona = min(60, max(1, int((c.GetX() + 180) // 6) + 1))
    return (32700 if c.GetY() < 0 else 32600) + zona


def copernicus(geom_utm, srs_utm, margen):
    """Mosaico virtual de Copernicus GLO-30 (descarga libre, sin clave)."""
    g = transformar(geom_utm.Buffer(margen), srs_utm, srs_epsg(4326))
    x0, x1, y0, y1 = g.GetEnvelope()
    hojas = []
    for lat in range(math.floor(y0), math.floor(y1) + 1):
        for lon in range(math.floor(x0), math.floor(x1) + 1):
            nombre = "Copernicus_DSM_COG_10_%s%02d_00_%s%03d_00_DEM" % (
                "N" if lat >= 0 else "S", abs(lat), "E" if lon >= 0 else "W", abs(lon))
            hojas.append(COPERNICUS.format(nombre))
    gdal.SetConfigOption("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
    gdal.SetConfigOption("GDAL_HTTP_MAX_RETRY", "4")
    buenas = [h for h in hojas if _abre(h)]
    if not buenas:
        raise ErrorHidroRey(tr("No se pudo descargar el DEM Copernicus. Revise su conexión a "
                            "internet o elija un DEM propio."))
    return gdal.BuildVRT("", buenas)


def _abre(ruta):
    gdal.PushErrorHandler("CPLQuietErrorHandler")
    try:
        return gdal.Open(ruta) is not None
    except RuntimeError:
        return False
    finally:
        gdal.PopErrorHandler()


def recortar(fuente, geom_utm, srs_utm, margen, res=0):
    """Recorta y lleva a UTM. Devuelve (cotas, válidas, geotransformación)."""
    try:                                      # GDAL avisa con None o con una excepción
        ds = gdal.Open(fuente) if isinstance(fuente, str) else fuente
    except RuntimeError:
        ds = None
    if ds is None:
        raise ErrorHidroRey(tr("No se pudo abrir el DEM."))
    if not ds.GetProjection():
        raise ErrorHidroRey(tr("El DEM no tiene sistema de coordenadas definido."))
    if not res:
        vrt = gdal.AutoCreateWarpedVRT(ds, None, srs_utm.ExportToWkt())
        if vrt is None:
            raise ErrorHidroRey(tr("No se pudo reproyectar el DEM a UTM."))
        res = vrt.GetGeoTransform()[1]
        res = float(round(res)) if res >= 5 else round(res, 2)
    x0, x1, y0, y1 = geom_utm.Buffer(margen).GetEnvelope()
    x0, y0 = math.floor(x0 / res) * res, math.floor(y0 / res) * res
    x1, y1 = math.ceil(x1 / res) * res, math.ceil(y1 / res) * res
    sal = gdal.Warp("", ds, format="MEM", dstSRS=srs_utm.ExportToWkt(),
                    outputBounds=(x0, y0, x1, y1), xRes=res, yRes=res,
                    resampleAlg="bilinear", outputType=gdal.GDT_Float32,
                    dstNodata=NODATA, multithread=True)
    if sal is None:
        raise ErrorHidroRey(tr("No se pudo recortar el DEM: ") + gdal.GetLastErrorMsg())
    z = sal.ReadAsArray()
    return z, (z != NODATA) & np.isfinite(z), sal.GetGeoTransform()


def cerrar_vacios(z, valida, distancia=100):
    """Interpola los vacíos pequeños del DEM. Devuelve (cotas, válidas)."""
    nf, nc = z.shape
    m = gdal.GetDriverByName("MEM")
    dz = m.Create("", nc, nf, 1, gdal.GDT_Float32)
    dz.GetRasterBand(1).WriteArray(z)
    dm = m.Create("", nc, nf, 1, gdal.GDT_Byte)
    dm.GetRasterBand(1).WriteArray(valida.astype(np.uint8))
    dz.GetRasterBand(1).SetNoDataValue(NODATA)
    gdal.FillNodata(dz.GetRasterBand(1), dm.GetRasterBand(1), distancia, 0)
    z = dz.ReadAsArray()
    return z, z != NODATA


def vectores_en_memoria():
    """El controlador «Memory» deja de existir en GDAL reciente; lo reemplaza «MEM»."""
    if int(gdal.VersionInfo()) >= 3110000:
        return gdal.GetDriverByName("MEM").Create("", 0, 0, 0, gdal.GDT_Unknown)
    return ogr.GetDriverByName("Memory").CreateDataSource("")


def rasterizar(geoms, srs, gt, forma, tocar=False):
    """Máscara booleana de una lista de geometrías."""
    vec = vectores_en_memoria()
    capa = vec.CreateLayer("g", srs, ogr.wkbUnknown)
    for g in geoms:
        f = ogr.Feature(capa.GetLayerDefn())
        f.SetGeometry(g)
        capa.CreateFeature(f)
    ds = gdal.GetDriverByName("MEM").Create("", forma[1], forma[0], 1, gdal.GDT_Byte)
    ds.SetGeoTransform(gt)
    ds.SetProjection(srs.ExportToWkt())
    gdal.RasterizeLayer(ds, [1], capa, burn_values=[1],
                        options=["ALL_TOUCHED=TRUE"] if tocar else [])
    return ds.ReadAsArray().astype(bool)


def guardar(ruta, malla, gt, srs, nodata=None):
    tipo = gdal.GDT_Float64 if malla.dtype == np.float64 else {
        "f": gdal.GDT_Float32, "i": gdal.GDT_Int32, "u": gdal.GDT_Byte}[malla.dtype.kind]
    predictor = 3 if malla.dtype.kind == "f" else 2
    ds = gdal.GetDriverByName("GTiff").Create(
        ruta, malla.shape[1], malla.shape[0], 1, tipo,
        ["COMPRESS=DEFLATE", "ZLEVEL=6", "PREDICTOR=%d" % predictor, "TILED=YES", "NUM_THREADS=ALL_CPUS", "BIGTIFF=IF_SAFER"])
    if ds is None:
        raise ErrorHidroRey(tr("No se pudo escribir %s") % ruta)
    ds.SetGeoTransform(gt)
    ds.SetProjection(srs.ExportToWkt())
    if nodata is not None:
        ds.GetRasterBand(1).SetNoDataValue(nodata)
    ds.GetRasterBand(1).WriteArray(malla)
    ds = None
