import os
import traceback

from osgeo import ogr
from qgis.core import (Qgis, QgsProcessing, QgsProcessingAlgorithm,
                       QgsProcessingException,
                       QgsProcessingOutputFile, QgsProcessingParameterBoolean,
                       QgsProcessingParameterDefinition, QgsProcessingParameterEnum,
                       QgsProcessingParameterFeatureSource, QgsProcessingParameterField,
                       QgsProcessingParameterFile, QgsProcessingParameterFolderDestination,
                       QgsProcessingParameterNumber, QgsProcessingParameterPoint,
                       QgsProcessingParameterRasterLayer, QgsProcessingParameterString,
                       QgsSettings)
from qgis.PyQt.QtGui import QIcon

from . import compat
from .compat import tv
from .nucleo import CREADOR, Cancelado, ErrorHidroRey, dem, idioma, proceso, saga
from .nucleo.idioma import ambos, tr

CLAVE_SAGA = "hidrorey/carpeta_saga"
IMAGENES = os.path.join(os.path.dirname(__file__), "imagenes")
# Datos del mapa: parámetro, texto en la ventana y valor de fábrica. Todos se cambian en
# la ventana y quedan guardados para la próxima corrida.
TITULO = "MAPA DE UNIDADES HIDROGRÁFICAS"
ROTULO = (
    ("TITULO", "Mapa: título", TITULO),
    ("UNIVERSIDAD", "Mapa: universidad o institución", ""),
    ("CARRERA", "Mapa: carrera, maestría o área", ""),
    ("AUTOR", "Mapa: elaborado por", ""),
    ("REFERENCIA", "Mapa: referencia", ""))
LOGOS = (
    ("LOGO_1", "Mapa: logo izquierdo (PNG, JPG o SVG; vacío: sin logo)", "logo_1.png"),
    ("LOGO_2", "Mapa: logo derecho (PNG, JPG o SVG; vacío: sin logo)", "logo_2.png"))
MAX_CUENCAS = 30


