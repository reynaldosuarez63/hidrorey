"""Informe HTML y tablas de Excel."""
import html as h
import os

from osgeo import ogr

from . import CREADOR, idioma, pfafstetter, vector
from .idioma import tr

ESTILO = """body{font:15px/1.5 'Segoe UI',Arial,sans-serif;color:#1c2b33;max-width:1000px;margin:32px auto;padding:0 20px}
h1{font-size:26px;margin-bottom:0}h2{font-size:19px;margin-top:34px;border-bottom:1px solid #cfd8dc;padding-bottom:4px}
table{border-collapse:collapse;width:100%;margin:12px 0}th,td{padding:6px 10px;border-bottom:1px solid #e3e8ea;text-align:left;vertical-align:top}
th{background:#eef3f5}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}.bien{color:#1b6e3c}.mal{color:#b3261e;font-weight:600}
.nota{background:#fff6e0;border:1px solid #f0d999;padding:10px 14px}.gris{color:#5b6b73}"""
MAX_FILAS = 100


def num(x, d=1):
    """Número con coma decimal y punto de miles; al revés en inglés."""
    if idioma.actual() == "en":
        return ("{:,.%df}" % d).format(x)
    return ("{:,.%df}" % d).format(x).replace(",", " ").replace(".", ",").replace(" ", ".")


def excel(ruta, campos, tablas, campos_d, filas_d):
    if os.path.exists(ruta):
        os.remove(ruta)
    drv = ogr.GetDriverByName("XLSX")
    if drv is None:                       # GDAL sin soporte de Excel: CSV por nivel
        for nivel, filas in tablas.items():
            ds = ogr.GetDriverByName("CSV").CreateDataSource(ruta[:-5] + tr("_nivel_%d.csv") % nivel)
            vector.escribir_capa(ds, tr("nivel_%d") % nivel, None, ogr.wkbNone, campos,
                                 [(None, f) for f in filas], ["SEPARATOR=SEMICOLON"])
        return
    ds = drv.CreateDataSource(ruta)
    for nivel, filas in tablas.items():
        red = [(None, [round(v, 3) if isinstance(v, float) else v for v in f]) for f in filas]
        vector.escribir_capa(ds, tr("Nivel %d") % nivel, None, ogr.wkbNone, campos, red)
    vector.escribir_capa(ds, tr("Decisiones"), None, ogr.wkbNone, campos_d,
                         [(None, [round(v, 3) if isinstance(v, float) else v for v in f])
                          for f in filas_d])
    ds = None


def _tabla(cab, filas, numericas=()):
    s = ["<table><tr>"]
    s += ["<th%s>%s</th>" % (" class=n" if i in numericas else "", h.escape(c))
          for i, c in enumerate(cab)]
    s.append("</tr>")
    for f in filas:
        s.append("<tr>" + "".join("<td%s>%s</td>" % (" class=n" if i in numericas else "", v)
                                  for i, v in enumerate(f)) + "</tr>")
    s.append("</table>")
    return "".join(s)


def _pagina(ruta, titulo, partes):
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("<!DOCTYPE html><html lang=%s><meta charset=utf-8><title>%s</title><style>%s</style>"
                "<body><h1>%s</h1>%s</body></html>" % (idioma.actual(), h.escape(titulo), ESTILO,
                                                       h.escape(titulo), "\n".join(partes)))


# Aviso: (por qué, qué hacer)
QUE_HACER = {
    pfafstetter.IGUALES: (
        "Al dividirla, su 4.º y su 5.º afluente miden casi lo mismo (menos de 5 % de diferencia).",
        "Con otro DEM podría elegirse el otro afluente, y cambiarían los códigos de sus subcuencas. "
        "Compárela con otro DEM o con un mapa de ríos."),
    pfafstetter.MISMO_PUNTO: (
        "Al dividirla, dos afluentes grandes llegan al mismo punto del río y se tomó el mayor.",
        "Mire en el mapa si los dos ríos se juntan ahí o uno llega un poco antes."),
    pfafstetter.PEQUENA: (
        "Es muy pequeña para el DEM: tiene menos de 100 celdas.",
        "Su límite es poco preciso. Compruébelo con una imagen satelital o un DEM más detallado.")}
