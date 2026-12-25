"""Ubica el código de cada cuenca en el mapa sin que falte ni se confunda ninguno.

El código va dentro de su cuenca si cabe. Si no, va fuera, en un recuadro blanco
unido a su cuenca con una línea. Las medidas del papel están en milímetros.
"""
import math

from qgis.core import QgsGeometry, QgsPointXY, QgsRectangle


def _caja(x, y, w, h):
    return QgsRectangle(x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def ubicar(unidades, cuenca, marco, tapados, escala, tam):
    """unidades: [(código, geometría)]; cuenca: contorno; marco y tapados: rectángulos.

    Todo en coordenadas del terreno. Devuelve [(código, punto, ancla o None)].
    """
    mm = escala / 1000.0
    alto = tam * 0.3528 * 1.05 * mm
    puestos, lineas, sal, faltan = list(tapados), [], [], []

    def libre(c, holgura=0.4):
        d = c.buffered(holgura * mm)
        return not any(d.intersects(p) for p in puestos)

    datos = []
    for codigo, g in unidades:
        polo, radio = g.poleOfInaccessibility(max(g.boundingBox().width() / 60, 30))
        datos.append((codigo, g, polo.asPoint(), radio))
    # Primero las cuencas más angostas: tienen menos lugares posibles.
    for codigo, g, polo, _ in sorted(datos, key=lambda d: d[3]):
        ancho = len(codigo) * tam * 0.3528 * 0.565 * mm
        lugar = None
        if g.area() > 1.1 * ancho * alto:
            b = g.boundingBox()
            paso = max(alto * 0.8, b.width() / 40, b.height() / 40)
            puntos = [polo] + [QgsPointXY(b.xMinimum() + i * paso, b.yMinimum() + j * paso)
                               for i in range(1, int(b.width() / paso) + 1)
                               for j in range(1, int(b.height() / paso) + 1)]
            puntos.sort(key=lambda q: q.sqrDist(polo))
            motor = QgsGeometry.createGeometryEngine(g.constGet())
            motor.prepareGeometry()
            for q in puntos:
                c = _caja(q.x(), q.y(), ancho, alto)
                # `caja` se guarda en una variable: constGet() no mantiene viva la geometría.
                caja = QgsGeometry.fromRect(c)
                if libre(c) and motor.contains(caja.constGet()):
                    lugar = q
                    break
        if lugar is None:
            faltan.append((codigo, g, polo, ancho))
        else:
            puestos.append(_caja(lugar.x(), lugar.y(), ancho, alto))
            sal.append((codigo, lugar, None))

    fuera = QgsGeometry.createGeometryEngine(cuenca.constGet())
    fuera.prepareGeometry()
    anclas = [f[2] for f in faltan]
    borde = QgsGeometry(cuenca.constGet().boundary())
    faltan.sort(key=lambda f: borde.distance(QgsGeometry.fromPointXY(f[2])))
    for codigo, g, polo, ancho in faltan:
        w, h = ancho + 1.4 * mm, alto + 0.8 * mm
        mejor = None
        for r in range(5, 90, 2):
            if mejor and r * mm > mejor[0]:
                break
            for k in range(36):
                a = math.radians(10 * k)
                x, y = polo.x() + r * mm * math.cos(a), polo.y() + r * mm * math.sin(a)
                c = _caja(x, y, w, h)
                if not marco.contains(c) or not libre(c) or any(c.contains(q) for q in anclas):
                    continue
                guia = QgsGeometry.fromPolylineXY([polo, QgsPointXY(x, y)])
                if any(guia.intersects(z) for z in lineas):
                    continue
                if any(guia.intersects(QgsGeometry.fromRect(p)) for p in puestos):
                    continue
                costo = r * mm
                caja = QgsGeometry.fromRect(c)
                if fuera.intersects(caja.constGet()):
                    costo += 14 * mm            # mejor en blanco que encima de otra cuenca
                if mejor is None or costo < mejor[0]:
                    mejor = (costo, QgsPointXY(x, y), c, guia)
        if mejor is None:                       # sin lugar: queda sobre su cuenca
            sal.append((codigo, polo, None))
            continue
        puestos.append(mejor[2])
        lineas.append(mejor[3])
        sal.append((codigo, mejor[1], polo))
    return sal
