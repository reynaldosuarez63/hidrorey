"""Relleno de depresiones, dirección D8 y árbol de drenaje.

Todo se guarda en arreglos de numpy de una dimensión: la celda (fila, columna)
de una malla de `nc` columnas es el índice fila * nc + columna.
"""
import heapq
from array import array

import numpy as np

from . import Cancelado, ErrorHidroRey
from .idioma import tr

# Vecinos D8: (desplazamiento de fila, de columna)
VECINOS = ((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1))


def rellenar_python(z, valida, paso=0.005, cancelado=None):
    """Relleno por inundación desde los bordes (Barnes et al., 2014).

    Alternativa a SAGA cuando no está instalado: mismo principio que Wang y Liu
    (2006), pero más lenta. El agua sale por el borde de la malla y por las
    celdas no válidas. `paso` es el desnivel mínimo entre celdas, en metros.
    """
    nf, nc = z.shape
    # Marco de una celda para no comprobar límites en cada vecino.
    ancho = nc + 2
    cotas = np.zeros((nf + 2, ancho), np.float64)
    cotas[1:-1, 1:-1] = z
    cerrada = np.ones((nf + 2, ancho), np.uint8)
    cerrada[1:-1, 1:-1] = ~valida

    borde = np.zeros_like(cerrada, bool)
    fuera = cerrada.astype(bool)
    for df, dc in VECINOS:
        borde |= np.roll(fuera, (df, dc), (0, 1))
    borde &= ~fuera

    semillas = np.flatnonzero(borde)
    cerrada.ravel()[semillas] = 1
    w = array("d", cotas.ravel().tobytes())
    visto = bytearray(cerrada.tobytes())
    monton = [(w[i], int(i)) for i in semillas]
    heapq.heapify(monton)
    pozo, lector = [], 0
    saltos = tuple(df * ancho + dc for df, dc in VECINOS)
    sacar, meter = heapq.heappop, heapq.heappush
    n = 0
    while monton or lector < len(pozo):
        if lector < len(pozo):
            i = pozo[lector]
            lector += 1
            if lector == len(pozo):
                pozo, lector = [], 0
        else:
            i = sacar(monton)[1]
        limite = w[i] + paso
        for s in saltos:
            j = i + s
            if visto[j]:
                continue
            visto[j] = 1
            if w[j] <= limite:
                w[j] = limite
                pozo.append(j)
            else:
                meter(monton, (w[j], j))
        n += 1
        if cancelado and n % 500000 == 0 and cancelado():
            raise Cancelado(tr("Proceso cancelado."))
    lleno = np.frombuffer(w, np.float64).reshape(nf + 2, ancho)[1:-1, 1:-1]
    return np.where(valida, lleno, z)


def direccion_d8(z, activa, res_x, res_y):
    """Celda receptora de cada celda activa: la vecina activa de mayor pendiente.

    Devuelve un arreglo del tamaño de la malla con el índice de la receptora,
    -1 si no hay vecina más baja y -2 fuera de `activa`.
    """
    nf, nc = z.shape
    diagonal = float(np.hypot(res_x, res_y))
    zb = np.where(activa, z, np.inf).astype(np.float64)
    mejor = np.zeros((nf, nc), np.float32)
    receptora = np.full((nf, nc), -1, np.int64)
    indice = np.arange(nf * nc, dtype=np.int64).reshape(nf, nc)
    for df, dc in VECINOS:
        dist = diagonal if df and dc else (res_y if df else res_x)
        f0, f1 = max(0, -df), nf - max(0, df)
        c0, c1 = max(0, -dc), nc - max(0, dc)
        aqui = (slice(f0, f1), slice(c0, c1))
        alla = (slice(f0 + df, f1 + df), slice(c0 + dc, c1 + dc))
        with np.errstate(invalid="ignore"):
            pend = ((zb[aqui] - zb[alla]) / dist).astype(np.float32)
        gana = pend > mejor[aqui]          # nan e -inf nunca ganan
        gana &= activa[aqui]
        mejor[aqui][gana] = pend[gana]
        receptora[aqui][gana] = indice[alla][gana]
    receptora[~activa] = -2
    return receptora.ravel()


