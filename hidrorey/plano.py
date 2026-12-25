"""Proyecto de QGIS y mapa de presentación por nivel.

El formato del mapa es el de las prácticas de SIG de la maestría: marco con
coordenadas geográficas a la izquierda y, a la derecha, una columna con título y
logos, leyenda, escala y datum, ubicación y referencias.
"""
import os
import re
import shutil
import textwrap

from osgeo import ogr
from qgis.core import (Qgis, QgsColorRampShader, QgsCoordinateReferenceSystem, QgsFeature, QgsFillSymbol,
                       QgsGeometry, QgsLayoutExporter, QgsLayoutItemLabel, QgsLayoutItemMap,
                       QgsLayoutItemMapGrid, QgsLayoutItemPicture, QgsLayoutItemScaleBar,
                       QgsLayoutItemShape, QgsLayoutMeasurement, QgsLayoutPoint, QgsLayoutSize,
                       QgsLineSymbol, QgsMarkerSymbol, QgsNullSymbolRenderer, QgsPalLayerSettings,
                       QgsPointXY, QgsPrintLayout, QgsProject, QgsProperty, QgsRasterLayer,
                       QgsRasterShader, QgsRectangle, QgsRenderContext,
                       QgsSingleBandPseudoColorRenderer, QgsSingleSymbolRenderer,
                       QgsTextBackgroundSettings, QgsTextBufferSettings, QgsTextFormat,
                       QgsUnitTypes, QgsVectorLayer, QgsVectorLayerSimpleLabeling, QgsWkbTypes)
from qgis.PyQt.QtCore import QMarginsF, QSizeF, Qt
from qgis.PyQt.QtGui import QColor, QFont, QPageSize, QPainter, QPdfWriter

from .nucleo import CREADOR
from .nucleo.dem import srs_epsg
from .nucleo.idioma import ambos, tr
from .nucleo.informe import QUE_HACER, num
from .nucleo.pfafstetter import REVISAR
from .nucleo.proceso import carpeta_cuenca
from .nucleo.vector import escribir_capa
from .rotulos import ubicar
from .mapas import (COLOR_QUIETA, COLOR_REVISAR, COLORES, MM, abrir, estilo_contorno, estilo_rios,
                    estilo_unidades)

IMAGENES = os.path.join(os.path.dirname(__file__), "imagenes")
MAX_MAPAS = 100                 # un mapa por cuenca solo en niveles con hasta estas unidades
MAX_DESTACADAS = 60
AZUL = "#1a1a9c"
TAM_CODIGO = 6.5
ESCALAS = [v * 10 ** k for k in range(3, 7) for v in (1, 1.25, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 7.5, 8, 9)]


def _tipo(clase, viejo, nuevo):
    """Enumeraciones: nombre corto en Qt 5 y con ámbito en Qt 6."""
    return getattr(clase, viejo, None) if hasattr(clase, viejo) else \
        getattr(getattr(clase, nuevo), viejo)


# --- Capas ---------------------------------------------------------------------------------

def _simbolo_salida():
    return QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple(
        {"name": "triangle", "color": "#d11f1f", "outline_color": "#ffffff", "size": "3.4"}))


def _capas(r, abre):
    base = len(r["codigo"])
    c = {}
    c["cuenca"] = abre("cuenca_inicial", tr("Límite de la cuenca %s") % r["codigo"])
    estilo_contorno(c["cuenca"], "#000000", "0.7")
    c["salidas"] = abre("salidas", tr("Salidas"),
                        "\"nivel\" = %d" % base)
    c["salidas"].setRenderer(_simbolo_salida())
    c["principales"] = abre("rios", tr("Ríos principales"),
                            "\"aporte_km2\" >= %f" % (r["area_km2"] / 500.0))
    estilo_rios(c["principales"])
    c["rios"] = abre("rios", tr("Todos los ríos"))
    estilo_rios(c["rios"])
    primera = abre(r["capas"][base + 1], tr("Límites de nivel %d") % (base + 1))
    estilo_contorno(primera, "#1a1a1a", "0.45")
    c["limites"] = primera
    for n in sorted(r["capas"], reverse=True):
        v = abre(r["capas"][n], tr("Cuencas de nivel %d") % n)
        estilo_unidades(v, False, familia=base + 1, revisar=True, tonos=n > base + 1, nivel=n)
        _etiquetas(v, 9 if n == base + 1 else 6.5, n, base)
        c[n] = v
    if r.get("contexto"):
        c["vecinas"] = abre("contexto", tr("Cuencas vecinas"),
                            "\"cerca\" = 1")
        c["vecinas"].setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple(
            {"color": "#ffffff", "outline_color": "#6b6b6b", "outline_width": "0.18"})))
        c["pais"] = abre("contexto", tr("Ubicación"))
        c["pais"].setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple(
            {"color": "#dfe4e1", "outline_color": "#dfe4e1", "outline_width": "0.1"})))
        c["lugar"] = abre("cuenca_inicial", tr("Cuenca en el país"))
        c["lugar"].setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple(
            {"color": "#d1495b", "outline_color": "#7a1f2c", "outline_width": "0.2"})))
    return c


def _etiquetas(capa, tam, nivel, base):
    f = QgsTextFormat()
    fuente = QFont("Arial")
    fuente.setBold(True)
    f.setFont(fuente)
    f.setSize(tam)
    f.setColor(QColor("#141414"))
    b = QgsTextBufferSettings()
    b.setEnabled(True)
    b.setSize(0.5)
    b.setColor(QColor("#ffffff"))
    f.setBuffer(b)
    p = QgsPalLayerSettings()
    p.fieldName = "codigo"
    p.setFormat(f)
    p.placement = _tipo(QgsPalLayerSettings, "Horizontal", "Placement")
    p.fitInPolygonOnly = True
    propios = '"codigo" in (%s)' % ",".join("'%s'" % x for x in _destacadas(capa, nivel, base))
    if nivel <= base + 2 or "'" in propios:
        # En los mapas de presentación esos códigos los ubica rotulos.py.
        pp = p.dataDefinedProperties()
        clave = getattr(QgsPalLayerSettings, "Show", None)
        if clave is None:
            clave = QgsPalLayerSettings.Property.Show
        pp.setProperty(clave, QgsProperty.fromExpression(
            "(coalesce(@map_id,'') <> 'principal' and coalesce(@map_id,'') not like 'detalle%')"
            + ("" if nivel <= base + 2 else " or not (%s)" % propios)))
        p.setDataDefinedProperties(pp)
    capa.setLabeling(QgsVectorLayerSimpleLabeling(p))
    capa.setLabelsEnabled(True)