QUE_COMPRUEBA = {
    "Códigos únicos y bien formados": "Que ningún código se repita y que todos empiecen con el de la cuenca",
    "Nueve hijas por cada unidad dividida": "Que cada cuenca dividida tenga sus 9 subcuencas, del 1 al 9",
    "Cada unidad desagua en la que indica su código": "Que el agua pase de una cuenca a otra en el orden "
                                                      "de la numeración",
    "Polígonos válidos": "Que los dibujos no tengan errores de geometría",
    "La suma de áreas es la de la cuenca de partida": "Que no falte ni sobre área",
    "Sin solapes": "Que ninguna cuenca tape a otra", "Sin huecos": "Que no queden espacios sin cuenca",
    "Sin huecos ni solapes": "Que ninguna cuenca tape a otra ni queden espacios vacíos"}
MAX_CODIGOS = 200
PALABRAS = (
    ("Celda", "Cuadrito del DEM. Con una celda de 30 m, cada cuadrito mide 30 × 30 metros en el terreno."),
    ("Área mínima", "Tamaño desde el que un río lateral cuenta como afluente."),
    ("Relleno de depresiones", "Quitar los hoyos falsos del DEM, para que el agua calculada no quede atrapada."),
    ("Salida de la cuenca", "Punto más bajo, por donde el agua deja la cuenca. En el mapa es un triángulo."),
    ("Tono fuerte y tono claro", "En el mapa, el tono fuerte es un afluente o cuenca (número par) y el tono "
                                 "claro es una intercuenca (número impar). El color indica de qué cuenca "
                                 "del nivel anterior viene."),
    ("Escala 1:500.000", "Un centímetro del mapa son 500.000 centímetros del terreno, es decir, 5 km. "
                         "Con otro número se lee igual."),
    ("Datum WGS-84", "Modelo de la Tierra que usa el GPS. Las coordenadas del mapa parten de él."),
    ("UTM y EPSG", "UTM es el sistema de coordenadas en metros. EPSG es el número con el que QGIS lo reconoce."),
    ("KML, Shapefile, GeoPackage, TIF", "Tipos de archivo. La constancia (LEEME.pdf) dice para qué sirve cada uno."))
COLUMNAS = (
    ("codigo", "Código Pfafstetter de la cuenca."),
    ("codigo_madre (cod_madre)", "Código de la cuenca de la que salió, un nivel antes."),
    ("nivel", "Nivel de la cuenca: cuántas cifras tiene su código."),
    ("tipo", "Afluente, intercuenca o cabecera. El Anexo 5 explica cada palabra."),
    ("area_km2", "Área de la cuenca, en kilómetros cuadrados."),
    ("perimetro_km (perim_km)", "Largo de su borde, en kilómetros."),
    ("aporte_km2", "Área total que desagua por su salida: la suya más la de todas las de arriba."),
    ("cota_salida (cota_sal)", "Altura del terreno en su salida, en metros sobre el nivel del mar."),
    ("drena_a", "Código de la cuenca que recibe su agua. Vacío: el agua deja la cuenca de partida."),
    ("nombre", "Vacío, para que usted escriba el nombre del río."),
    ("estado_revision (estado)", "Bien, por revisar o no se dividió. Lo explica el Anexo 1."),
    ("motivo", "Por qué no se dividió o por qué conviene revisarla. Lo explican los Anexos 2 y 3."),
    ("longitud_km (long_km)", "Solo en la capa de ríos: largo del río dentro de la cuenca, en kilómetros."))


def _cuantas(n, una, varias):
    return "%s %s" % (num(n, 0), una if n == 1 else varias)


def tabla_niveles(r):
    return _tabla([tr("Nivel"), tr("Cuencas en el mapa"), tr("Son de ese nivel"), tr("No se dividieron"),
                   tr("Área que alcanzó el nivel"), tr("Por revisar")],
                  [[n, d["unidades"], d["del_nivel"], d["no_divididas"], num(d["cobertura"]) + " %",
                    d["revisar"]] for n, d in r["niveles"].items()], (0, 1, 2, 3, 4, 5))


