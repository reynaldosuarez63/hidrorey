"""Pruebas del núcleo con cuencas sintéticas y al azar (python -m pytest tests)."""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from hidrorey.nucleo import ErrorHidroRey, control, flujo, pfafstetter as pf, proceso, saga  # noqa: E402


def terreno(nf=160, nc=200, semilla=0):
    """Relieve al azar que baja hacia el borde inferior."""
    az = np.random.default_rng(semilla)
    z = np.zeros((nf, nc))
    for k in (4, 8, 16, 32):
        t = az.random((k + 2, k + 2))
        f, c = np.linspace(0, k, nf), np.linspace(0, k, nc)
        i, j = f.astype(int), c.astype(int)
        u, v = (f - i)[:, None], (c - j)[None]
        z += 400 / k * ((1 - u) * (1 - v) * t[i][:, j] + u * (1 - v) * t[i + 1][:, j]
                        + (1 - u) * v * t[i][:, j + 1] + u * v * t[i + 1][:, j + 1])
    return z + np.linspace(300, 0, nf)[:, None]


def arbol(z, salida=None):
    act = np.ones(z.shape, bool)
    if salida is None:
        salida = (z.shape[0] - 1) * z.shape[1] + int(np.argmin(z[-1]))
    ab = act.copy()
    ab.ravel()[salida] = False
    muro = np.pad(z, 1, constant_values=1e5)
    val = np.pad(ab, 1, constant_values=True)
    lleno = flujo.rellenar_python(muro, val)[1:-1, 1:-1].copy()
    lleno.ravel()[salida] = -1e6
    return flujo.Arbol(flujo.direccion_d8(lleno, act, 30, 30)).ordenar()


@pytest.mark.parametrize("semilla", range(8))
def test_particion_y_codigos(semilla):
    z = terreno(semilla=semilla)
    a = arbol(z)
    assert a.raices.size == 1 and a.tam[a.raices[0]] == z.size
    niveles, _ = pf.subdividir(a, "46448", 5, 9, 20)
    for n in range(6, 10):
        us = niveles[n]
        m = pf.etiquetas(a, us, z.size)
        assert (m > 0).all()                                   # sin huecos
        assert np.array_equal(np.bincount(m)[1:], [u.celdas for u in us])
        assert len({u.codigo for u in us}) == len(us)
        for i, u in enumerate(us):
            ab = a.rio_abajo[u.salida]
            if u.nivel == n and u.codigo[-1] != "1":
                d = us[m[a.celda[ab]] - 1].codigo
                assert d == u.madre + str(control.RECEPTORA[int(u.codigo[-1])])
            # Todo lo que sale de una unidad sale por su celda de salida.
        lab = np.zeros(a.n, int)
        lab[a.local[np.arange(z.size)]] = m
        cruza = np.flatnonzero((a.rio_abajo >= 0) & (lab != lab[a.rio_abajo]))
        assert set(cruza) <= {u.salida for u in us}


@pytest.mark.parametrize("semilla", range(4))
def test_elige_los_cuatro_mayores(semilla):
    """Comprobación independiente, recorriendo el árbol sin usar el orden."""
    a = arbol(terreno(semilla=semilla + 50))
    niveles, _ = pf.subdividir(a, "1", 1, 2, 5)
    dadoras = [[] for _ in range(a.n)]
    for i, r in enumerate(a.rio_abajo):
        if r >= 0:
            dadoras[r].append(i)
    c, laterales = int(a.raices[0]), []
    while dadoras[c]:
        d = sorted(dadoras[c], key=lambda i: a.tam[i])
        laterales += [int(a.tam[d[-2]])] if len(d) > 1 else []
        c = d[-1]
    pares = sorted((u.celdas for u in niveles[2] if u.codigo[-1] in "2468"), reverse=True)
    assert pares == sorted(laterales, reverse=True)[:4]


def test_se_detiene_y_conserva_cobertura():
    a = arbol(terreno(semilla=3))
    niveles, _ = pf.subdividir(a, "7", 1, 8, 200)
    assert sum(u.celdas for u in niveles[8]) == a.n
    quietas = [u for u in niveles[8] if u.nivel < 8]
    assert quietas and all(u.estado == pf.QUIETA and u.motivo for u in quietas)


@pytest.mark.skipif(not saga.buscar(), reason="SAGA no instalado")
def test_saga_y_python_dan_las_mismas_cotas(tmp_path):
    z = terreno(semilla=9).astype(np.float32)
    v = np.ones(z.shape, bool)
    a = saga.rellenar(saga.buscar(), z, v, (30, 30), str(tmp_path), pendiente=0.0001)
    b = flujo.rellenar_python(z, v, paso=0.0001 * np.pi / 180 * 30)
    assert np.abs(a - b).max() < 0.1


def test_errores_claros():
    from osgeo import ogr
    from hidrorey.nucleo import dem
    g = ogr.CreateGeometryFromWkt("POLYGON((-68 -16,-67.9 -16,-67.9 -16.1,-68 -16.1,-68 -16))")
    s = dem.srs_epsg(4326)
    for cod, niv in (("46448", 5), ("46448", 13), ("46440", 6), ("4644a", 6)):
        with pytest.raises(ErrorHidroRey):
            proceso.ejecutar(g, s, proceso.Parametros(cod, niv), "/tmp/no")


def test_comparacion_detecta_numeracion_invertida():
    from osgeo import ogr
    def cuadro(i):
        return ogr.CreateGeometryFromWkt("POLYGON((%d 0,%d 0,%d 1,%d 1,%d 0))" % (i, i+1, i+1, i, i))
    pro = [("5%d" % i, cuadro(i)) for i in range(1, 10)]
    f, r = control.comparar(pro, [("5%d" % (10 - i), cuadro(i)) for i in range(1, 10)])
    assert r["invertida"] and r["iguales"] == 1 and r["iou_medio"] == pytest.approx(1)
    assert not control.comparar(pro, pro)[1]["invertida"]