def _destacadas(capa, nivel, base):
    """Códigos que rotulos.py debe poner en el mapa general de ese nivel.

    Hasta dos niveles bajo la cuenca de partida caben todos. En los más finos solo se
    aseguran los de las cuencas que no se dividieron y, si caben, los de las por revisar.
    """
    fs = [(f["codigo"], f["nivel"] < nivel, f["estado_revision"] in ambos(REVISAR)) for f in capa.getFeatures()]
    if nivel <= base + 2:
        return [f[0] for f in fs]
    for elegidas in ([f[0] for f in fs if f[1] or f[2]], [f[0] for f in fs if f[1]]):
        if len(elegidas) <= MAX_DESTACADAS:
            return elegidas
    return []


def _sobre_punto():
    """En QGIS 4 hay dos «OverPoint» distintos; el que sirve es el de LabelPlacement."""
    nuevo = getattr(Qgis, "LabelPlacement", None)
    return nuevo.OverPoint if nuevo is not None else QgsPalLayerSettings.OverPoint


def _capas_rotulos(crs, puntos, tam, archivo="", clave=""):
    """Dos capas: códigos dentro de su cuenca y códigos con línea guía.

    Van en memoria, o en `archivo` (GeoPackage) si el mapa se guarda en un proyecto: QGIS
    no guarda el contenido de las capas en memoria.
    """
    partes = ([p for p in puntos if p[2] is None], [p for p in puntos if p[2] is not None])
    geoms = ([QgsGeometry.fromPointXY(q) for _, q, _ in partes[0]],
             [QgsGeometry.fromPolylineXY([ancla, q]) for _, q, ancla in partes[1]])
    capas = []
    for tipo, nombre, filas, gs in zip(("Point", "LineString"), (tr("Códigos"), tr("Guías")), partes, geoms):
        if archivo:
            tabla = "%s_%s" % (clave, tipo.lower())
            ds = ogr.Open(archivo, 1) if os.path.exists(archivo) else \
                ogr.GetDriverByName("GPKG").CreateDataSource(archivo)
            escribir_capa(ds, tabla, srs_epsg(int(crs.authid().split(":")[1])),
                          ogr.wkbPoint if tipo == "Point" else ogr.wkbLineString, [("codigo", str)],
                          [(ogr.CreateGeometryFromWkb(bytes(g.asWkb())), (f[0],))
                           for f, g in zip(filas, gs)])
            ds = None
            capas.append(QgsVectorLayer("%s|layername=%s" % (archivo, tabla), nombre, "ogr"))
            continue
        v = QgsVectorLayer("%s?crs=%s&field=codigo:string(20)" % (tipo, crs.authid()), nombre, "memory")
        nuevas = []
        for fila, g in zip(filas, gs):
            f = QgsFeature(v.fields())
            f.setAttribute(0, fila[0])
            f.setGeometry(g)
            nuevas.append(f)
        v.dataProvider().addFeatures(nuevas)
        capas.append(v)
    dentro, guias = capas
    dentro.setRenderer(QgsNullSymbolRenderer())
    s = QgsLineSymbol.createSimple({"color": "#222222", "width": "0.2"})
    guias.setRenderer(QgsSingleSymbolRenderer(s))
    for capa, recuadro in ((dentro, False), (guias, True)):
        f = QgsTextFormat()
        fuente = QFont("Arial")
        fuente.setBold(True)
        f.setFont(fuente)
        f.setSize(tam)
        f.setColor(QColor("#141414"))
        if recuadro:
            t = QgsTextBackgroundSettings()
            t.setEnabled(True)
            t.setType(_tipo(QgsTextBackgroundSettings, "ShapeRectangle", "ShapeType"))
            t.setSizeType(_tipo(QgsTextBackgroundSettings, "SizeBuffer", "SizeType"))
            t.setSize(QSizeF(0.4, 0.1))
            t.setSizeUnit(QgsUnitTypes.RenderMillimeters)
            t.setFillColor(QColor("#ffffff"))
            t.setStrokeColor(QColor("#222222"))
            t.setStrokeWidth(0.12)
            t.setStrokeWidthUnit(QgsUnitTypes.RenderMillimeters)
            f.setBackground(t)
        else:
            t = QgsTextBufferSettings()
            t.setEnabled(True)
            t.setSize(0.45)
            t.setColor(QColor("#ffffff"))
            f.setBuffer(t)
        p = QgsPalLayerSettings()
        p.fieldName = "codigo"
        p.setFormat(f)
        p.placement = _sobre_punto()
        p.displayAll = True
        p.obstacle = False
        if recuadro:
            p.geometryGenerator = "end_point($geometry)"
            p.geometryGeneratorEnabled = True
            p.geometryGeneratorType = _tipo(QgsWkbTypes, "PointGeometry", "GeometryType")
        capa.setLabeling(QgsVectorLayerSimpleLabeling(p))
        capa.setLabelsEnabled(True)
    return [dentro, guias]


def _raster(r, archivo, nombre, colores):
    v = QgsRasterLayer(os.path.join(r["carpeta"], *archivo), nombre)
    if not v.isValid():
        return None
    st = v.dataProvider().bandStatistics(1)
    rampa = QgsColorRampShader(st.minimumValue, st.maximumValue)
    n = len(colores) - 1
    rampa.setColorRampItemList([QgsColorRampShader.ColorRampItem(
        st.minimumValue + (st.maximumValue - st.minimumValue) * i / n, QColor(c),
        "%.0f m" % (st.minimumValue + (st.maximumValue - st.minimumValue) * i / n))
        for i, c in enumerate(colores)])
    sh = QgsRasterShader()
    sh.setRasterShaderFunction(rampa)
    v.setRenderer(QgsSingleBandPseudoColorRenderer(v.dataProvider(), 1, sh))
    return v


# --- Mapa ----------------------------------------------------------------------------------