def explicacion(r):
    """Qué significan los números de tabla_niveles, con los de esta corrida."""
    cuenta, area, antes = [], [], 1
    for n, d in r["niveles"].items():
        quietas, divididas = d["no_divididas"], d["del_nivel"] // 9
        if n == min(r["niveles"]):
            frase = tr("la cuenca %s se dividió en 9") % r["codigo"]
        elif not quietas:
            frase = tr("las %d del nivel %d se dividieron en 9 cada una (%d × 9 = %d)") % (
                antes, n - 1, antes, d["unidades"])
        else:
            frase = "%s en 9 (%d × 9 = %d) y %s: %d + %d = %d" % (
                _cuantas(divididas, tr("cuenca se dividió"), tr("cuencas se dividieron")), divididas,
                d["del_nivel"], _cuantas(quietas, tr("no se dividió"), tr("no se dividieron")),
                d["del_nivel"], quietas, d["unidades"])
        cuenta.append(tr("<li><b>Nivel %d: %d.</b> %s.</li>") % (n, d["unidades"], _mayuscula(frase)))
        antes = d["unidades"]
        if quietas:
            falta = 100 - d["cobertura"]
            area.append(tr("en el nivel %d, el %s %% del área se pudo dividir; el %s restante es de %s") % (
                n, num(d["cobertura"]), num(falta) + " %" if falta >= 0.05 else tr("pequeño resto"),
                _cuantas(quietas, tr("cuenca que se quedó"), tr("cuencas que se quedaron"))
                + tr(" en un nivel anterior")))
    s = [tr("<h3>Qué significan estos números</h3>"),
         tr("<p><b>Cuencas en el mapa:</b> todas las que se ven en ese nivel.</p><ul>%s</ul>") % "".join(cuenta),
         tr("<p><b>Área que alcanzó el nivel:</b> %s.</p>") % (
             "; ".join(area) if area else tr("100 % quiere decir que toda la cuenca se dividió hasta ese nivel")),
         tr("<p><b>No se dividieron:</b> cuencas a las que les faltan afluentes. El método necesita 4 "
         "afluentes de %s km² o más. Si no los hay, la cuenca se queda entera y conserva su código más "
            "corto. No es un error.</p>") % num(r["area_min_km2"], 2),
         tr("<p><b>Por revisar:</b> cuencas bien calculadas, pero con un aviso. No son errores: conviene "
         "mirarlas en el mapa antes de darlas por definitivas. Una cuenca que no se dividió y tiene un "
            "aviso se cuenta también en los niveles siguientes.</p>")]
    return "".join(s)


def listas(r):
    """Cada cuenca que no se dividió y cada una por revisar, por su código."""
    final = max(r["niveles"])
    s = [tr("<h2>Cuencas que no se dividieron</h2>")]
    quietas = r["sin_dividir"][final]
    if quietas:
        s.append(tr("<p>%s. No es un error: les faltan afluentes. En el mapa del nivel %d van en color "
                 "<b>morado</b>.</p>") % (
            _cuantas(len(quietas), tr("cuenca"), tr("cuencas")), final))
        s.append(_tabla([tr("Código"), tr("Se quedó en el nivel"), tr("Área (km²)"), tr("Por qué")],
                        [[c, n, num(a, 2), h.escape(_mayuscula(tr(m)))]
                         for c, n, a, m in quietas[:MAX_CODIGOS]], (1, 2)))
        s.append(_resto(len(quietas)))
    else:
        s.append(tr("<p>Ninguna: todas se dividieron hasta el nivel %d.</p>") % final)

    s.append(tr("<h2>Cuencas por revisar</h2>"))
    grupos = {}
    for filas in r["por_revisar"].values():
        for c, n, _, avisos in filas:
            for aviso in avisos:
                grupos.setdefault(aviso, {}).setdefault(n, set()).add(c)
    if not grupos:
        s.append(tr("<p>Ninguna.</p>"))
        return "".join(s)
    s.append(tr("<p>Revisar quiere decir: mirarla en el mapa antes de darla por buena. No es un error. En los "
             "mapas llevan el <b>borde rojo</b>. Los Anexos explican cada motivo.</p>"))
    filas = []
    for aviso, niveles in grupos.items():
        porque, hacer = (tr(x) for x in QUE_HACER[aviso])
        lista = "<br>".join(tr("<b>Nivel %d:</b> %s") % (n, ", ".join(sorted(cs)[:MAX_CODIGOS]) + (
            tr("… y %d más (están en el Excel)") % (len(cs) - MAX_CODIGOS) if len(cs) > MAX_CODIGOS else ""))
            for n, cs in sorted(niveles.items()))
        filas.append([lista, h.escape(porque), h.escape(hacer)])
    s.append(_tabla([tr("Revisar estas cuencas"), tr("Por qué"), tr("Qué hacer")], filas))
    return "".join(s)


