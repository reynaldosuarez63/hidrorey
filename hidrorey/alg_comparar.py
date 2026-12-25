import csv
import os

from osgeo import ogr
from qgis.core import (QgsCoordinateTransform, QgsProcessing, QgsProcessingAlgorithm,
                       QgsProcessingException, QgsProcessingParameterFeatureSource,
                       QgsProcessingParameterField, QgsProcessingParameterFileDestination)
from qgis.PyQt.QtGui import QIcon

from . import compat
from .compat import tv
from .nucleo import control, idioma, informe

CLAVES = ["referencia", "hidrorey", "iou", "area_ref", "area_hr", "dif_area", "codigo_igual"]


class Comparar(QgsProcessingAlgorithm):
    def createInstance(self):
        return Comparar()

    def name(self):
        return "comparar"

    def displayName(self):
        return tv("Comparar con una referencia")

    def icon(self):
        return QIcon(os.path.join(os.path.dirname(__file__), "icono.svg"))

    def shortHelpString(self):
        return (tv("Compara las unidades de HidroRey con otra delimitación del mismo nivel (la manual o la "
                "del GeoSIARH). Empareja por forma y calcula el IoU, la diferencia de área y si el "
                   "código coincide. La capa de HidroRey debe estar en metros (UTM), como la entrega."))

    def initAlgorithm(self, config=None):
        pol = [QgsProcessing.SourceType.TypeVectorPolygon]
        self.addParameter(QgsProcessingParameterFeatureSource("PROPIAS", tv("Unidades de HidroRey"), pol))
        self.addParameter(QgsProcessingParameterField("CAMPO_P", tv("Campo del código"), "codigo", "PROPIAS"))
        self.addParameter(QgsProcessingParameterFeatureSource("REFERENCIA", tv("Unidades de referencia"), pol))
        self.addParameter(QgsProcessingParameterField("CAMPO_R", tv("Campo del código de referencia"), None,
                                                      "REFERENCIA"))
        self.addParameter(QgsProcessingParameterFileDestination(
            "INFORME", tv("Informe de comparación"), tv("Página web (*.html)")))

    def processAlgorithm(self, parameters, context, feedback):
        propias = compat.fuente(self, parameters, "PROPIAS", context)
        ref = compat.fuente(self, parameters, "REFERENCIA", context)
        if propias is None or ref is None:
            raise QgsProcessingException(tv("Falta una de las dos capas."))
        if propias.sourceCrs().isGeographic():
            raise QgsProcessingException(tv("La capa de HidroRey debe estar en un sistema en metros (UTM)."))
        conv = QgsCoordinateTransform(ref.sourceCrs(), propias.sourceCrs(), context.transformContext())

        def leer(fuente, clave, conv=None):
            campo = compat.campo(self, parameters, clave, context)
            sal = []
            for f in fuente.getFeatures():
                if not f.hasGeometry():
                    continue
                g, v = f.geometry(), f[campo]
                if conv:
                    g.transform(conv)
                if isinstance(v, float) and v == int(v):
                    v = int(v)
                sal.append((str(v).strip(), ogr.CreateGeometryFromWkb(bytes(g.asWkb()))))
            return sal
        filas, res = control.comparar(leer(propias, "CAMPO_P"), leer(ref, "CAMPO_R", conv))
        filas.sort(key=lambda f: f["referencia"])
        idioma.fijar(compat.idioma_ventana())
        ruta = self.parameterAsFileOutput(parameters, "INFORME", context)
        informe.html_comparacion(ruta, filas, res)
        with open(os.path.splitext(ruta)[0] + ".csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(CLAVES)
            for x in filas:
                w.writerow([("%.4f" % x[k]).replace(".", ",") if isinstance(x[k], float)
                            else ({True: "sí", False: "no"}[x[k]] if isinstance(x[k], bool) else x[k])
                            for k in CLAVES])
        for x in filas:
            feedback.pushInfo(tv("%s ↔ %s   IoU %.3f   diferencia de área %.2f %%")
                              % (x["referencia"], x["hidrorey"], x["iou"], x["dif_area"]))
        feedback.pushInfo(tv("IoU medio %.3f, códigos iguales %d de %d")
                          % (res["iou_medio"], res["iguales"], res["unidades"]))
        if res["invertida"]:
            feedback.pushWarning(tv("La referencia parece numerada al revés (de la naciente a la salida)."))
        return {"INFORME": ruta}