class Hoja:
    """Ayudas para colocar elementos en milímetros."""

    def __init__(self, pr, nombre, ancho, alto):
        self.lay = QgsPrintLayout(pr)
        self.lay.initializeDefaults()
        self.lay.setName(nombre)
        self.lay.pageCollection().page(0).setPageSize(QgsLayoutSize(ancho, alto, MM))

    def _poner(self, it, x, y, w, h, nombre=""):
        self.lay.addLayoutItem(it)
        it.attemptMove(QgsLayoutPoint(x, y, MM))
        it.attemptResize(QgsLayoutSize(w, h, MM))
        if nombre:
            it.setId(nombre)
        return it

    def texto(self, t, x, y, w, h, tam, color="#111111", negrita=False, alinear="centro"):
        it = QgsLayoutItemLabel(self.lay)
        it.setText(t)
        f = QFont("Arial")
        f.setBold(negrita)
        tf = QgsTextFormat()
        tf.setFont(f)
        tf.setSize(tam)
        tf.setColor(QColor(color))
        it.setTextFormat(tf)
        it.setMarginX(0)
        it.setMarginY(0)
        it.setHAlign({"centro": Qt.AlignmentFlag.AlignHCenter, "izq": Qt.AlignmentFlag.AlignLeft,
                      "der": Qt.AlignmentFlag.AlignRight}[alinear])
        it.setVAlign(Qt.AlignmentFlag.AlignVCenter)
        return self._poner(it, x, y, w, h)

    def cuadro(self, x, y, w, h, relleno="255,255,255,0", borde="#000000", grosor=0.3):
        it = QgsLayoutItemShape(self.lay)
        it.setShapeType(_tipo(QgsLayoutItemShape, "Rectangle", "Shape"))
        it.setSymbol(QgsFillSymbol.createSimple(
            {"color": relleno, "outline_color": borde, "outline_width": str(grosor)}))
        return self._poner(it, x, y, w, h)

    def imagen(self, archivo, x, y, w, h):
        it = QgsLayoutItemPicture(self.lay)
        self._poner(it, x, y, w, h)
        it.setPicturePath(archivo)
        it.setPictureAnchor(_tipo(type(it), "Middle", "ReferencePoint"))
        return it

    def mapa(self, nombre, x, y, w, h, capas, crs, centro, escala, marco=True):
        it = QgsLayoutItemMap(self.lay)
        self._poner(it, x, y, w, h, nombre)
        it.setCrs(crs)
        it.setLayers(capas)
        it.setKeepLayerSet(True)
        ax, ay = w / 2000.0 * escala, h / 2000.0 * escala
        it.setExtent(QgsRectangle(centro.x() - ax, centro.y() - ay, centro.x() + ax, centro.y() + ay))
        it.setFrameEnabled(marco)
        it.setFrameStrokeWidth(QgsLayoutMeasurement(0.3, MM))
        it.setBackgroundColor(QColor("white"))
        return it


def _escala(ancho_m, alto_m, w, h, holgura=1.04):
    pide = max(ancho_m / w, alto_m / h) * 1000 * holgura
    return next((e for e in ESCALAS if e >= pide), ESCALAS[-1])


def _reja(m, tam, marca):
    """Coordenadas geográficas en el borde, como en los mapas de las prácticas."""
    g = QgsLayoutItemMapGrid(tr("Coordenadas"), m)
    wgs = QgsCoordinateReferenceSystem("EPSG:4326")
    g.setCrs(wgs)
    grados = m.extent().height() / 111320.0
    paso = next((p for p in (1 / 60, 2 / 60, 5 / 60, 10 / 60, 0.25, 0.5, 1, 2, 5) if grados / p <= 7), 5)
    g.setIntervalX(paso)
    g.setIntervalY(paso)
    g.setStyle(_tipo(QgsLayoutItemMapGrid, "FrameAnnotationsOnly", "GridStyle"))
    g.setFrameStyle(_tipo(QgsLayoutItemMapGrid, "InteriorExteriorTicks", "FrameStyle"))
    g.setFrameWidth(marca)
    g.setAnnotationEnabled(True)
    g.setAnnotationFormat(_tipo(QgsLayoutItemMapGrid,
                                "DegreeMinute", "AnnotationFormat"))
    g.setAnnotationPrecision(0)
    f = QgsTextFormat()
    f.setFont(QFont("Arial"))
    f.setSize(tam)
    g.setAnnotationTextFormat(f)
    vert = _tipo(QgsLayoutItemMapGrid, "Vertical", "AnnotationDirection")
    vdes = _tipo(QgsLayoutItemMapGrid, "VerticalDescending", "AnnotationDirection")
    lado = lambda n: _tipo(QgsLayoutItemMapGrid, n, "BorderSide")  # noqa: E731
    g.setAnnotationDirection(vert, lado("Left"))
    g.setAnnotationDirection(vdes, lado("Right"))
    m.grids().addGrid(g)
    # Cada borde solo lleva su coordenada: longitud arriba y abajo, latitud a los lados.
    lon = _tipo(QgsLayoutItemMapGrid, "LongitudeOnly", "DisplayMode")
    lat = _tipo(QgsLayoutItemMapGrid, "LatitudeOnly", "DisplayMode")
    for n, modo in (("Left", lat), ("Right", lat), ("Top", lon), ("Bottom", lon)):
        g.setAnnotationDisplay(modo, lado(n))
        g.setFrameDivisions(modo, lado(n))


def _recuadros(capa, cuenca, base, centro, escala, w, h, tam):
    """Ampliaciones para las cuencas madre con muchas hijas pequeñas.

    Devuelve [(código madre, x, y, ancho, alto, extensión, escala)], en mm desde la
    esquina del mapa, en lugares donde el recuadro no tapa la cuenca.
    """
    chicas, cajas = {}, {}
    min_m = tam * 0.3528 * 3.6 / 1000.0 * escala        # ancho de un código, en el terreno
    for f in capa.getFeatures():
        g = f.geometry()
        madre = f["codigo"][:base + 1]
        cajas.setdefault(madre, QgsRectangle()).combineExtentWith(g.boundingBox())
        if g.area() < 0.35 * min_m * min_m:
            chicas[madre] = chicas.get(madre, 0) + 1
    pide = sorted((m for m, k in chicas.items() if k >= 5), key=lambda m: -chicas[m])[:2]
    contorno = QgsGeometry.unaryUnion([f.geometry() for f in cuenca.getFeatures()]).simplify(300)
    contorno = contorno.buffer(3 / 1000.0 * escala, 4)
    x0, y1 = centro.x() - w / 2000.0 * escala, centro.y() + h / 2000.0 * escala
    ocupado, sal = [(w - 28, 0, 28, 36)], []            # el norte va arriba a la derecha
    for madre in pide:
        ext = cajas[madre]
        for ancho in range(int(w * 0.42), int(w * 0.2), -4):
            alto = min(ancho * 0.95, max(ancho * 0.5, ancho * ext.height() / ext.width()))
            lugar = None
            for y in range(4, int(h - alto - 3), 4):
                for x in list(range(4, int(w - ancho - 3), 4)):
                    if any(x < a + c + 3 and x + ancho + 3 > a and y < b + d + 3 and y + alto + 3 > b
                           for a, b, c, d in ocupado):
                        continue
                    rect = QgsRectangle(x0 + x / 1000.0 * escala, y1 - (y + alto) / 1000.0 * escala,
                                        x0 + (x + ancho) / 1000.0 * escala, y1 - y / 1000.0 * escala)
                    if not contorno.intersects(QgsGeometry.fromRect(rect)):
                        lugar = (x, y)
                        break
                if lugar:
                    break
            if lugar:
                e = _escala(ext.width(), ext.height(), ancho, alto - 6, 1.08)
                if e <= escala / 1.7:
                    sal.append((madre, lugar[0], lugar[1], ancho, alto, ext, e))
                    ocupado.append((lugar[0], lugar[1], ancho, alto))
                break
    return sal