def anexos(r):
    """Cada palabra y cada motivo que HidroRey escribe, explicados para quien no lo conoce."""
    minima, cod = num(r["area_min_km2"], 2), r["codigo"]
    final = max(r["niveles"])
    s = [tr("<h2>Anexos</h2>"),
         tr("<h3>Anexo 1. Qué quiere decir el estado de cada cuenca</h3>"),
         _tabla([tr("Estado"), tr("Qué quiere decir"), tr("En el mapa"), tr("Qué hace usted")], [
             [tr("<b>Bien</b>"), tr("La cuenca se calculó sin dudas."), tr("Color normal"), tr("Nada.")],
             [tr("<b>Por revisar</b>"), tr("La cuenca está hecha, pero el programa tuvo una duda y le avisa. Es "
              "como decir: mírela con sus propios ojos antes de darla por buena. No es un error."),
              tr("Borde rojo"), tr("Revisarla con los pasos del Anexo 4.")],
             [tr("<b>No se dividió</b>"), tr("La cuenca se quedó entera porque no tiene los 4 afluentes que pide "
              "el método. Conserva su código, más corto que el de las demás. No es un error."),
              tr("Color morado, en el mapa del nivel al que no llegó"), tr("Nada. El motivo está en el Anexo 2.")]]),
         tr("<p>Una cuenca puede tener los dos estados a la vez: no dividirse y además tener un aviso.</p>")]

    s.append(tr("<h3>Anexo 2. Por qué una cuenca no se divide</h3>"
             "<p>Para dividir una cuenca en 9 se buscan sus 4 afluentes más grandes: son los números 2, 4, "
                "6 y 8. Los tramos que quedan entre ellos son 1, 3, 5 y 7, y la parte alta es 9. Un afluente "
                "cuenta solo si junta el agua de %s km² o más; eso es el <b>área mínima</b>. Con menos de 4, "
                "no salen las 9 partes y la cuenca se queda como está.</p>") % minima)
    quieren = (tr("No hay ningún río lateral de %s km² o más. Suele ser un tramo corto o muy pequeño.") % minima,
               tr("Tiene 1 de los 4. Le faltan 3."), tr("Tiene 2 de los 4. Le faltan 2."),
               tr("Tiene 3 de los 4. Le falta 1."))
    filas = []
    for motivo, quiere in zip(pfafstetter.FALTAN, quieren):
        cs = sorted(c for c, _, _, m in r["sin_dividir"][final] if m == motivo)
        filas.append(["<b>%s</b>" % _mayuscula(tr(motivo)), quiere, _codigos(cs)])
    s.append(_tabla([tr("Motivo que escribe HidroRey"), tr("Qué quiere decir"), tr("En esta corrida")], filas))
    s.append(tr("<p>Si de verdad necesita dividir una de ellas, baje el valor «Área mínima de un afluente» en "
             "los parámetros avanzados y repita la corrida. Los límites saldrán menos confiables.</p>"))

    s.append(tr("<h3>Anexo 3. Por qué una cuenca queda por revisar</h3>"))
    empate = tr("Se eligen los 4 afluentes más grandes, pero el 4.º y el 5.º casi empatan.")
    if r["empates"]:
        c, a4, a5 = max(r["empates"], key=lambda x: x[1])
        empate += (tr(" Ejemplo de esta corrida: en la %s el 4.º mide %s km² y el 5.º, %s km². Se tomó el de "
                   "%s. Con otro DEM podría ganar el otro, y la división cambiaría.")
                   % (c, num(a4, 2), num(a5, 2), num(a4, 2)))
    else:
        empate += tr(" Con otro DEM podría ganar el otro, y la división cambiaría.")
    textos = ((pfafstetter.IGUALES, empate),
              (pfafstetter.MISMO_PUNTO, tr("Dos ríos grandes llegan juntos al mismo lugar del río principal. El "
                                           "método pide uno por punto, así que se tomó el mayor.")),
              (pfafstetter.PEQUENA, tr("La cuenca tiene menos de 100 celdas del DEM. Con tan pocas, su límite "
                                       "se ve escalonado y es poco preciso.")))
    filas = []
    for aviso, quiere in textos:
        cs = sorted({c for v in r["por_revisar"].values() for c, _, _, avisos in v if aviso in avisos})
        filas.append(["<b>%s</b>" % _mayuscula(tr(aviso)), quiere, _codigos(cs)])
    s.append(_tabla([tr("Aviso que escribe HidroRey"), tr("Qué quiere decir"), tr("En esta corrida")], filas))

    s.append(tr("<h3>Anexo 4. Cómo revisar una cuenca</h3><ol>"
             "<li>Abra <b>HidroRey_%s.qgz</b> en QGIS y busque la cuenca por su código.</li>"
                "<li>Ponga debajo una imagen satelital.</li>"
                "<li>Mire si los ríos y los límites coinciden con el terreno.</li>"
                "<li>Si coinciden, la cuenca queda aceptada.</li>"
                "<li>Si no coinciden, anote el código y repita la corrida con otro DEM, para ver si el "
                "límite cambia.</li></ol>") % cod)
    s.append(tr("<h3>Anexo 5. Palabras que aparecen en los resultados</h3>"))
    s.append(_tabla([tr("Palabra"), tr("Qué quiere decir")], [
        [tr("<b>Nivel</b>"), tr("Cuántas cifras tiene el código. Cada nivel divide en 9 las cuencas del anterior.")],
        [tr("<b>Afluente</b>"), tr("Cuenca de un río lateral que entrega su agua al río principal. Termina en número "
                                   "par: 2, 4, 6 u 8.")],
        [tr("<b>Intercuenca</b>"), tr("Tramo del río principal entre dos afluentes. Termina en 1, 3, 5 o 7. Recibe "
                                      "agua de las cuencas de más arriba.")],
        [tr("<b>Cabecera</b>"), tr("Parte alta, donde nace el río principal. Termina en 9.")],
        [tr("<b>Tramo superior de intercuenca</b>"), tr("También termina en 9, pero dentro de una intercuenca: el río "
                                                        "no nace ahí, sigue hacia arriba en otra cuenca.")],
        [tr("<b>Desagua en</b>"), tr("La cuenca que recibe su agua. «Salida» quiere decir que el agua deja la %s.")
         % cod],
        [tr("<b>DEM</b>"), tr("Mapa de alturas del terreno, hecho de celdas.")]] + [
            ["<b>%s</b>" % tr(p), tr(q)] for p, q in PALABRAS]))
    s.append(tr("<h3>Anexo 6. Columnas de las tablas y de las capas</h3><p>Son las mismas en el Excel, en "
                "el GeoPackage y en los Shapefile. Entre paréntesis, el nombre corto del Shapefile.</p>"))
    s.append(_tabla([tr("Columna"), tr("Qué quiere decir")],
                    [["<b>%s</b>" % c, tr(q)] for c, q in COLUMNAS]))
    return "".join(s)


