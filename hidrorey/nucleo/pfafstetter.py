"""División y codificación Pfafstetter sobre un árbol de drenaje ordenado."""
from dataclasses import dataclass, field

import numpy as np

from .idioma import tr

AFLUENTE, INTERCUENCA, CABECERA, INICIAL = "afluente", "intercuenca", "cabecera", "inicial"
CABECERA_INTER = "tramo superior de intercuenca"

BIEN, REVISAR, QUIETA = "bien", "por revisar", "no se dividió"
# Avisos: por qué conviene revisar una unidad. informe.py explica qué hacer con cada uno.
IGUALES = ("al dividirla, el 4.º y el 5.º afluente tienen áreas casi iguales: sus hijas pueden "
           "cambiar con otro DEM")
MISMO_PUNTO = "al dividirla, dos afluentes grandes llegan al mismo punto y se tomó el mayor"
# Por qué no se divide, según cuántos afluentes llegan al área mínima.
FALTAN = ("ningún afluente llega al área mínima; se necesitan 4",
          "solo 1 afluente llega al área mínima; se necesitan 4",
          "solo 2 afluentes llegan al área mínima; se necesitan 4",
          "solo 3 afluentes llegan al área mínima; se necesitan 4")
PEQUENA = "unidad muy pequeña para la resolución del DEM"


@dataclass
class Unidad:
    codigo: str
    madre: str
    nivel: int
    tipo: str
    salida: int          # celda local de salida
    fin: int             # primera celda del cauce ya fuera de la unidad (-1: llega a la naciente)
    ini: int             # tramo [ini, hasta) de posiciones del árbol
    hasta: int
    estado: str = BIEN
    motivo: str = ""
    avisos: list = field(default_factory=list)
    dividida: bool = False

    @property
    def celdas(self):
        return self.hasta - self.ini


def cauce(arbol, unidad, min_celdas=1):
    """Celdas del cauce principal, desde la salida hacia aguas arriba."""
    principal, tam = arbol.principal, arbol.tam
    camino, c = [], unidad.salida
    while c >= 0 and c != unidad.fin and tam[c] >= min_celdas:
        camino.append(c)
        c = int(principal[c])
    return np.array(camino, np.int64)


def dividir(arbol, u, min_afluente, margen=0.05):
    """Divide una unidad en nueve. Devuelve (hijas, decision).

    Si no se puede dividir, `hijas` queda vacía y se anota el motivo en `u`.
    """
    s = cauce(arbol, u, min_afluente)
    afl = arbol.afluente[s] if s.size else np.empty(0, np.int64)
    ok = afl >= 0
    k = np.flatnonzero(ok)
    k = k[arbol.pos[afl[k]] < u.hasta]            # el afluente está dentro de la unidad
    sig = arbol.principal[s[k]] if k.size else k
    k = k[sig != u.fin] if k.size else k          # aguas arriba queda algo para la unidad 9
    area = arbol.tam[afl[k]] if k.size else np.empty(0, np.int64)
    sirve = area >= min_afluente
    k, area = k[sirve], area[sirve]
    if k.size < 4:
        u.motivo = FALTAN[k.size]
        return [], None

    rango = np.lexsort((k, -area))
    elegidos = np.sort(k[rango[:4]])
    areas = area[rango]
    decision = {"codigo": u.codigo, "nivel": u.nivel, "candidatos": int(k.size),
                "areas": [int(a) for a in areas[:5]]}
    if k.size > 4 and (areas[3] - areas[4]) < margen * areas[3]:
        u.avisos.append(IGUALES)
    for p in elegidos:
        doble = arbol.afluente_2[s[p]]
        if doble >= 0 and arbol.tam[doble] > areas[3]:
            u.avisos.append(MISMO_PUNTO)

    hijas, prev, ini = [], u.salida, u.ini
    nivel = u.nivel + 1

    def nueva(digito, tipo, salida, fin, a, b):
        hijas.append(Unidad(u.codigo + str(digito), u.codigo, nivel, tipo,
                            int(salida), int(fin), int(a), int(b)))

    for j, p in enumerate(elegidos):
        t, h = arbol.afluente[s[p]], arbol.principal[s[p]]
        a, b = arbol.pos[t], arbol.pos[h]
        nueva(2 * j + 1, INTERCUENCA, prev, h, ini, a)
        nueva(2 * j + 2, AFLUENTE, t, -1, a, b)
        prev, ini = h, b
    nueva(9, CABECERA if u.fin < 0 else CABECERA_INTER, prev, u.fin, ini, u.hasta)
    u.dividida = True
    return hijas, decision


def subdividir(arbol, codigo, nivel_inicial, nivel_final, min_afluente, min_unidad=0,
               avance=None):
    """Divide desde `nivel_inicial` hasta `nivel_final`.

    Devuelve ({nivel: [unidades que cubren toda la cuenca]}, decisiones). Una
    unidad que ya no se puede dividir pasa tal cual a los niveles siguientes, con
    su código corto, para que cada nivel cubra la cuenca completa.
    """
    raiz = int(arbol.raices[0])
    base = Unidad(codigo, "", nivel_inicial, INICIAL, raiz, -1, 0, int(arbol.tam[raiz]))
    niveles, decisiones = {nivel_inicial: [base]}, []
    for nivel in range(nivel_inicial + 1, nivel_final + 1):
        siguiente = []
        for u in niveles[nivel - 1]:
            if u.nivel < nivel - 1:               # se detuvo antes
                siguiente.append(u)
                continue
            hijas, decision = dividir(arbol, u, min_afluente)
            if decision:
                decisiones.append(decision)
                for h in hijas:
                    if h.celdas < min_unidad:
                        h.avisos.append(PEQUENA)
                siguiente.extend(hijas)
            else:
                u.estado = QUIETA
                siguiente.append(u)
        niveles[nivel] = siguiente
        if avance:
            avance(nivel, sum(1 for u in siguiente if u.nivel == nivel))
    return niveles, decisiones


def etiquetas(arbol, unidades, tam_malla):
    """Malla (aplanada) con 1..n según la unidad de cada celda; 0 fuera."""
    orden = sorted(range(len(unidades)), key=lambda i: unidades[i].ini)
    largos = np.array([unidades[i].celdas for i in orden])
    fin = np.array([unidades[i].hasta for i in orden])
    ini = np.array([unidades[i].ini for i in orden])
    if ini[0] != 0 or (ini[1:] != fin[:-1]).any():
        raise AssertionError(tr("Las unidades no cubren la cuenca de forma continua."))
    por_pos = np.repeat(np.array(orden, np.int32) + 1, largos)
    malla = np.zeros(tam_malla, np.int32)
    dentro = arbol.pos < por_pos.size
    malla[arbol.celda[dentro]] = por_pos[arbol.pos[dentro]]
    return malla