def _componer(capa, cuenca, base, escala, w, h):
    """Corre el mapa hacia un lado si así caben más ampliaciones, y más grandes."""
    ext = cuenca.extent()
    sobra = max(0, (w / 1000.0 * escala - ext.width()) / 2 - 0.004 * escala)
    mejor = None
    for t in (0, 0.35, -0.35, 0.7, -0.7, 1, -1):
        q = QgsPointXY(ext.center().x() + t * sobra, ext.center().y())
        recs = _recuadros(capa, cuenca, base, q, escala, w, h, TAM_CODIGO)
        nota = sum(escala / x[6] for x in recs) + 2 * len(recs)
        if mejor is None or nota > mejor[0] + 0.01:
            mejor = (nota, q, recs)
    return mejor[1], mejor[2]


def _rotular(pr, crs, capa, cuenca, base, nivel, centro, escala, w, h, recs, archivo):
    """{id del mapa: capas de códigos}"""
    elegidas = set(_destacadas(capa, nivel, base))
    todas = [(f["codigo"], f.geometry()) for f in capa.getFeatures() if f["codigo"] in elegidas]
    contorno = QgsGeometry.unaryUnion([f.geometry() for f in cuenca.getFeatures()]).simplify(100)
    mm = escala / 1000.0
    x0, y1 = centro.x() - w / 2 * mm, centro.y() + h / 2 * mm
    marco = QgsRectangle(x0 + mm, y1 - (h - 1) * mm, x0 + (w - 1) * mm, y1 - mm)
    tapados = [QgsRectangle(x0 + x * mm, y1 - (y + b) * mm, x0 + (x + a) * mm, y1 - y * mm)
               for _, x, y, a, b, _, _ in recs]
    tapados.append(QgsRectangle(x0 + (w - 28) * mm, y1 - 36 * mm, x0 + w * mm, y1))
    aparte = {q[0] for q in recs}
    tam = 9 if len(todas) <= 9 else TAM_CODIGO
    sal = {"principal": ubicar([u for u in todas if u[0][:base + 1] not in aparte], contorno, marco,
                               tapados, escala, tam)}
    for i, (madre, _, _, a, b, e, esc) in enumerate(recs):
        ax, ay = a / 2000.0 * esc, (b - 6) / 2000.0 * esc
        q = e.center()
        m = QgsRectangle(q.x() - ax, q.y() - ay, q.x() + ax, q.y() + ay).buffered(-esc / 1000.0)
        propias = [u for u in todas if u[0].startswith(madre)]
        sal["detalle%d" % i] = ubicar(propias, QgsGeometry.unaryUnion([u[1] for u in propias]),
                                      m, [], esc, TAM_CODIGO + 0.5)
    capas = {}
    for k, puntos in sal.items():
        capas[k] = _capas_rotulos(crs, puntos, tam if k == "principal" else TAM_CODIGO + 0.5,
                                  archivo, "nivel_%d_%s" % (nivel, k))
        for v in capas[k]:
            pr.addMapLayer(v, False)
    return capas


def _nombre(r):
    nombre = re.sub(r"\bRio\b", "Río", r["rotulo"].get("nombre", "").strip())
    return "%s (%s)" % (nombre.upper(), r["codigo"]) if nombre else tr("CUENCA ") + r["codigo"]


def _lineas(texto, por_linea):
    """Cuántas líneas ocupa un texto, contando las que el ancho obliga a partir."""
    return sum(len(textwrap.wrap(t, por_linea)) or 1 for t in texto.split("\n"))


def _titulo(H, r, lineas, px, y, W, h, k):
    """Título, institución y logos. El texto se achica si es largo; sin logos, se reparte."""
    rot = r["rotulo"]
    logos = [x for x in rot["logos"] if x]
    alto = h / k - (17 if logos else 3)
    titulo = "\n".join(x for x in lineas if x)
    inst = "\n".join(x for x in (rot["universidad"], rot["carrera"]) if x)
    parte = 14 if inst and logos else alto * (0.52 if inst else 1)
    f = min(1.0, 3.0 / _lineas(titulo, 33)) ** 0.7
    H.texto(titulo, px + 1, y + 1.5 * k, W - 2, parte * k, 8.3 * k * f, AZUL, True)
    if inst:
        f = min(1.0, 3.0 / _lineas(inst, 42)) ** 0.8
        H.texto(inst, px + 2, y + (2 + parte) * k, W - 4, (alto - parte) * k, 7.2 * k * f)
    if len(logos) == 2:
        H.imagen(logos[0], px + 2, y + 28 * k, 35 * k, h - 30 * k)
        H.imagen(logos[1], px + W - 20 * k, y + 28 * k, 18 * k, h - 30 * k)
    elif logos:
        H.imagen(logos[0], px + 2, y + 28 * k, W - 4, h - 30 * k)