class Arbol:
    """Árbol de drenaje de un conjunto de celdas, ordenado para Pfafstetter.

    Las celdas se numeran en un recorrido en profundidad que visita, en cada
    confluencia, primero los afluentes (de menor a mayor) y al final el cauce
    principal. Con ese orden (`pos`), toda cuenca afluente y toda intercuenca es
    un tramo continuo de números, así que dividir una unidad en nueve consiste
    en cortar un tramo en nueve. Por eso no puede haber huecos ni solapes.
    """

    def __init__(self, receptora, peso=None, cancelado=None):
        activas = np.flatnonzero(receptora > -2)
        n = activas.size
        if n == 0:
            raise ErrorHidroRey(tr("No hay celdas para calcular el flujo."))
        local = np.full(receptora.size, -1, np.int32)
        local[activas] = np.arange(n, dtype=np.int32)
        rec = receptora[activas]
        rio_abajo = np.where(rec >= 0, local[np.maximum(rec, 0)], -1).astype(np.int32)
        self.n = n
        self.celda = activas          # índice local -> índice en la malla
        self.local = local            # índice en la malla -> índice local
        self.rio_abajo = rio_abajo
        self.capas = self._capas(cancelado)
        self.tam = self._acumular(np.ones(n, np.int64))
        self.acum = self.tam if peso is None else self._acumular(peso[activas])

    def _capas(self, cancelado):
        """Celdas agrupadas de aguas arriba hacia aguas abajo."""
        ab = self.rio_abajo
        faltan = np.bincount(ab[ab >= 0], minlength=self.n).astype(np.int32)
        frente = np.flatnonzero(faltan == 0)
        capas, vistas = [], 0
        while frente.size:
            capas.append(frente)
            vistas += frente.size
            destino = ab[frente]
            destino = destino[destino >= 0]
            np.subtract.at(faltan, destino, 1)
            frente = np.unique(destino[faltan[destino] == 0])
            if cancelado and len(capas) % 2000 == 0 and cancelado():
                raise Cancelado(tr("Proceso cancelado."))
        if vistas != self.n:
            raise ErrorHidroRey(tr("La dirección de flujo tiene ciclos; el DEM rellenado no es válido."))
        return capas

    def _acumular(self, valores):
        total = valores.astype(np.int64, copy=True)
        for capa in self.capas:
            destino = self.rio_abajo[capa]
            ok = destino >= 0
            np.add.at(total, destino[ok], total[capa[ok]])
        return total

    def ordenar(self):
        """Calcula cauce principal, afluente mayor y posición de cada celda."""
        ab, n = self.rio_abajo, self.n
        hijas = np.flatnonzero(ab >= 0)
        # El cauce principal sigue la rama con mayor área de aporte.
        orden = hijas[np.lexsort((self.acum[hijas], ab[hijas]))]
        madre = ab[orden]
        ultimo = np.ones(orden.size, bool)
        ultimo[:-1] = madre[1:] != madre[:-1]
        self.principal = np.full(n, -1, np.int32)
        self.principal[madre[ultimo]] = orden[ultimo]
        segundo = np.zeros(orden.size, bool)
        segundo[:-1] = ultimo[1:] & ~ultimo[:-1]
        self.afluente = np.full(n, -1, np.int32)
        self.afluente[madre[segundo]] = orden[segundo]
        tercero = np.zeros(orden.size, bool)
        tercero[:-1] = segundo[1:] & ~ultimo[:-1]
        self.afluente_2 = np.full(n, -1, np.int32)
        self.afluente_2[madre[tercero]] = orden[tercero]

        primero = np.ones(orden.size, bool)
        primero[1:] = ultimo[:-1]
        previo = np.cumsum(self.tam[orden]) - self.tam[orden]
        base = np.maximum.accumulate(np.where(primero, previo, 0))
        salto = np.zeros(n, np.int64)
        salto[orden] = 1 + previo - base

        raices = np.flatnonzero(ab < 0)
        self.raices = raices[np.argsort(-self.tam[raices], kind="stable")]
        pos = np.zeros(n, np.int64)
        tam_r = self.tam[self.raices]
        pos[self.raices] = np.cumsum(tam_r) - tam_r
        for capa in reversed(self.capas):
            con = capa[ab[capa] >= 0]
            pos[con] = pos[ab[con]] + salto[con]
        self.pos = pos
        return self
