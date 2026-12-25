"""Diferencias entre QGIS 3 y QGIS 4 que usan las dos herramientas."""
from qgis.core import Qgis, QgsApplication, QgsFeatureRequest, QgsSettings

from qgis.PyQt.QtCore import Qt, QUrl
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtWidgets import QApplication, QMessageBox
from qgis.utils import iface

from .nucleo.idioma import IDIOMAS, tr

CLAVE_IDIOMA = "hidrorey/IDIOMA_VENTANA"


def idioma_elegido():
    """El que se eligió en el menú de HidroRey; vacío si nunca se eligió."""
    guardado = QgsSettings().value(CLAVE_IDIOMA, "")
    return guardado if guardado in IDIOMAS else ""


def idioma_ventana():
    """El elegido en el menú o, si no hay, el de QGIS."""
    return idioma_elegido() or ("es" if QgsApplication.locale().startswith("es") else "en")


def tv(texto):
    """Texto de la ventana, en su idioma."""
    return tr(texto, idioma_ventana())


def campo(alg, parameters, clave, context):
    """Nombre del campo elegido."""
    leer = getattr(alg, "parameterAsStrings", None) or alg.parameterAsFields
    return leer(parameters, clave, context)[0]


def fuente(alg, parameters, clave, context):
    """Capa de entrada, sin detenerse por polígonos con pequeños errores.

    La capa oficial de nivel 5 los trae; el motor los repara.
    """
    f = alg.parameterAsSource(parameters, clave, context)
    if f is not None:
        sin_control = getattr(QgsFeatureRequest, "GeometryNoCheck", None)
        if sin_control is None:
            sin_control = Qgis.InvalidGeometryCheck.NoCheck
        f.setInvalidGeometryCheck(sin_control)
    return f


def avisar_fin(texto, carpeta):
    """Ventana de FINALIZADO, que no detiene a QGIS; solo si hay un QGIS abierto."""
    if iface is None:
        return
    v = QMessageBox(QApplication.activeWindow() or iface.mainWindow())
    v.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    v.setIcon(QMessageBox.Icon.Information)
    v.setWindowTitle("HidroRey")
    v.setText("<h2>%s</h2>" % tr("FINALIZADO"))
    v.setInformativeText(tr("HidroRey terminó: los datos, los mapas y los informes están en esta carpeta.") +
                         "\n\n" + texto)
    v.addButton(tr("Cerrar"), QMessageBox.ButtonRole.RejectRole)
    abrir = v.addButton(tr("Abrir la carpeta"), QMessageBox.ButtonRole.AcceptRole)
    abrir.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(carpeta)))
    v.setModal(False)
    v.show()