def _escala_y_datum(H, r, m, escala, px, y, W, h, k):
    H.texto("1:" + num(escala)[:-2], px, y + 1 * k, W, 6.5 * k, 14 * k)
    b = QgsLayoutItemScaleBar(H.lay)
    H.lay.addLayoutItem(b)
    b.setStyle("Single Box")
    b.setLinkedMap(m)
    b.setUnits(QgsUnitTypes.DistanceKilometers)
    b.setUnitLabel("km")
    b.setNumberOfSegmentsLeft(1)
    b.setNumberOfSegments(2)
    tope = 13 * k / 1000.0 * escala / 1000.0
    b.setUnitsPerSegment(max(v * 10 ** e for e in range(-3, 4) for v in (1, 2, 5) if v * 10 ** e <= tope))
    f = QgsTextFormat()
    f.setFont(QFont("Arial"))
    f.setSize(8 * k)
    b.setTextFormat(f)
    b.setHeight(2 * k)
    b.update()
    b.attemptMove(QgsLayoutPoint(px + (W - b.rect().width()) / 2, y + 7.5 * k, MM))
    H.texto(tr("Datum: WGS-84\nProyección: UTM zona %d %s") % (
        r["epsg"] % 100, tr("Sur") if r["epsg"] // 100 == 327 else tr("Norte")),
        px, y + h - 9.5 * k, W, 8.5 * k, 8 * k)


def _referencias(H, r, px, y, W, h, k):
    rot = r["rotulo"]
    dem = os.path.splitext(os.path.basename(r["dem"]))[0]
    partes = [tr("Referencia: ") + rot["referencia"]] if rot["referencia"] else []
    partes += ["DEM: " + re.sub(r"^DEM[ _]", "", dem).replace("_", " "),
               tr("Codificación Pfafstetter. HidroRey %s, creado por %s") % (r["version"], CREADOR)]
    if rot["autor"]:
        partes.append(tr("Elaborado por: ") + rot["autor"])
    H.texto("\n".join(partes), px + 1.5 * k, y + 0.8, W - 3 * k, h - 1.6, 6.3 * k, alinear="izq")


def mapa_nivel(pr, r, c, nivel, archivo=""):
    base = len(r["codigo"])
    crs = QgsCoordinateReferenceSystem("EPSG:%d" % r["epsg"])
    primero = nivel == base + 1
    ancho, alto = (279.4, 215.9) if primero else (420.0, 297.0)
    k = 1.0 if primero else 1.4                         # tamaño de letra y panel
    px = ancho - 8.7 - 60 * k
    my, mh = 12.4, alto - 24.7
    mx, mw = 14.9, px - 14.9 - 12
    H = Hoja(pr, tr("Mapa nivel %d") % nivel, ancho, alto)

    ext = c["cuenca"].extent()
    escala = _escala(ext.width(), ext.height(), mw, mh)
    capa = c[nivel]
    orden = [c["salidas"], c["cuenca"], c["limites"], c["principales"], capa]
    if "vecinas" in c:
        orden.append(c["vecinas"])
    centro, recs = _componer(capa, c["cuenca"], base, escala, mw, mh) if nivel == base + 2 \
        else (QgsPointXY(ext.center()), [])
    rotulos = _rotular(pr, crs, capa, c["cuenca"], base, nivel, centro, escala, mw, mh, recs, archivo)
    m = H.mapa("principal", mx, my, mw, mh, rotulos.get("principal", []) + orden, crs, centro, escala)
    _reja(m, 7 * k, 2 * k)

    for i, (madre, x, y, w, h, e, esc) in enumerate(recs):
        H.cuadro(mx + x, my + y, w, 6, "#ffffff")
        H.texto(tr("Detalle de la %s   (1:%s)") % (madre, num(esc)[:-2]), mx + x, my + y, w, 6, 8.5,
                negrita=True)
        H.mapa("detalle%d" % i, mx + x, my + y + 6, w, h - 6, rotulos["detalle%d" % i] + orden,
               crs, e.center(), esc)
    H.imagen(os.path.join(IMAGENES, "norte.png"), mx + mw - 20 * k, my + 3, 17 * k, 21 * k)

    # Columna derecha -----------------------------------------------------------
    W = 60 * k
    total = mh + 4
    altos = [0.225, 0.325, 0.15, 0.185, 0.115]
    y = my - 2
    filas = []
    for a in altos:
        filas.append((y, a * total))
        H.cuadro(px, y, W, a * total)
        y += a * total

    y, h = filas[0]
    _titulo(H, r, [r["rotulo"]["titulo"], tr("DE NIVEL %d") % nivel, _nombre(r)], px, y, W, h, k)

    y, h = filas[1]
    H.texto(tr("Leyenda"), px, y + 1 * k, W, 6 * k, 13 * k, AZUL)
    areas = {f["codigo"]: f["area_km2"] for f in c[base + 1].getFeatures()}
    quietas = [f for f in capa.getFeatures() if f["nivel"] < nivel]
    revisar = [f for f in capa.getFeatures() if f["estado_revision"] in ambos(REVISAR)]
    marcas = bool(quietas) + bool(revisar)
    paso = (h - (9.5 if primero else 15) * k) / (12.4 + marcas)
    yy = y + 8 * k
    H.texto(tr("Cuenca de nivel %d") % (base + 1), px + 3 * k,
            yy, 34 * k, paso, 7 * k, negrita=True, alinear="izq")
    H.texto(tr("Área (km²)"), px + W - 23 * k, yy, 20 * k, paso, 7 * k, negrita=True, alinear="der")
    yy += paso
    for cod in sorted(areas):
        H.cuadro(px + 3 * k, yy + 0.5, 7 * k, paso - 1, COLORES[cod[base]], "#4a4a4a", 0.15)
        H.texto(cod, px + 12 * k, yy, 24 * k, paso, 8 * k, alinear="izq")
        H.texto(num(areas[cod]), px + W - 23 * k, yy, 20 * k, paso, 8 * k, alinear="der")
        yy += paso
    H.texto("Total", px + 12 * k, yy, 24 * k, paso, 8 * k, negrita=True, alinear="izq")
    H.texto(num(sum(areas.values())), px + W - 23 * k, yy, 20 * k, paso, 8 * k, negrita=True, alinear="der")
    yy += paso * 1.15
    H.cuadro(px + 3 * k, yy + paso / 2, 7 * k, 0.01, borde="#1577a8", grosor=0.7)
    H.texto(tr("Río"), px + 12 * k, yy, 12 * k, paso, 7.5 * k, alinear="izq")
    tri = QgsLayoutItemShape(H.lay)
    tri.setShapeType(_tipo(QgsLayoutItemShape, "Triangle", "Shape"))
    tri.setSymbol(QgsFillSymbol.createSimple({"color": "#d11f1f", "outline_style": "no"}))
    H._poner(tri, px + 26 * k, yy + 0.4, 3.4 * k, paso - 0.8)
    H.texto(tr("Salida de la cuenca"), px + 31 * k, yy, 28 * k, paso, 7.5 * k, alinear="izq")
    if quietas:
        yy += paso
        H.cuadro(px + 3 * k, yy + 0.5, 7 * k, paso - 1, COLOR_QUIETA, "#4a4a4a", 0.15)
        H.texto(tr("No se dividió al nivel %d (%d)") % (nivel, len(quietas)), px + 12 * k, yy, W - 13 * k, paso,
                7.5 * k, alinear="izq")
    if revisar:
        yy += paso
        H.cuadro(px + 3 * k, yy + 0.5, 7 * k, paso - 1, "255,255,255,0", COLOR_REVISAR, 0.5)
        H.texto(tr("Conviene revisarla (%d)") % len(revisar), px + 12 * k, yy, W - 13 * k, paso, 7.5 * k,
                alinear="izq")
    if not primero:
        yy += paso * 1.05
        n = capa.featureCount()
        H.texto(tr("%d cuencas en el mapa. Tono fuerte: cuenca (par).\nTono claro: intercuenca (impar).") % n,
                px + 3 * k, yy, W - 5 * k, y + h - yy - 0.8, 6.3 * k, alinear="izq")

    y, h = filas[2]
    _escala_y_datum(H, r, m, escala, px, y, W, h, k)

    y, h = filas[3]
    H.texto(tr("Ubicación"), px + W - 24 * k, y + 1 * k, 22 * k, 5 * k, 8 * k)
    if "pais" in c:
        e = c["pais"].extent()
        H.mapa("ubicacion", px + 1, y + 1, W - 24 * k, h - 2, [c["lugar"], c["pais"]], crs, e.center(),
               max(e.width() / (W - 24 * k - 1), e.height() / (h - 4)) * 1000, marco=False)
        H.texto(tr("Cuenca\n%s") % r["codigo"], px + W - 24 * k,
                y + 8 * k, 22 * k, 8 * k, 7.5 * k, "#a52a3c", True)

    y, h = filas[4]
    _referencias(H, r, px, y, W, h, k)
    return H.lay


def mapa_cuenca(pr, r, c, memoria, nivel, codigo):
    """Hoja carta de una sola cuenca, con sus subcuencas si el nivel siguiente existe."""
    base = len(r["codigo"])
    crs = pr.crs()

    def capa(origen, filtro):
        v = memoria.copia(origen, filtro)
        pr.addMapLayer(v, False)
        return v
    contorno = capa(r["capas"][nivel], "\"codigo\" = '%s'" % codigo)
    estilo_contorno(contorno, "#000000", "0.8")
    rios = capa("rios", "\"codigo\" LIKE '%s%%'" % codigo)
    estilo_rios(rios)
    datos = next(contorno.getFeatures())
    hijas = []
    if nivel + 1 in r["capas"]:
        unidades = capa(r["capas"][nivel + 1], "\"codigo\" LIKE '%s%%'" % codigo)
        hijas = sorted((f["codigo"], f["area_km2"]) for f in unidades.getFeatures())
    if len(hijas) < 2:
        hijas, unidades = [], capa(r["capas"][nivel], "\"codigo\" = '%s'" % codigo)
    estilo_unidades(unidades, False, revisar=True)
    revisar = [f["codigo"] for f in unidades.getFeatures() if f["estado_revision"] in ambos(REVISAR)]
    salida = capa("salidas", "\"codigo\" = '%s'" % codigo)
    salida.setRenderer(c["salidas"].renderer().clone())

    H = Hoja(pr, tr("Cuenca %s") % codigo, 279.4, 215.9)
    px, W, mx, my, mw, mh = 210.7, 60.0, 14.9, 12.4, 183.8, 191.2
    ext = contorno.extent()
    escala = _escala(ext.width(), ext.height(), mw, mh - 4, 1.08)
    mm, q = escala / 1000.0, ext.center()
    marco = QgsRectangle(q.x() - (mw / 2 - 1) * mm, q.y() - (mh / 2 - 1) * mm,
                         q.x() + (mw / 2 - 1) * mm, q.y() + (mh / 2 - 1) * mm)
    norte = QgsRectangle(q.x() + (mw / 2 - 22) * mm, q.y() + (mh / 2 - 26) * mm,
                         q.x() + mw / 2 * mm, q.y() + mh / 2 * mm)
    puntos = ubicar([(f["codigo"], f.geometry()) for f in unidades.getFeatures()],
                    datos.geometry(), marco, [norte], escala, 9)
    rotulos = _capas_rotulos(crs, puntos, 9)
    for v in rotulos:
        pr.addMapLayer(v, False)
    m = H.mapa("principal", mx, my, mw, mh,
               rotulos + [salida, contorno, rios, unidades, c["otras_%d" % nivel]], crs, q, escala)
    _reja(m, 7, 2)
    H.imagen(os.path.join(IMAGENES, "norte.png"), mx + mw - 20, my + 3, 17, 21)

    y, altos = my - 2, [0.225, 0.325, 0.15, 0.185, 0.115]
    filas = []
    for a in altos:
        filas.append((y, a * (mh + 4)))
        H.cuadro(px, y, W, a * (mh + 4))
        y += a * (mh + 4)

    y, h = filas[0]
    _titulo(H, r, [r["rotulo"]["titulo"], tr("CUENCA %s (NIVEL %d)") %
            (codigo, nivel), _nombre(r)], px, y, W, h, 1)

    y, h = filas[1]
    H.texto(tr("Leyenda"), px, y + 1, W, 6, 13, AZUL)
    paso, yy = (h - 9) / (13.0 + bool(revisar)), y + 8

    def fila(a, b, negrita=False, x=3):
        H.texto(a, px + x, yy, 34, paso, 7.5, negrita=negrita, alinear="izq")
        H.texto(b, px + W - 31, yy, 28, paso, 7.5, negrita=negrita, alinear="der")
    if hijas:
        fila(tr("Cuenca de nivel %d") % (nivel + 1), tr("Área (km²)"), True)
        yy += paso
        for cod, area in hijas:
            H.cuadro(px + 3, yy + 0.5, 7, paso - 1, COLORES[cod[-1]], "#4a4a4a", 0.15)
            fila(cod, num(area), x=12)
            yy += paso
        fila("Total", num(datos["area_km2"]), True, 12)
        yy += paso
    else:
        cifras = [(tr("Código"), codigo), (tr("Tipo"), str(datos["tipo"]).capitalize()),
                  (tr("Área"), num(datos["area_km2"]) + " km²"),
                  (tr("Perímetro"), num(datos["perimetro_km"]) + " km"),
                  (tr("Altura de la salida"), num(datos["cota_salida"])[:-2] + " m"),
                  (tr("Desagua en"), str(datos["drena_a"] or "") or tr("fuera de la ") + r["codigo"])]
        for a, b in cifras:
            fila(a, b)
            yy += paso * 1.1
        # Lo que hay que saber de esta cuenca, en palabras.
        notas = [m for x, _, _, m in r["sin_dividir"][max(r["capas"])] if x == codigo]
        notas = [tr("No se dividió: %s.") % tr(m) for m in notas]
        for x, _, _, avisos in r["por_revisar"][nivel]:
            if x == codigo:
                notas += [tr("Revisar: %s") % tr(QUE_HACER[a][0]) for a in avisos if a in QUE_HACER]
        if notas:
            H.texto("\n".join(notas), px + 3, yy + 0.5, W - 6, paso * 3.8, 6.3, alinear="izq")
        yy += paso * 4
    H.cuadro(px + 3, yy + paso / 2, 7, 0.01, borde="#1577a8", grosor=0.7)
    H.texto(tr("Río"), px + 12, yy, 12, paso, 7.5, alinear="izq")
    if salida.featureCount():
        tri = QgsLayoutItemShape(H.lay)
        tri.setShapeType(_tipo(QgsLayoutItemShape, "Triangle", "Shape"))
        tri.setSymbol(QgsFillSymbol.createSimple({"color": "#d11f1f", "outline_style": "no"}))
        H._poner(tri, px + 26, yy + 0.4, 3.4, paso - 0.8)
        H.texto(tr("Salida de la cuenca"), px + 31, yy, 28, paso, 7.5, alinear="izq")
    if revisar:
        yy += paso
        H.cuadro(px + 3, yy + 0.5, 7, paso - 1, "255,255,255,0", COLOR_REVISAR, 0.5)
        H.texto(tr("Conviene revisarla") + (" (%d)" % len(revisar) if hijas else ""), px + 12, yy, W - 13, paso,
                7.5, alinear="izq")

    y, h = filas[2]
    _escala_y_datum(H, r, m, escala, px, y, W, h, 1)

    y, h = filas[3]
    H.texto(tr("Ubicación"), px + W - 24, y + 1, 22, 5, 8)
    lugar = capa(r["capas"][nivel], "\"codigo\" = '%s'" % codigo)
    lugar.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple(
        {"color": "#d1495b", "outline_color": "#7a1f2c", "outline_width": "0.2"})))
    e = c["cuenca"].extent()
    H.mapa("ubicacion", px + 1, y + 1, W - 24, h - 2, [lugar, c["fondo"]], crs, e.center(),
           max(e.width() / (W - 26), e.height() / (h - 4)) * 1000, marco=False)
    H.texto(tr("Dentro de la\ncuenca\n%s") % codigo[:base], px + W - 24, y + 8, 22, 12, 7.5, "#a52a3c", True)

    y, h = filas[4]
    _referencias(H, r, px, y, W, h, 1)
    return H.lay