def _mayuscula(texto):
    return texto[0].upper() + texto[1:]


def _codigos(cs):
    if not cs:
        return tr("Ninguna")
    mas = tr("… y %d más, en el Excel") % (len(cs) - MAX_CODIGOS) if len(cs) > MAX_CODIGOS else ""
    return ", ".join(cs[:MAX_CODIGOS]) + mas


def _resto(n):
    return "" if n <= MAX_CODIGOS else tr("<p>Se muestran %d de %d; todas están en el Excel.</p>") % (
        MAX_CODIGOS, n)


def _tabla_pruebas(r):
    """Una fila por prueba y una columna por nivel."""
    niveles, nombres = list(r["pruebas"]), []
    for v in r["pruebas"].values():
        nombres += [a for a, _, _ in v if a not in nombres]
    filas = []
    for a in nombres:
        f = [h.escape(tr(a)), tr(QUE_COMPRUEBA[a])]
        for n in niveles:
            x = next((x for x in r["pruebas"][n] if x[0] == a), None)
            f.append("" if x is None else "<span class=%s>%s</span>%s" % (
                ("bien", tr("Cumple"), "") if x[1] else ("mal", tr("No cumple"), "<br>" + h.escape(x[2]))))
        filas.append(f)
    return _tabla([tr("Prueba"), tr("Qué comprueba")] + [tr("Nivel %d") % n for n in niveles], filas)


