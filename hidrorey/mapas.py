"""Estilos, proyecto de QGIS y mapas en PDF. Se ejecuta en el hilo principal."""

from qgis.core import (QgsCategorizedSymbolRenderer, QgsFeatureRequest, QgsFillSymbol,
                       QgsLineSymbol, QgsPalLayerSettings, QgsProperty, QgsRendererCategory,
                       QgsSimpleLineSymbolLayer, QgsSingleSymbolRenderer, QgsSymbolLayer,
                       QgsTextBufferSettings, QgsTextFormat, QgsUnitTypes, QgsVectorLayer,
                       QgsVectorLayerSimpleLabeling)
from qgis.PyQt.QtGui import QColor, QFont

from .nucleo import idioma
from .nucleo.idioma import ambos, tr
from .nucleo.pfafstetter import REVISAR

# Pares (afluentes) en tonos fríos; impares (intercuencas) en cálidos; 9, la cabecera, en gris.
COLORES = {"1": "#f6e0a4", "2": "#8fbfe0", "3": "#f3c08a", "4": "#7fc8b8", "5": "#eda98f",
           "6": "#a9b4e6", "7": "#e3b9cf", "8": "#a8d59a", "9": "#cfcabf"}
COLOR_QUIETA = "#6b3fa0"        # cuencas que no se dividieron
COLOR_REVISAR = "#d11f1f"
NOMBRES = {"1": "intercuenca de la salida", "2": "1.er afluente", "3": "intercuenca",
           "4": "2.º afluente", "5": "intercuenca", "6": "3.er afluente", "7": "intercuenca",
           "8": "4.º afluente", "9": "cabecera"}
MM = QgsUnitTypes.LayoutUnit.LayoutMillimeters
ANCHO, ALTO = 420, 297
MAX_ETIQUETAS = 120


def _propiedad(nombre):
    try:
        return getattr(QgsSymbolLayer, nombre)
    except AttributeError:
        return getattr(QgsSymbolLayer.Property, nombre)


def estilo_unidades(capa, etiquetas=True, tam=8, escala_min=0, familia=0, revisar=False,
                    tonos=False, nivel=0):
    """Colorea por el último dígito, o por el dígito `familia` del código.

    Con `familia`, todas las hijas de una misma cuenca comparten color; con `tonos`,
    las pares (cuencas) van en tono lleno y las impares (intercuencas) en tono claro.
    Con `nivel`, las unidades que se quedaron en un nivel anterior van en COLOR_QUIETA.
    """
    cats = []
    for d, color in COLORES.items():
        s = QgsFillSymbol.createSimple({"color": color, "outline_color": "#4a4a4a",
                                        "outline_width": "0.12" if familia else "0.15"})
        if tonos or nivel:
            tono = "if(to_int(right(\"codigo\",1))%%2=1,lighter('%s',118),'%s')" % (color, color) \
                if tonos else "'%s'" % color
            s.symbolLayer(0).setDataDefinedProperty(
                _propiedad("PropertyFillColor"), QgsProperty.fromExpression(
                    "if(\"nivel\"<%d,'%s',%s)" % (nivel, COLOR_QUIETA, tono)))
        if revisar:
            # Segundo trazo, dibujado al final para que las vecinas no tapen el borde rojo.
            rojo = QgsSimpleLineSymbolLayer(QColor(COLOR_REVISAR), 0.5)
            rojo.setDataDefinedProperty(_propiedad("PropertyLayerEnabled"),
                                        QgsProperty.fromExpression("\"estado_revision\" in ('%s','%s')" % ambos(REVISAR)))
            rojo.setRenderingPass(1)
            s.appendSymbolLayer(rojo)
        cats.append(QgsRendererCategory(d, s, d if familia else "%s · %s" % (d, tr(NOMBRES[d]))))
    expr = "substr(\"codigo\",%d,1)" % familia if familia else "right(\"codigo\",1)"
    ren = QgsCategorizedSymbolRenderer(expr, cats)
    ren.setUsingSymbolLevels(revisar)
    capa.setRenderer(ren)
    if etiquetas:
        etiquetar(capa, tam, escala_min)


def etiquetar(capa, tam, escala_min=0):
    f = QgsTextFormat()
    fuente = QFont("Arial")
    fuente.setBold(True)
    f.setFont(fuente)
    f.setSize(tam)
    f.setColor(QColor("#1b1b1b"))
    b = QgsTextBufferSettings()
    b.setEnabled(True)
    b.setSize(0.8)
    b.setColor(QColor("white"))
    f.setBuffer(b)
    p = QgsPalLayerSettings()
    p.fieldName = "codigo"
    p.setFormat(f)
    if escala_min:
        p.scaleVisibility = True
        p.minimumScale = escala_min
        p.maximumScale = 0
    capa.setLabeling(QgsVectorLayerSimpleLabeling(p))
    capa.setLabelsEnabled(True)


def estilo_contorno(capa, color="#1a1a1a", grosor="0.6"):
    capa.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple(
        {"style": "no", "outline_color": color, "outline_width": grosor})))


def estilo_rios(capa):
    s = QgsLineSymbol.createSimple({"color": "#1577a8", "width": "0.3", "capstyle": "round"})
    s.symbolLayer(0).setDataDefinedProperty(
        _propiedad("PropertyStrokeWidth"),
        QgsProperty.fromExpression("0.12+0.11*ln(1+\"aporte_km2\")"))
    capa.setRenderer(QgsSingleSymbolRenderer(s))


def abrir(r, capa, nombre=None, filtro=""):
    v = QgsVectorLayer("%s|layername=%s%s" % (r["gpkg"], capa, "|subset=" + filtro if filtro else ""),
                       nombre or capa, "ogr")
    if not v.isValid():
        raise RuntimeError(tr("no se pudo abrir la capa %s") % capa)
    return v


class Memoria:
    """Copias en memoria de las capas, para dibujar los PDF.

    QGIS cambia el modo de registro del GeoPackage cada vez que abre o cierra una
    capa; abrir y cerrar decenas de ellas mientras se dibuja da errores de lectura.
    """

    def __init__(self, r):
        self.capas = {c: abrir(r, c) for c in ["cuenca_inicial", "rios", "salidas"] +
                      (["contexto"] if r.get("contexto") else []) + list(r["capas"].values())}

    def copia(self, capa, filtro=""):
        pedido = QgsFeatureRequest()
        if filtro:
            pedido.setFilterExpression(filtro)
        return self.capas[capa].materialize(pedido)

    def con_nombre(self, capa, nombre, filtro=""):
        v = self.copia(capa, filtro)
        v.setName(nombre)
        return v


def entregar(r, con_mapas=True, feedback=None):
    from . import impresos, plano
    decir = feedback.pushInfo if feedback else (lambda t: None)
    idioma.fijar(r["idioma"])
    if con_mapas:
        memoria = Memoria(r)
        plano.exportar_mapas(r, memoria, decir)
        plano.exportar_cuencas(r, memoria, decir)
        del memoria
    decir(tr("Armando el proyecto de QGIS…"))
    plano.proyecto(r, con_mapas)
    decir(tr("Escribiendo el informe y el LEEME en PDF…"))
    impresos.informe(r)
    impresos.leeme(r)
    from qgis.utils import iface
    if iface is not None:
        plano.cargar(r)
