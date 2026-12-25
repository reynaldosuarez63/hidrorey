"""Informe de control y LEEME en PDF tamaño carta, listos para imprimir."""
import html as h
import os
import re

from qgis.PyQt.QtCore import QMarginsF, QRectF, QSizeF, Qt
from qgis.PyQt.QtGui import (QAbstractTextDocumentLayout, QColor, QFont, QPageLayout, QPageSize,
                             QPainter, QPalette, QPdfWriter, QTextDocument)

from .nucleo import CREADOR
from .nucleo.idioma import tr
from .nucleo.informe import anexos, explicacion, listas, num, tabla_niveles

ESTILO = """body{font-family:Arial;font-size:9.5pt;color:#1a1a1a}
h1{font-size:15pt;color:#1a1a9c}h2{font-size:11.5pt;color:#1a1a9c}h3{font-size:10pt}
th{background-color:#e8eef1;text-align:left;font-size:8.5pt}td{font-size:8.5pt}
td.n,th.n{text-align:right}.bien{color:#1b6e3c}.mal{color:#b3261e;font-weight:bold}.gris{color:#5b6b73}"""
TABLA = '<table width="100%" cellspacing="0" cellpadding="3" border="0">'
PUNTOS_POR_PULGADA = 300


def _para_imprimir(m):
    """Filas alternas con fondo suave; la cabecera se repite si la tabla sigue en otra página."""
    filas = re.findall(r"<tr>.*?</tr>", m.group(1), flags=re.S)
    s = TABLA
    if filas and "<th" in filas[0]:
        s += "<thead>%s</thead>" % filas.pop(0)
    for i, f in enumerate(filas):
        s += f.replace("<tr>", '<tr bgcolor="#f4f7f8">', 1) if i % 2 else f
    return s + "</table>"


def pdf(ruta, cuerpo, titulo, pie):
    """Pasa HTML sencillo a PDF, con pie y número en cada página."""
    cuerpo = re.sub(r"<table>(.*?)</table>", _para_imprimir, cuerpo, flags=re.S)
    w = QPdfWriter(ruta)
    w.setTitle(titulo)
    w.setCreator("HidroRey")
    w.setResolution(PUNTOS_POR_PULGADA)
    w.setPageSize(QPageSize(QPageSize.PageSizeId.Letter))
    w.setPageMargins(QMarginsF(20, 14, 18, 10), QPageLayout.Unit.Millimeter)
    mm = PUNTOS_POR_PULGADA / 25.4
    ancho, alto = w.width(), w.height() - 9 * mm             # abajo queda sitio para el pie
    doc = QTextDocument()
    doc.documentLayout().setPaintDevice(w)
    doc.setDocumentMargin(0)
    doc.setDefaultFont(QFont("Arial", 9))
    doc.setDefaultStyleSheet(ESTILO)
    doc.setHtml("<body>%s</body>" % cuerpo)
    doc.setPageSize(QSizeF(ancho, alto))
    p = QPainter()
    if not p.begin(w):
        raise RuntimeError(tr("no se pudo escribir %s (¿está abierto?)") % ruta)
    try:
        n = doc.pageCount()
        for i in range(n):
            if i:
                w.newPage()
            p.save()
            p.translate(0, -i * alto)
            zona = QRectF(0, i * alto, ancho, alto)
            p.setClipRect(zona)
            c = QAbstractTextDocumentLayout.PaintContext()
            c.clip = zona
            c.palette.setColor(QPalette.ColorRole.Text, QColor("#1a1a1a"))
            doc.documentLayout().draw(p, c)
            p.restore()
            p.setFont(QFont("Arial", 8))
            p.setPen(QColor("#5b6b73"))
            linea = QRectF(0, alto + 3 * mm, ancho, 5 * mm)
            p.drawText(linea, Qt.AlignmentFlag.AlignLeft, pie)
            p.drawText(linea, Qt.AlignmentFlag.AlignRight, tr("Página %d de %d") % (i + 1, n))
    finally:
        p.end()


def _tabla(filas, cab=None):
    s = "<table>"
    if cab:
        s += "<tr>%s</tr>" % "".join("<th>%s</th>" % x for x in cab)
    return s + "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % x for x in f) for f in filas) + "</table>"


def _pie(r):
    return tr("HidroRey %s, creado por %s · Cuenca %s · %s") % (r["version"], CREADOR, r["codigo"], r["fecha"])


def informe(r):
    """El mismo informe.html, en PDF."""
    with open(r["informe"], encoding="utf-8") as f:
        t = f.read()
    ruta = os.path.splitext(r["informe"])[0] + ".pdf"
    pdf(ruta, t[t.index("<body>") + 6:t.index("</body>")], tr("Informe de control %s") % r["codigo"], _pie(r))
    return ruta