def _capas_comunes(pr, r, memoria, nivel):
    c = {"cuenca": memoria.copia("cuenca_inicial"), "fondo": memoria.copia("cuenca_inicial"),
         "salidas": memoria.copia("salidas", "false"),
         "otras_%d" % nivel: memoria.copia(r["capas"][nivel])}
    c["salidas"].setRenderer(_simbolo_salida())
    for clave, relleno, borde in (("fondo", "#dfe4e1", "#8d9691"),
                                  ("otras_%d" % nivel, "#ffffff", "#8a8a8a")):
        c[clave].setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple(
            {"color": relleno, "outline_color": borde, "outline_width": "0.2"})))
    for v in c.values():
        pr.addMapLayer(v, False)
    return c


def _quitar_mapas(carpeta):
    """Borra los mapas que HidroRey dejó ahí en una corrida anterior, y nada más."""
    rutas = [carpeta + ".pdf"]
    if os.path.isdir(carpeta):
        rutas += [os.path.join(carpeta, f) for f in os.listdir(carpeta)
                  if re.fullmatch(r"Mapa?_[0-9]+\.(pdf|png)", f)]
    for ruta in rutas:
        try:
            if os.path.isfile(ruta):
                os.remove(ruta)
        except OSError:                             # abierto en otro programa: se queda
            pass
    if os.path.isdir(carpeta) and not os.listdir(carpeta):
        os.rmdir(carpeta)


