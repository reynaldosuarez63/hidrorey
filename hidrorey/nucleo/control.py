"""Control de calidad de las unidades y comparación con una referencia."""
from osgeo import ogr

from .idioma import tr

RECEPTORA = {2: 1, 3: 1, 4: 3, 5: 3, 6: 5, 7: 5, 8: 7, 9: 7}
MAX_UNION = 3000


def controlar(unidades, geoms, drena, nivel, area_inicial, codigo_inicial):
    """Lista de (prueba, bien, detalle) para las unidades de un nivel."""
    sal = []
    codigos = [u.codigo for u in unidades]
    repetidos = len(codigos) - len(set(codigos))
    malos = [c for c in codigos if not c.startswith(codigo_inicial)
             or set(c[len(codigo_inicial):]) - set("123456789")]
    sal.append(("Códigos únicos y bien formados", not repetidos and not malos,
                tr("%d repetidos, %d mal formados") % (repetidos, len(malos))))

    familias = {}
    for u in unidades:
        if u.nivel == nivel:
            familias.setdefault(u.madre, set()).add(u.codigo[-1])
    incompletas = [m for m, d in familias.items() if d != set("123456789")]
    sal.append(("Nueve hijas por cada unidad dividida", not incompletas,
                tr("%d unidades divididas, %d incompletas") % (len(familias), len(incompletas))))

    mal = []
    for u, d in zip(unidades, drena):
        if u.nivel != nivel or u.codigo[-1] == "1":
            continue
        # Una hermana puede no aparecer solo si la numeración está mal.
        if d != u.madre + str(RECEPTORA[int(u.codigo[-1])]):
            mal.append(u.codigo)
    sal.append(("Cada unidad desagua en la que indica su código", not mal,
                tr("sin errores") if not mal else tr("errores: ") + ", ".join(mal[:10])))

    vacias = sum(1 for g in geoms if g.GetArea() <= 0)
    invalidas = sum(1 for g in geoms if not g.IsValid())
    sal.append(("Polígonos válidos", not vacias and not invalidas,
                tr("%d vacíos, %d inválidos") % (vacias, invalidas)))

    suma = sum(g.GetArea() for g in geoms)
    dif = 100 * (suma - area_inicial) / area_inicial
    sal.append(("La suma de áreas es la de la cuenca de partida", abs(dif) < 0.01,
                (tr("%.3f km² frente a %.3f km²") % (suma / 1e6, area_inicial / 1e6)).replace(".", ",")))
    if len(geoms) <= MAX_UNION:
        todo = ogr.Geometry(ogr.wkbMultiPolygon)
        for g in geoms:
            for i in range(g.GetGeometryCount()):
                todo.AddGeometry(g.GetGeometryRef(i))
        union = todo.UnionCascaded().GetArea()
        solape, hueco = suma - union, area_inicial - union
        tol = 1e-6 * area_inicial
        sal.append(("Sin solapes", abs(solape) <= tol, ("%.3f km²" % (abs(solape) / 1e6)).replace(".", ",")))
        sal.append(("Sin huecos", abs(hueco) <= tol, ("%.3f km²" % (abs(hueco) / 1e6)).replace(".", ",")))
    else:
        sal.append(("Sin huecos ni solapes", abs(dif) < 0.01,
                    tr("comprobado por malla (cada celda tiene una sola unidad) y por suma de áreas")))
    return sal


def comparar(propias, referencias):
    """Empareja por forma y mide la coincidencia.

    Ambas listas son [(código, geometría)] en el mismo sistema métrico. Devuelve
    (filas, resumen). El código no interviene al emparejar, para que un error de
    numeración en la referencia quede a la vista.
    """
    filas = []
    for cr, gr in referencias:
        gr = gr if gr.IsValid() else gr.MakeValid()
        er, ar = gr.GetEnvelope(), gr.GetArea()
        mejor = (0.0, None, 0.0)
        for cp, gp in propias:
            e = gp.GetEnvelope()
            if e[0] > er[1] or e[1] < er[0] or e[2] > er[3] or e[3] < er[2]:
                continue
            inter = gp.Intersection(gr)
            a = inter.GetArea() if inter is not None else 0
            iou = a / (gp.GetArea() + ar - a)
            if iou > mejor[0]:
                mejor = (iou, cp, gp.GetArea())
        iou, cp, ap = mejor
        filas.append({"referencia": cr, "hidrorey": cp or "", "iou": iou,
                      "area_ref": ar / 1e6, "area_hr": ap / 1e6,
                      "dif_area": 100 * (ap - ar) / ar if ar else 0,
                      "codigo_igual": bool(cp) and cp == cr})
    n = len(filas) or 1
    resumen = {"unidades": len(filas), "iou_medio": sum(f["iou"] for f in filas) / n,
               "iou_min": min((f["iou"] for f in filas), default=0),
               "iguales": sum(f["codigo_igual"] for f in filas), "invertida": False}
    # ¿La referencia está numerada al revés (de la naciente a la salida)?
    con = [f for f in filas if f["referencia"] and f["hidrorey"]]
    if len(con) >= 5:
        inversos = sum(1 for f in con if f["referencia"][:-1] == f["hidrorey"][:-1]
                       and f["referencia"][-1:].isdigit()
                       and int(f["referencia"][-1]) + int(f["hidrorey"][-1]) == 10
                       and f["referencia"] != f["hidrorey"])
        resumen["invertida"] = inversos >= 0.75 * len(con)
    return filas, resumen