def leeme(r):
    """Constancia de la corrida y explicación de cada archivo."""
    e, rot, cod = h.escape, r["rotulo"], r["codigo"]
    niveles = list(r["capas"])
    nombre = re.sub(r"\bRio\b", "Río", rot.get("nombre", "").strip())
    hay = lambda *p: os.path.exists(os.path.join(r["carpeta"], *p))  # noqa: E731
    s = [tr("<h1>Constancia de resultados</h1>"),
         "<p>%s</p>" % "<br>".join(e(x) for x in (rot["universidad"], rot["carrera"]) if x),
         tr("<p>HidroRey dividió y codificó la cuenca <b>%s</b> hasta el nivel <b>%d</b>, con el método "
         "Pfafstetter.</p>") % (e(cod + (" (%s)" % nombre if nombre else "")), r["nivel_final"]),
         tr("<h2>Datos de la corrida</h2>")]
    fallas = [a for v in r["pruebas"].values() for a, bien, _ in v if not bien]
    datos = [(tr("Fecha"), e(r["fecha"])), (tr("Elaborado por"), e(rot["autor"])),
             (tr("Área de la cuenca"), num(r["area_km2"]) + " km²"),
             (tr("DEM usado"), tr("%s, celda de %s m") % (e(os.path.basename(r["dem"])), num(r["resolucion"], 0))),
             (tr("Relleno de depresiones"), e(r["motor"])),
             (tr("Sistema de coordenadas"), "WGS 84 / UTM, EPSG:%d" % r["epsg"]),
             (tr("Referencia"), e(rot["referencia"])),
             (tr("Control de calidad"), tr("Cumple todas las pruebas") if not fallas
              else tr("<span class=mal>No cumple: %s</span>") % e(", ".join(sorted({tr(a) for a in fallas})))),
             (tr("Carpeta"), e(os.path.normpath(r["carpeta"]))),
             (tr("Programa"), "HidroRey %s" % e(r["version"])), (tr("Creador de HidroRey"), e(CREADOR))]
    s.append(_tabla([("<b>%s</b>" % a, b) for a, b in datos if b]))
    s.append(tr("<h2>Cuencas generadas</h2>"))
    s += [tabla_niveles(r), explicacion(r), listas(r)]
    if r["avisos"]:
        s.append(tr("<h2>Avisos</h2><ul>%s</ul>") % "".join("<li>%s</li>" % e(a) for a in r["avisos"]))

    s.append(tr("<h2>Qué hay en la carpeta</h2>"))
    f = [("HidroRey_%s.qgz" % cod, tr("Proyecto de QGIS: abre todas las capas con sus colores")),
         ("HidroRey_%s.gpkg" % cod, tr("Todas las capas en un solo archivo")),
         ("HidroRey_%s.xlsx" % cod, tr("Tabla de Excel con códigos y áreas")),
         ("01_DEM", tr("Relieve en TIF: recortado a la cuenca y rellenado")),
         (tr("02_Hidrologia"), tr("Dirección y acumulación del agua, y código de cada celda, en TIF")),
         (tr("03_Exportar"), tr("Todas las cuencas juntas, un archivo por nivel; ríos y salidas. En Shapefile y KML"))]
    for n, codigos in r["separadas"].items():
        f.append((tr("04_Cuencas_por_separado/nivel_%d") % n,
                  tr("%d carpetas, una por cuenca: límite, ríos, DEM y mapa") % len(codigos)))
    f.append((tr("05_Control_calidad"), tr("Este control en PDF y HTML, y los datos usados")))
    for n in niveles:
        f.append((tr("06_Mapas/Mapa_%s_nivel_%d") % (cod, n), tr("Mapa general del nivel %d, en PDF y PNG") % n))
        unidas = tr("Cuencas_nivel_%d_con_sus_subcuencas_nivel_%d") % (n, n + 1)
        f.append((tr("06_Mapas/") + unidas,
                  tr("Un mapa por cada cuenca de nivel %d con sus subcuencas: unidos en un PDF, y "
                  "sueltos en PNG") % n))
    s.append(_tabla([("<b>%s</b>" % e(a), b) for a, b in f
                     if hay(*a.split("/")) or hay(*(a + ".pdf").split("/"))],
                    [tr("Archivo o carpeta"), tr("Qué es")]))

    s.append(tr("<h2>Qué es cada tipo de archivo</h2>"))
    s.append(_tabla([
        ("<b>.tif</b>", tr("Malla de celdas con un valor en cada una, como la altura. Se abre en QGIS, ArcGIS y "
                           "SAGA.")),
        ("<b>.shp</b>", tr("Dibujo de las cuencas con su tabla. Son varios archivos con el mismo nombre (.shp, "
                           ".dbf, .shx, .prj, .cpg): se copian siempre juntos.")),
        ("<b>.gpkg</b>", tr("Lo mismo que el Shapefile, con todas las capas en un solo archivo.")),
        ("<b>.kml</b>", tr("Para ver las cuencas en Google Earth.")),
        ("<b>.qgz</b>", tr("Proyecto de QGIS. Guarda colores y mapas, no los datos: no lo saque de su carpeta.")),
        ("<b>.xlsx</b>", tr("Tabla de Excel."))], [tr("Tipo"), tr("Para qué sirve")]))
    s.append(tr("<h2>Cómo se numera</h2><p>Desde la desembocadura hacia la naciente. Los cuatro afluentes "
             "mayores llevan 2, 4, 6 y 8; las intercuencas, 1, 3, 5 y 7; la cabecera, 9.</p>"
                "<p class=gris>Los códigos de los niveles generados son una propuesta técnica, no una "
                "codificación oficial.</p>"))
    s.append(anexos(r))
    ruta = os.path.join(r["carpeta"], tr("LEEME.pdf"))
    pdf(ruta, "".join(s), tr("Constancia HidroRey %s") % cod, _pie(r))
    return ruta
