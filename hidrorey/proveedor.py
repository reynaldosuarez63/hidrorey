import os

from qgis.core import QgsProcessingProvider
from qgis.PyQt.QtGui import QIcon

from .alg_comparar import Comparar
from .alg_subdividir import Subdividir


class Proveedor(QgsProcessingProvider):
    def id(self):
        return "hidrorey"

    def name(self):
        return "HidroRey"

    def icon(self):
        return QIcon(os.path.join(os.path.dirname(__file__), "icono.svg"))

    def loadAlgorithms(self):
        self.addAlgorithm(Subdividir())
        self.addAlgorithm(Comparar())