def exportar_cuencas(r, memoria, decir=lambda t: None):
    """Un mapa por cada cuenca.

    Las cuencas que se dividen en el nivel siguiente van en una carpeta de 06_Mapas:
    todas unidas en un PDF y sueltas solo en PNG. Si se pidieron las cuencas por
    separado, cada mapa (PDF y PNG) queda además en la carpeta de su cuenca.
    """
    for nivel, capa in sorted(r["capas"].items()):
        divididas = set()
        if nivel + 1 in r["capas"]:
            divididas = {f["codigo_madre"] for f in memoria.capas[r["capas"][nivel + 1]].getFeatures()
                         if f["nivel"] == nivel + 1}
        codigos = sorted(f["codigo"] for f in memoria.capas[capa].getFeatures())
        propias = nivel in r.get("separadas", {})
        if not propias:
            codigos = [x for x in codigos if x in divididas]
        if not codigos:
            continue
        if len(codigos) > MAX_MAPAS:
            decir(tr("El nivel %d tiene %d cuencas: no se hace un mapa de cada una (máximo %d).")
                  % (nivel, len(codigos), MAX_MAPAS))
            continue
        viejo = os.path.join(r["carpeta"], tr("06_Mapas"), tr("Cuencas_nivel_%d_con_sus_subcuencas") % nivel)
        nombre = os.path.basename(viejo) + tr("_nivel_%d") % (nivel + 1)
        carpeta = os.path.join(r["carpeta"], tr("06_Mapas"), nombre)
        _quitar_mapas(viejo)                        # así se llamaba hasta la versión 0.2.2
        _quitar_mapas(carpeta)
        crs = QgsCoordinateReferenceSystem("EPSG:%d" % r["epsg"])
        libro = None
        for i, codigo in enumerate(codigos):
            if i % 10 == 0:
                decir(tr("Mapas de cada cuenca del nivel %d: %d de %d…") % (nivel, i, len(codigos)))
            pr = QgsProject()                       # uno por mapa, para no acumular capas
            pr.setCrs(crs)
            c = _capas_comunes(pr, r, memoria, nivel)
            lay = mapa_cuenca(pr, r, c, memoria, nivel, codigo)
            suelto = os.path.join(carpeta, "Mapa_%s.png" % codigo)
            if codigo in divididas:
                os.makedirs(carpeta, exist_ok=True)
                libro = libro or Libro(os.path.join(carpeta, nombre + ".pdf"))
                libro.agregar(lay)
                _png(lay, suelto, 200)
            if propias:
                ruta = os.path.join(carpeta_cuenca(r["carpeta"], nivel, codigo), tr("Mapa_") + codigo)
                _pdf(lay, ruta + ".pdf", 200)
                if codigo in divididas:
                    shutil.copyfile(suelto, ruta + ".png")
                else:
                    _png(lay, ruta + ".png", 200)
            pr.clear()
        if libro is not None:
            libro.cerrar()


