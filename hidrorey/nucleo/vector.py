"""De la malla de unidades a polígonos, ríos y salidas."""
import numpy as np
from osgeo import gdal, ogr

from . import dem
from .idioma import tr

POLIGONOS = (ogr.wkbPolygon, ogr.wkbMultiPolygon)


def solo_poligonos(g):
    """MultiPolygon con las partes de área; descarta puntos y líneas sueltas."""
    sal = ogr.Geometry(ogr.wkbMultiPolygon)

    def tomar(x):
        t = ogr.GT_Flatten(x.GetGeometryType())
        if t == ogr.wkbPolygon:
            if x.GetArea() > 0:
                sal.AddGeometry(x)
        else:
            for i in range(x.GetGeometryCount()):
                tomar(x.GetGeometryRef(i))
    if g is not None:
        tomar(g)
    return sal


def reparar(g):
    return g if g.IsValid() else solo_poligonos(g.MakeValid())


def poligonizar(malla, gt, srs, n, limite=None, borde=()):
    """Un MultiPolygon por etiqueta 1..n.

    `limite` es el polígono de partida: las unidades de la lista `borde` se
    recortan con él para que el contorno sea exactamente el de la cuenca dada.
    """
    ds = gdal.GetDriverByName("MEM").Create("", malla.shape[1], malla.shape[0], 1, gdal.GDT_Int32)
    ds.SetGeoTransform(gt)
    ds.SetProjection(srs.ExportToWkt())
    b = ds.GetRasterBand(1)
    b.WriteArray(malla)
    b.SetNoDataValue(0)
    vec = dem.vectores_en_memoria()
    capa = vec.CreateLayer("p", srs, ogr.wkbPolygon)
    capa.CreateField(ogr.FieldDefn("v", ogr.OFTInteger))
    gdal.Polygonize(b, b.GetMaskBand(), capa, 0, [])
    geoms = [ogr.Geometry(ogr.wkbMultiPolygon) for _ in range(n)]
    for f in capa:
        geoms[f.GetField(0) - 1].AddGeometry(f.GetGeometryRef())
    if limite is not None:
        for i in borde:
            geoms[i] = solo_poligonos(reparar(geoms[i]).Intersection(limite))
    return [reparar(g) for g in geoms]


def etiquetas_en_borde(malla):
    """Índices (desde 0) de las unidades que tocan celdas sin unidad."""
    fuera = np.pad(malla == 0, 1, constant_values=True)
    toca = np.zeros(malla.shape, bool)
    for df in (0, 1, 2):
        for dc in (0, 1, 2):
            toca |= fuera[df:df + malla.shape[0], dc:dc + malla.shape[1]]
    v = np.unique(malla[toca])
    return (v[v > 0] - 1).tolist()


def centros(celdas, gt, nc):
    f, c = np.divmod(celdas, nc)
    return gt[0] + (c + 0.5) * gt[1], gt[3] + (f + 0.5) * gt[5]


def linea(celdas, gt, nc):
    x, y = centros(np.asarray(celdas), gt, nc)
    g = ogr.Geometry(ogr.wkbLineString)
    for a, b in zip(x.tolist(), y.tolist()):
        g.AddPoint_2D(a, b)
    return g


def punto(celda, gt, nc):
    x, y = centros(np.array([celda]), gt, nc)
    g = ogr.Geometry(ogr.wkbPoint)
    g.AddPoint_2D(float(x[0]), float(y[0]))
    return g


CAMPOS_TIPO = {str: ogr.OFTString, float: ogr.OFTReal, int: ogr.OFTInteger}


def escribir_capa(ds, nombre, srs, tipo_geom, campos, filas, opciones=()):
    """`campos`: [(nombre, tipo de Python)]; `filas`: [(geometría o None, valores)]."""
    capa = ds.CreateLayer(nombre, srs, tipo_geom, list(opciones))
    if capa is None:
        raise RuntimeError(tr("No se pudo crear la capa %s: %s") % (nombre, gdal.GetLastErrorMsg()))
    for c, t in campos:
        capa.CreateField(ogr.FieldDefn(c, CAMPOS_TIPO[t]))
    defn = capa.GetLayerDefn()
    # Excel y CSV no admiten transacciones; con GDAL reciente pedirla detiene la corrida.
    con_transaccion = bool(ds.TestCapability(ogr.ODsCTransactions))
    if con_transaccion:
        ds.StartTransaction()
    for geom, valores in filas:
        f = ogr.Feature(defn)
        for i, v in enumerate(valores):
            if v is not None:
                f.SetField(i, v)
        if geom is not None:
            f.SetGeometry(geom)
        capa.CreateFeature(f)
    if con_transaccion:
        ds.CommitTransaction()
    return capa