class Subdividir(QgsProcessingAlgorithm):
    CUENCAS, CAMPO, CODIGO, DEM, NIVEL, SALIDA = "CUENCAS", "CAMPO", "CODIGO", "DEM", "NIVEL", "SALIDA"
    LIMITE, AREA_MIN, RES, MOTOR, SAGA = "LIMITE", "AREA_MIN", "RESOLUCION", "MOTOR", "CARPETA_SAGA"
    RIOS, QUEMADO, ENTRADA, MAPAS, GPKG = "RIOS", "QUEMADO", "ENTRADA", "MAPAS", "GPKG"
    INFORME, SEPARADO, NOMBRE = "INFORME", "POR_SEPARADO", "NOMBRE_CUENCA"
    IDIOMA = "IDIOMA"

    def createInstance(self):
        return Subdividir()

    def name(self):
        return "subdividir"

    def displayName(self):
        return tv("Subdividir y codificar cuencas")

    def icon(self):
        return QIcon(os.path.join(os.path.dirname(__file__), "icono.svg"))

    def shortHelpString(self):
        return (
            tv("Divide una cuenca en sus nueve unidades Pfafstetter y repite el proceso hasta el nivel "
               "que usted elija (6, 7, 8, 9, 10…).\n\n"
               "Código de la cuenca: por ejemplo 46448. Si lo deja vacío, se usan los objetos "
               "seleccionados en la capa.\n\n"
               "DEM: su modelo de elevación. Si lo deja vacío, se descarga Copernicus GLO-30 "
               "(30 m, gratuito).\n\n"
               "Nivel final: cuanto más alto, más pequeñas son las unidades. Las que ya no tienen 4 "
               "afluentes del área mínima se quedan en su nivel y el informe dice cuántas son.\n\n"
               "Datos del mapa: título, cuenca, universidad, carrera, autor, referencia y los dos logos. "
               "Cámbielos por los suyos; quedan guardados para la próxima vez.\n\n"
               "Área mínima de un afluente: con 0 se usan 500 celdas del DEM (0,45 km² a 30 m).\n\n"
               "Carpeta de SAGA: solo si HidroRey no la encuentra solo. Es la carpeta que contiene "
               "saga_cmd.exe. Sin SAGA se usa un motor interno, más lento.\n\n"
               "Punto de entrada: solo si la cuenca de partida es una intercuenca (código impar "
               "distinto de 9): marque por dónde entra el río principal.") + "\n\nHidroRey %s · %s" % (
                proceso.VERSION, CREADOR))

    def initAlgorithm(self, config=None):
        P = QgsProcessingParameterNumber
        ent = getattr(P, "Integer", None)
        dob = getattr(P, "Double", None)
        if ent is None:
            ent, dob = Qgis.ProcessingNumberParameterType.Integer, Qgis.ProcessingNumberParameterType.Double
        self.addParameter(QgsProcessingParameterFeatureSource(
            self.CUENCAS, tv("Capa con la cuenca de partida"), [QgsProcessing.TypeVectorPolygon]))
        self.addParameter(QgsProcessingParameterField(
            self.CAMPO, tv("Campo con el código Pfafstetter"), "NIVEL_5", self.CUENCAS))
        self.addParameter(QgsProcessingParameterString(
            self.CODIGO, tv("Código de la cuenca (vacío: usar la selección)"), "", optional=True))
        self.addParameter(P(self.NIVEL, tv("Nivel final"), ent, 7, False, 2, proceso.NIVEL_MAX))
        self.addParameter(QgsProcessingParameterRasterLayer(
            self.DEM, tv("DEM (vacío: descargar Copernicus GLO-30)"), optional=True))
        self.addParameter(QgsProcessingParameterBoolean(self.MAPAS, tv("Crear los mapas en PDF y PNG"), True))
        self.addParameter(QgsProcessingParameterBoolean(
            self.SEPARADO, tv("Guardar además cada cuenca por separado (Shapefile, KML, DEM y mapa)"), True))
        aj = QgsSettings()
        guardado = aj.value("hidrorey/" + self.IDIOMA, "") or compat.idioma_ventana()
        self.addParameter(QgsProcessingParameterEnum(
            self.IDIOMA, tv("Idioma de los resultados"), ["Español", "English"],
            defaultValue=1 if guardado == "en" else 0))
        self.addParameter(QgsProcessingParameterString(
            self.NOMBRE, tv("Mapa: nombre de la cuenca o río (vacío: el de la capa)"), "", optional=True))
        for clave, texto, fabrica in ROTULO:
            guardado = aj.value("hidrorey/" + clave, tv(fabrica))
            self.addParameter(QgsProcessingParameterString(clave, tv(texto), guardado or "", optional=True))
        for clave, texto, archivo in LOGOS:
            self.addParameter(QgsProcessingParameterFile(
                clave, tv(texto), defaultValue=self._logo(aj, clave, archivo), optional=True,
                fileFilter=tv("Imágenes (*.png *.jpg *.jpeg *.svg)")))
        self.addParameter(QgsProcessingParameterFolderDestination(self.SALIDA, tv("Carpeta de salida")))
        avanzados = [
            QgsProcessingParameterEnum(self.LIMITE, tv("Límite de la cuenca de partida"),
                                       [tv("Respetar el polígono de partida (oficial)"),
                                        tv("Calcularlo con el DEM")], defaultValue=0),
            P(self.AREA_MIN, tv("Área mínima de un afluente, en km² (0: automática)"), dob, 0, False, 0),
            P(self.RES, tv("Tamaño de celda, en metros (0: el del DEM)"), dob, 0, False, 0),
            QgsProcessingParameterEnum(self.MOTOR, tv("Relleno de depresiones"),
                                       [tv("Automático (SAGA si está instalado)"), "SAGA",
                                        tv("Motor interno")], defaultValue=0),
            QgsProcessingParameterFile(self.SAGA, tv("Carpeta de SAGA"),
                                       QgsProcessingParameterFile.Folder, optional=True),
            QgsProcessingParameterFeatureSource(self.RIOS, tv("Ríos para quemar en el DEM"),
                                                [QgsProcessing.TypeVectorLine], optional=True),
            P(self.QUEMADO, tv("Profundidad del quemado, en metros"), dob, 20, False, 0),
            QgsProcessingParameterPoint(self.ENTRADA, tv("Punto de entrada del río principal"),
                                        optional=True)]
        avanzado = getattr(QgsProcessingParameterDefinition, "FlagAdvanced", None)
        if avanzado is None:
            avanzado = Qgis.ProcessingParameterFlag.Advanced
        for p in avanzados:
            p.setFlags(p.flags() | avanzado)
            self.addParameter(p)
        self.addOutput(QgsProcessingOutputFile(self.GPKG, tv("GeoPackage de resultados")))
        self.addOutput(QgsProcessingOutputFile(self.INFORME, tv("Informe de control")))

    def processAlgorithm(self, parameters, context, feedback):
        self.resultados = []
        idioma.fijar(idioma.IDIOMAS[self.parameterAsEnum(parameters, self.IDIOMA, context)])
        fuente = compat.fuente(self, parameters, self.CUENCAS, context)
        if fuente is None:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.CUENCAS))
        campo = compat.campo(self, parameters, self.CAMPO, context)
        codigo = (self.parameterAsString(parameters, self.CODIGO, context) or "").strip()
        cuencas = self._cuencas(fuente, campo, codigo, parameters, context)

        ruta_dem = ""
        capa = self.parameterAsRasterLayer(parameters, self.DEM, context)
        if capa is not None:
            if capa.providerType() != "gdal":
                raise QgsProcessingException(tr("El DEM debe ser un archivo ráster, no un servicio web."))
            ruta_dem = capa.source()
        ajustes = QgsSettings()
        ajustes.setValue("hidrorey/" + self.IDIOMA, idioma.actual())
        carpeta_saga = self.parameterAsString(parameters, self.SAGA, context) or ""
        if not carpeta_saga:
            carpeta_saga = self._saga_guardada(ajustes)
        rios = None
        f_rios = compat.fuente(self, parameters, self.RIOS, context)
        if f_rios is not None:
            s = dem.srs_wkt(f_rios.sourceCrs().toWkt())
            rios = [(ogr.CreateGeometryFromWkb(bytes(f.geometry().asWkb())), s)
                    for f in f_rios.getFeatures() if f.hasGeometry()]
        entrada = None
        if parameters.get(self.ENTRADA):
            crs = self.parameterAsPointCrs(parameters, self.ENTRADA, context)
            pt = self.parameterAsPoint(parameters, self.ENTRADA, context)
            g = ogr.Geometry(ogr.wkbPoint)
            g.AddPoint_2D(pt.x(), pt.y())
            entrada = (g, dem.srs_wkt((crs if crs.isValid() else fuente.sourceCrs()).toWkt()))
        salida = self.parameterAsString(parameters, self.SALIDA, context)
        os.makedirs(salida, exist_ok=True)
        self.con_mapas = self.parameterAsBool(parameters, self.MAPAS, context)
        self.rotulo = self._rotulo(parameters, context, feedback, ajustes)
        nombre_mapa = (self.parameterAsString(parameters, self.NOMBRE, context) or "").strip()
        if nombre_mapa and len(cuencas) > 1:
            feedback.pushWarning(tr("Hay varias cuencas: cada mapa lleva el nombre de la capa, no «%s».")
                                 % nombre_mapa)
            nombre_mapa = ""
        campos = fuente.fields()
        i_nom = next((i for i in range(campos.count())
                      if campos.at(i).name().lower().startswith(("nombre", "nomb_"))), -1)
        nombres = {str(f.attributes()[campos.lookupField(campo)]): str(f.attributes()[i_nom] or "")
                   for f in fuente.getFeatures()} if i_nom >= 0 else {}
        srs = dem.srs_wkt(fuente.sourceCrs().toWkt())
        idx = fuente.fields().lookupField(campo)
        vecinas = [(str(f.attributes()[idx]), ogr.CreateGeometryFromWkb(bytes(f.geometry().asWkb())))
                   for f in fuente.getFeatures() if f.hasGeometry()] if self.con_mapas else ()

        for i, (cod, geom) in enumerate(cuencas):
            feedback.pushInfo(tr("\nCuenca %s (%d de %d)") % (cod, i + 1, len(cuencas)))

            def avisar(pct, texto, i=i):
                if pct is not None:
                    feedback.setProgress((i + pct / 100.0) * 100.0 / len(cuencas))
                if texto.startswith(ambos("AVISO: ")):
                    feedback.pushWarning(texto)
                else:
                    feedback.pushInfo(texto)
            p = proceso.Parametros(
                codigo=cod, nivel_final=self.parameterAsInt(parameters, self.NIVEL, context),
                dem=ruta_dem,
                limite=("oficial", "dem")[self.parameterAsEnum(parameters, self.LIMITE, context)],
                area_min_km2=self.parameterAsDouble(parameters, self.AREA_MIN, context),
                resolucion=self.parameterAsDouble(parameters, self.RES, context),
                motor=("auto", "saga", "python")[self.parameterAsEnum(parameters, self.MOTOR, context)],
                saga=carpeta_saga,
                por_separado=self.parameterAsBool(parameters, self.SEPARADO, context),
                quemado_m=self.parameterAsDouble(parameters, self.QUEMADO, context))
            try:
                r = proceso.ejecutar(ogr.CreateGeometryFromWkb(geom), srs, p, salida, rios, entrada,
                                     avisar, feedback.isCanceled, vecinas)
                r["rotulo"] = dict(self.rotulo, nombre=nombre_mapa or nombres.get(cod, ""))
            except Cancelado:
                raise QgsProcessingException(tr("Proceso cancelado por el usuario."))
            except (ErrorHidroRey, RuntimeError, OSError) as e:
                if not isinstance(e, ErrorHidroRey):       # imprevisto: el detalle ayuda a corregirlo
                    feedback.pushInfo(traceback.format_exc())
                if len(cuencas) == 1:
                    raise QgsProcessingException(str(e))
                feedback.reportError(tr("Cuenca %s: %s") % (cod, e))
                continue
            self.resultados.append(r)
            for n, d in r["niveles"].items():
                feedback.pushInfo(tr("  Nivel %d: %d unidades; %.1f %% del área alcanzó este nivel; "
                                  "%d por revisar") % (n, d["unidades"], d["cobertura"], d["revisar"]))
                if d["cobertura"] < 90:
                    feedback.pushWarning(
                        tr("  En el nivel %d, el %.0f %% del área se quedó en un nivel anterior: ese es "
                           "el límite práctico de este DEM.") % (n, 100 - d["cobertura"]))
        if not self.resultados:
            raise QgsProcessingException(tr("Ninguna cuenca se pudo dividir; revise los mensajes."))
        if carpeta_saga:
            ajustes.setValue(CLAVE_SAGA, carpeta_saga)
        ult = self.resultados[-1]
        return {self.SALIDA: salida, self.GPKG: ult["gpkg"], self.INFORME: ult["informe"]}

    def _cuencas(self, fuente, campo, codigo, parameters, context):
        idx = fuente.fields().lookupField(campo)

        def texto(f):
            v = f.attributes()[idx]
            if isinstance(v, float) and v == int(v):
                v = int(v)
            return str(v).strip()
        partes = {}
        capa = self.parameterAsVectorLayer(parameters, self.CUENCAS, context)
        if codigo:
            objetos = [f for f in fuente.getFeatures() if texto(f) == codigo]
            if not objetos:
                raise QgsProcessingException(tr("No hay ninguna cuenca con el código %s en el campo %s.")
                                             % (codigo, campo))
        elif capa is not None and capa.selectedFeatureCount():
            objetos = list(capa.selectedFeatures())
        else:
            objetos = list(fuente.getFeatures())
            if len(objetos) > 1:
                raise QgsProcessingException(tr("Escriba el código de la cuenca o selecciónela en el mapa."))
        for f in objetos:
            if f.hasGeometry():
                g = f.geometry()
                previa = partes.get(texto(f))
                partes[texto(f)] = g if previa is None else previa.combine(g)
        if not partes:
            raise QgsProcessingException(tr("La cuenca elegida no tiene geometría."))
        if len(partes) > MAX_CUENCAS:
            raise QgsProcessingException(tr("Hay %d cuencas seleccionadas; el máximo por corrida es %d.")
                                         % (len(partes), MAX_CUENCAS))
        return [(c, bytes(g.asWkb())) for c, g in partes.items()]

    @staticmethod
    def _logo(ajustes, clave, archivo):
        """Logo de la última corrida; el de fábrica si nunca se eligió o ya no existe."""
        guardado = ajustes.value("hidrorey/" + clave, None)
        if guardado == "ninguno":
            return None
        return guardado if guardado and os.path.isfile(guardado) else os.path.join(IMAGENES, archivo)

    def _rotulo(self, parameters, context, feedback, ajustes):
        """Datos del panel derecho del mapa; los recuerda para la próxima corrida."""
        def vacio(clave):
            # QGIS cambia un campo vacío por el valor de fábrica; aquí vacío es «no lo ponga».
            return clave in parameters and parameters[clave] in (None, "")
        rot = {}
        for clave, _, _ in ROTULO:
            rot[clave.lower()] = "" if vacio(clave) else \
                (self.parameterAsString(parameters, clave, context) or "").strip()
            ajustes.setValue("hidrorey/" + clave, rot[clave.lower()])
        if rot["titulo"] in ambos(TITULO):
            rot["titulo"] = tr(TITULO)
        rot["logos"] = []
        for clave, _, archivo in LOGOS:
            ruta = "" if vacio(clave) else (self.parameterAsFile(parameters, clave, context) or "").strip()
            if ruta and not os.path.isfile(ruta):
                feedback.pushWarning(tr("No se encontró el logo %s: el mapa sale sin él.") % ruta)
                ruta = ""
            rot["logos"].append(ruta)
            if ruta == os.path.join(IMAGENES, archivo):
                ajustes.remove("hidrorey/" + clave)       # el de fábrica cambia de carpeta con el perfil
            else:
                ajustes.setValue("hidrorey/" + clave, ruta or "ninguno")
        return rot

    @staticmethod
    def _saga_guardada(ajustes):
        """Última carpeta usada, o la configurada en el proveedor SAGA NextGen."""
        for clave in (CLAVE_SAGA, "Processing/Configuration/SAGANG_FOLDER",
                      "Processing/Configuration/SAGA_NG_FOLDER",
                      "Processing/Configuration/SAGA_FOLDER"):
            c = ajustes.value(clave, "") or ""
            if c and os.path.isfile(os.path.join(c, saga.EJECUTABLE)):
                return c
        return ""

    def postProcessAlgorithm(self, context, feedback):
        # Corre en el hilo principal: aquí sí se pueden crear capas del proyecto y mapas.
        from . import mapas
        if self.con_mapas:
            feedback.pushInfo(tr("Dibujando los mapas. QGIS puede no responder unos minutos: no lo cierre. Cuando "
                                 "acabe del todo saldrá FINALIZADO."))
        completo = True
        for r in self.resultados:
            try:
                mapas.entregar(r, self.con_mapas, feedback)
            except Exception as e:  # los datos ya están guardados; no se pierden por un mapa
                completo = False
                feedback.reportError(tr("Los datos están completos, pero falló la creación de mapas: %s") % e)
        if completo and self.resultados:
            carpetas = "\n".join(os.path.normpath(r["carpeta"]) for r in self.resultados)
            feedback.pushInfo("\n========== %s ==========\n%s" % (tr("FINALIZADO"), carpetas))
            compat.avisar_fin(carpetas, os.path.dirname(self.resultados[-1]["carpeta"])
                              if len(self.resultados) > 1 else self.resultados[-1]["carpeta"])
        return {}