def exportar_mapas(r, memoria, decir=lambda t: None):
    """PDF y PNG de cada nivel, dibujados con copias en memoria de las capas."""
    pr = QgsProject()
    pr.setCrs(QgsCoordinateReferenceSystem("EPSG:%d" % r["epsg"]))
    c = _capas(r, memoria.con_nombre)
    for v in c.values():
        pr.addMapLayer(v, False)
    for n in sorted(r["capas"]):
        decir(tr("Mapa del nivel %d…") % n)
        _exportar(mapa_nivel(pr, r, c, n),
                  os.path.join(r["carpeta"], tr("06_Mapas"), tr("Mapa_%s_nivel_%d") % (r["codigo"], n)))
    pr.clear()


def proyecto(r, con_mapas=True):
    """Escribe HidroRey_<código>.qgz con las capas y los mapas, listos para editar."""
    pr = QgsProject()
    pr.setCrs(QgsCoordinateReferenceSystem("EPSG:%d" % r["epsg"]))
    pr.setTitle("HidroRey %s" % r["codigo"])
    c = _capas(r, lambda *a: abrir(r, *a))
    _agregar(pr, pr.layerTreeRoot(), r, c)
    ruta = r["gpkg"][:-5] + ".qgz"
    pr.setFileName(ruta)                 # antes de los mapas: así las rutas quedan relativas
    if con_mapas:
        codigos = os.path.join(r["carpeta"], tr("06_Mapas"), tr("codigos_de_los_mapas.gpkg"))
        if os.path.exists(codigos):
            os.remove(codigos)
        for n in sorted(r["capas"]):
            pr.layoutManager().addLayout(mapa_nivel(pr, r, c, n, codigos))
    if not pr.write(ruta):
        raise RuntimeError(tr("no se pudo escribir %s") % ruta)
    pr.clear()
    return ruta


class Libro:
    """PDF de varias hojas carta, una por mapa.

    Se dibuja mapa por mapa: exportar un solo diseño de QGIS con muchas páginas se vuelve
    cada vez más lento (con 68 páginas tarda varios minutos).
    """

    def __init__(self, ruta, dpi=200):
        self.ruta, self.dpi, self.p = ruta, dpi, None
        self.w = QPdfWriter(ruta)
        self.w.setCreator("HidroRey")
        self.w.setResolution(dpi)
        self.w.setPageMargins(QMarginsF(0, 0, 0, 0))

    def agregar(self, lay):
        c = lay.renderContext()
        c.setDpi(self.dpi)
        c.setTextRenderFormat(_tipo(QgsRenderContext, "TextFormatAlwaysText", "TextRenderFormat"))
        hoja = lay.pageCollection().page(0).pageSize()
        self.w.setPageSize(QPageSize(QSizeF(hoja.width(), hoja.height()), QPageSize.Unit.Millimeter))
        self.w.setPageMargins(QMarginsF(0, 0, 0, 0))
        if self.p is None:
            self.p = QPainter()
            if not self.p.begin(self.w):
                raise RuntimeError(tr("no se pudo escribir %s (¿está abierto?)") % self.ruta)
        else:
            self.w.newPage()
        QgsLayoutExporter(lay).renderPage(self.p, 0)

    def cerrar(self):
        self.p.end()


def _pdf(lay, ruta, dpi):
    a = QgsLayoutExporter.PdfExportSettings()
    # Texto de verdad en el PDF: así se puede buscar un código con Ctrl+F.
    a.textRenderFormat = _tipo(QgsRenderContext, "TextFormatAlwaysText", "TextRenderFormat")
    a.dpi = dpi
    a.simplifyGeometries = True
    if int(QgsLayoutExporter(lay).exportToPdf(ruta, a)) != 0:
        raise RuntimeError(tr("no se pudo escribir %s (¿está abierto?)") % ruta)


def _exportar(lay, ruta, dpi=300):
    _pdf(lay, ruta + ".pdf", dpi)
    _png(lay, ruta + ".png", dpi)


def _png(lay, ruta, dpi):
    b = QgsLayoutExporter.ImageExportSettings()
    b.dpi = dpi
    b.exportMetadata = False
    b.generateWorldFile = False
    if int(QgsLayoutExporter(lay).exportToImage(ruta, b)) != 0:
        raise RuntimeError(tr("no se pudo escribir %s (¿está abierto?)") % ruta)


def _agregar(pr, raiz, r, c):
    """Orden de las capas en el panel; solo quedan visibles las del último nivel."""
    final = r["nivel_final"]
    base = len(r["codigo"])
    visibles = {"salidas", "cuenca", "limites", "principales", final}
    if final == base + 1:
        visibles.discard("limites")
    claves = ["salidas", "cuenca", "limites", "principales", "rios"]
    claves += sorted(r["capas"], reverse=True) + ["vecinas"]
    for k in claves:
        if k in c:
            pr.addMapLayer(c[k], False)
            n = raiz.addLayer(c[k])
            n.setItemVisibilityChecked(k in visibles)
            n.setExpanded(False)
    if "pais" in c:
        g = raiz.addGroup(tr("Mapa de ubicación"))
        for k in ("lugar", "pais"):
            pr.addMapLayer(c[k], False)
            g.addLayer(c[k])
        g.setItemVisibilityChecked(False)
        g.setExpanded(False)
    g = raiz.addGroup(tr("DEM e hidrología (TIF)"))
    tierra = ["#2c7a4b", "#a9cf7c", "#f4e7a1", "#d49a52", "#8f5a34", "#f5f3f0"]
    for archivo, nombre in ((("01_DEM", tr("dem_cuenca_%s.tif") % r["codigo"]), tr("DEM de la cuenca")),
                            (("01_DEM", tr("dem_rellenado.tif")), tr("DEM rellenado"))):
        v = _raster(r, archivo, nombre, tierra)
        if v is not None:
            pr.addMapLayer(v, False)
            g.addLayer(v).setExpanded(False)
    v = QgsRasterLayer(os.path.join(r["carpeta"], tr("02_Hidrologia"), tr("acumulacion_km2.tif")),
                       tr("Acumulación de flujo (km²)"))
    if v.isValid():
        pr.addMapLayer(v, False)
        g.addLayer(v).setExpanded(False)
    g.setItemVisibilityChecked(False)
    g.setExpanded(False)


def cargar(r):
    """Agrega los resultados al proyecto abierto, en un grupo."""
    pr = QgsProject.instance()
    grupo = pr.layerTreeRoot().insertGroup(0, "HidroRey %s" % r["codigo"])
    _agregar(pr, grupo, r, _capas(r, lambda *a: abrir(r, *a)))
