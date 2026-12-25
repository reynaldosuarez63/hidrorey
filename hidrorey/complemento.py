import os

from qgis.core import QgsApplication, QgsSettings
from qgis.PyQt.QtCore import QTimer, QUrl
from qgis.PyQt.QtGui import QDesktopServices, QIcon
from qgis.PyQt.QtWidgets import QMenu, QMessageBox

try:
    from qgis.PyQt.QtGui import QAction          # Qt 6
except ImportError:
    from qgis.PyQt.QtWidgets import QAction      # Qt 5

from . import compat
from .compat import tv
from .proveedor import Proveedor

CARPETA = os.path.dirname(__file__)
MENU = "&HidroRey"


class HidroRey:
    def __init__(self, iface):
        self.iface = iface
        self.proveedor = None
        self.acciones = []

    def initProcessing(self):
        self.proveedor = Proveedor()
        QgsApplication.processingRegistry().addProvider(self.proveedor)

    def initGui(self):
        self.initProcessing()
        self.crear_menu()

    def crear_menu(self):
        icono = QIcon(os.path.join(CARPETA, "icono.svg"))
        for texto, funcion, barra in (
                (tv("Subdividir y codificar cuencas…"), lambda: self.abrir("subdividir"), True),
                (tv("Comparar con una referencia…"), lambda: self.abrir("comparar"), False),
                (tv("Manual"), self.manual, False)):
            a = QAction(icono, texto, self.iface.mainWindow())
            a.triggered.connect(lambda _=False, f=funcion: f())
            self.iface.addPluginToMenu(MENU, a)
            if barra:
                a.setToolTip("HidroRey: " + texto)
                self.iface.addToolBarIcon(a)
            self.acciones.append((a, barra))
        menu = QMenu("Idioma / Language", self.iface.mainWindow())
        for codigo, texto in (("es", "Español"), ("en", "English")):
            a = menu.addAction(texto)
            a.setCheckable(True)
            a.setChecked(codigo == compat.idioma_ventana())
            a.triggered.connect(lambda _=False, c=codigo: QTimer.singleShot(0, lambda: self.poner_idioma(c)))
        self.menu_idioma = menu
        self.iface.addPluginToMenu(MENU, menu.menuAction())
        self.acciones.append((menu.menuAction(), False))

    def poner_idioma(self, codigo):
        """Cambia el idioma de la ventana y el que se propone para los resultados."""
        ajustes = QgsSettings()
        ajustes.setValue(compat.CLAVE_IDIOMA, codigo)
        ajustes.setValue("hidrorey/IDIOMA", codigo)
        self.quitar_menu()
        self.crear_menu()
        self.proveedor.refreshAlgorithms()

    def quitar_menu(self):
        for a, barra in self.acciones:
            self.iface.removePluginMenu(MENU, a)
            if barra:
                self.iface.removeToolBarIcon(a)
        self.acciones = []

    def unload(self):
        self.quitar_menu()
        if self.proveedor:
            QgsApplication.processingRegistry().removeProvider(self.proveedor)

    def abrir(self, nombre):
        try:
            import processing
            processing.execAlgorithmDialog("hidrorey:" + nombre, {})
        except ImportError:
            QMessageBox.warning(self.iface.mainWindow(), "HidroRey",
                                tv("Active el complemento «Processing» (Procesos) de QGIS."))

    def manual(self):
        QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.join(CARPETA, tv("manual.html"))))