def html(ruta, r, par, tablas):
    e = h.escape
    s = ["<p class=gris>HidroRey %s · %s</p>" % (e(par["version_hidrorey"]), r["fecha"])]
    s.append(tr("<h2>Resumen</h2>"))
    s.append(_tabla([tr("Dato"), tr("Valor"), tr("Qué significa")], [
        [tr("Área de la cuenca"), num(r["area_km2"]) + " km²", tr("Superficie de toda la cuenca %s") % r["codigo"]],
        [tr("Límite usado"), tr("Oficial") if par["limite"] == "oficial" else tr("Calculado con el DEM"),
         tr("Se respetó el polígono de partida") if par["limite"] == "oficial"
         else tr("El borde sale del relieve, no del polígono de partida")],
        ["DEM", tr("%s, celda de %s m") % (e(os.path.basename(par["dem_usado"])), num(r["resolucion"], 0)),
         tr("Mapa de alturas con el que se calculó por dónde corre el agua")],
        [tr("Sistema de coordenadas"), "EPSG:%s" % r["epsg"], tr("WGS 84 / UTM, en metros")],
        [tr("Relleno de depresiones"), e(r["motor"]),
         tr("Quita los hoyos falsos del DEM para que el agua no quede atrapada")],
        [tr("Área mínima de un afluente"), num(r["area_min_km2"], 2) + " km²",
         tr("Los afluentes más pequeños no se toman en cuenta para dividir")],
        [tr("Área que sale por la desembocadura"), num(r["acuerdo"], 2) + " %",
         tr("Parte de la cuenca que, según el DEM, desagua por la salida principal. Cerca de 100 % quiere "
         "decir que el DEM y el límite de partida coinciden bien; por debajo de 90 % sale un aviso")],
        [tr("Tiempo de cálculo"), num(r["segundos"], 0) + " s", tr("Sin contar el dibujo de los mapas")]]))
    s.append(tr("<h2>Cuencas generadas</h2>"))
    s.append(tabla_niveles(r))
    s.append(explicacion(r))
    s.append(listas(r))
    if r["avisos"]:
        s.append(tr("<h2>Avisos</h2><div class=nota><ul>%s</ul></div>")
                 % "".join("<li>%s</li>" % e(a) for a in r["avisos"]))
    s.append(tr("<h2>Control de calidad</h2><p>Pruebas que HidroRey hace solo a sus resultados.</p>"))
    s.append(_tabla_pruebas(r))
    for n, filas in tablas.items():
        s.append(tr("<h2>Unidades del nivel %d</h2>") % n)
        if len(filas) > MAX_FILAS:
            s.append(tr("<p>Se muestran las primeras %d de %d; la lista completa está en el Excel.</p>")
                     % (MAX_FILAS, len(filas)))
        s.append(_tabla([tr("Código"), tr("Tipo"), tr("Área (km²)"), tr("Desagua en"), tr("Estado"), tr("Motivo")],
                        [[f[0], e(f[3]), num(f[4], 2), f[8] or tr("salida"),
                          e(f[10]), e(f[11])]
                         for f in filas[:MAX_FILAS]], (2,)))
    s.append(tr("<p class=gris>Los códigos de nivel 6 en adelante son una propuesta técnica, no una "
             "codificación oficial.</p>"))
    s.append(anexos(r))
    s.append(tr("<p class=gris>HidroRey %s. Creado por %s</p>") % (e(r["version"]), CREADOR))
    _pagina(ruta, tr("Cuenca %s: división hasta el nivel %d") % (r["codigo"], r["nivel_final"]), s)


def html_comparacion(ruta, filas, res):
    s = [tr("<p>Cada unidad de referencia se empareja con la unidad de HidroRey que más se le parece en "
         "forma, sin mirar el código. IoU es el área común dividida entre el área total de ambas: 1 "
            "es coincidencia perfecta.</p>")]
    s.append(_tabla([tr("Medida"), tr("Valor")], [
        [tr("Unidades de referencia"), res["unidades"]], [tr("IoU medio"), num(res["iou_medio"], 3)],
        [tr("IoU mínimo"), num(res["iou_min"], 3)],
        [tr("Códigos iguales"), "%d de %d" % (res["iguales"], res["unidades"])]]))
    if res["invertida"]:
        s.append(tr("<div class=nota>La referencia parece numerada al revés: sus códigos van de la "
                 "naciente a la salida, y Pfafstetter numera desde la salida hacia arriba.</div>"))
    s.append(_tabla([tr("Código de referencia"), tr("Código HidroRey"), "IoU", tr("Área ref. (km²)"),
                     tr("Área HidroRey (km²)"), tr("Diferencia")],
                    [[h.escape(f["referencia"]), h.escape(f["hidrorey"]), num(f["iou"], 3),
                      num(f["area_ref"]), num(f["area_hr"]), num(f["dif_area"], 2) + " %"]
                     for f in filas], (2, 3, 4, 5)))
    _pagina(ruta, tr("Comparación con la referencia"), s)


def leeme(ruta, r):
    """Guía en lenguaje simple de la carpeta de resultados."""
    c = r["codigo"]
    niveles = ", ".join(str(n) for n in r["capas"])
    separadas = tr("""04_Cuencas_por_separado
  nivel_N\\<codigo>\\           Una carpeta por cada cuenca, con lo suyo:
     cuenca_<codigo>.shp      su limite (tambien en KML)
     rios_<codigo>.shp        sus rios
     DEM_<codigo>.tif         su relieve
     Mapa_<codigo>.pdf y .png su mapa (en niveles con 100 cuencas o menos)
""") if r["separadas"] else ""
    txt = tr("""HIDROREY %s - CUENCA %s - NIVELES %s
============================================================

POR DONDE EMPEZAR
  LEEME.pdf es la constancia de esta corrida, lista para imprimir.
  Para ver los mapas: carpeta 06_Mapas (PDF para imprimir, PNG para pegar en Word).
  Para trabajar en QGIS: doble clic en HidroRey_%s.qgz. Abre todas las capas juntas.
  No cambie de lugar los archivos dentro de esta carpeta: el proyecto los busca aqui.

QUE ES CADA TIPO DE ARCHIVO
  .tif   Raster: una malla de celdas con un valor en cada una (altura, codigo...).
         Se abre en QGIS, ArcGIS y SAGA.
  .shp   Shapefile: dibujos (poligonos, lineas, puntos) con su tabla de datos. Son varios
         archivos con el mismo nombre (.shp .dbf .shx .prj .cpg): siempre copielos juntos.
         Se abre en QGIS y ArcGIS.
  .gpkg  GeoPackage: lo mismo que el Shapefile, pero todas las capas en un solo archivo.
  .kml   Para ver las cuencas en Google Earth.
  .qgz   Proyecto de QGIS. No guarda los datos: guarda colores, etiquetas y los mapas listos.
  .xlsx  Tabla de Excel con codigos y areas.

QUE HAY EN CADA CARPETA
01_DEM
  dem_cuenca_%s.tif        Alturas del terreno, recortadas a la cuenca (metros)
  dem_recortado.tif          Alturas del terreno con un margen alrededor
  dem_rellenado.tif          DEM sin hoyos, el que se usa para calcular el agua
02_Hidrologia
  direccion_d8.tif           Hacia donde corre el agua en cada celda
                             (1=E 2=SE 4=S 8=SO 16=O 32=NO 64=N 128=NE)
  acumulacion_km2.tif        Area que drena hasta cada celda (km2)
  cuencas_nivel_N.tif        Codigo de la cuenca en cada celda
03_Exportar
  cuencas_nivel_N            TODAS las cuencas del nivel juntas en un solo archivo
  rios, salidas              Todos los rios y puntos de salida
                             (cada uno en Shapefile y en KML)
%s05_Control_calidad
  informe.pdf                Resumen y pruebas, para imprimir
  informe.html               Lo mismo, para ver en el navegador
  parametros.json            Datos usados, para repetir la corrida
06_Mapas
  Mapa_%s_nivel_N          Mapa en PDF y PNG
  Cuencas_nivel_6_con_sus_subcuencas_nivel_7   (o los niveles que correspondan)
                             Un mapa por cada cuenca con sus 9 subcuencas:
                             todos unidos en un solo PDF, y sueltos en PNG

NUMERACION (metodo Pfafstetter)
  Desde la desembocadura hacia la naciente. Pares 2, 4, 6, 8: los cuatro afluentes mayores.
  Impares 1, 3, 5, 7: intercuencas. 9: la cabecera.
  Los codigos de estos niveles son una propuesta tecnica, no una codificacion oficial.

Sistema de coordenadas: WGS 84 / UTM, EPSG:%d. Celda de %s m.
""") % (r["version"], c, niveles, c, c, separadas, c, r["epsg"], num(r["resolucion"], 0))
    with open(ruta, "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write(txt)
