"""Corrida completa: de una cuenca con código a sus unidades de niveles inferiores."""
import datetime
import json
import os
import re
import tempfile
import time
from dataclasses import asdict, dataclass

import numpy as np
from osgeo import gdal, ogr

from . import (Cancelado, ErrorHidroRey, control, dem, flujo, idioma, informe, pfafstetter, saga,
               vector)
from .idioma import tr

VERSION = "0.3.1"
NIVEL_MAX = 12
CELDAS_AFLUENTE = 500       # área mínima por defecto de un afluente, en celdas del DEM
CELDAS_UNIDAD = 100         # por debajo, la unidad se marca para revisar
MAX_CELDAS = 120e6
MAX_SEPARADAS = 1000        # más unidades en un nivel: solo se entregan juntas
MAX_KML = 1000

# El formato Shapefile admite nombres de campo de hasta 10 letras.
CAMPOS_SHP = {"codigo_madre": "cod_madre", "perimetro_km": "perim_km", "cota_salida": "cota_sal",
              "estado_revision": "estado", "longitud_km": "long_km"}

CAMPOS = [("codigo", str), ("codigo_madre", str), ("nivel", int), ("tipo", str),
          ("area_km2", float), ("perimetro_km", float), ("aporte_km2", float),
          ("cota_salida", float), ("drena_a", str), ("nombre", str),
          ("estado_revision", str), ("motivo", str)]


@dataclass
class Parametros:
    codigo: str
    nivel_final: int
    dem: str = ""                 # vacío: descarga Copernicus GLO-30
    limite: str = "oficial"       # "oficial" o "dem"
    area_min_km2: float = 0.0     # 0: automática
    resolucion: float = 0.0       # 0: la del DEM
    saga: str = ""                # carpeta de SAGA; vacío: búsqueda automática
    motor: str = "auto"           # "auto", "saga" o "python"
    quemado_m: float = 20.0
    margen_m: float = 0.0         # 0: según el límite
    por_separado: bool = True     # una carpeta por cada cuenca


def _rellenar(z, valida, res, p, ruta_saga, carpeta, cancelado):
    if ruta_saga:
        return saga.rellenar(ruta_saga, z, valida, res, carpeta, cancelado=cancelado)
    return flujo.rellenar_python(z, valida, cancelado=cancelado)


def ejecutar(geom, srs, p, salida, rios=None, entrada=None, avisar=None, cancelado=None,
             vecinas=()):
    """Divide y codifica una cuenca.

    geom, srs : polígono de la cuenca de partida y su sistema de coordenadas.
    salida    : carpeta donde se crea HidroRey_<código>.
    rios      : [(geometría de línea, srs)] para quemar en el DEM.
    entrada   : (punto, srs) por donde entra el río principal, si la cuenca de
                partida es una intercuenca.
    vecinas   : [(código, geometría en srs)] de la capa de partida, para el mapa de ubicación.
    avisar(porcentaje o None, texto), cancelado() -> bool.
    """
    t0 = time.time()
    avisar = avisar or (lambda pct, txt: None)
    cancelado = cancelado or (lambda: False)
    avisos = []

    def paso(pct, txt):
        if cancelado():
            raise Cancelado(tr("Proceso cancelado."))
        avisar(pct, txt)

    def advertir(txt):
        avisos.append(txt)
        avisar(None, tr("AVISO: ") + txt)

    codigo = str(p.codigo).strip()
    if not re.fullmatch(r"[0-9]+", codigo):
        raise ErrorHidroRey(tr("El código de partida debe tener solo dígitos: «%s».") % codigo)
    nivel0 = len(codigo)
    if not nivel0 < p.nivel_final <= NIVEL_MAX:
        raise ErrorHidroRey(tr("La cuenca %s es de nivel %d: el nivel final debe estar entre %d y %d.")
                            % (codigo, nivel0, nivel0 + 1, NIVEL_MAX))
    if codigo.endswith("0"):
        raise ErrorHidroRey(tr("La cuenca %s termina en 0: es endorreica (el agua no sale) y no se "
                            "divide con estas reglas.") % codigo)
    ultimo = int(codigo[-1])
    if ultimo % 2 and ultimo != 9 and entrada is None:
        advertir(tr("La cuenca %s es una intercuenca (termina en impar): recibe un río desde aguas "
                 "arriba. Indique el punto de entrada de ese río o el cauce principal puede salir "
                    "equivocado.") % codigo)

    utm = dem.srs_epsg(dem.zona_utm(geom, srs))
    g = vector.solo_poligonos(vector.reparar(dem.transformar(geom, srs, utm)))
    if g.GetArea() <= 0:
        raise ErrorHidroRey(tr("La cuenca de partida no tiene un polígono válido."))

    if p.motor not in ("auto", "saga", "python"):
        raise ErrorHidroRey(tr("Motor desconocido: %s") % p.motor)
    ruta_saga = "" if p.motor == "python" else saga.buscar(p.saga)
    if p.motor == "saga" and not ruta_saga:
        raise ErrorHidroRey(tr("No se encontró SAGA. Indique su carpeta en «Carpeta de SAGA»."))
    motor = "SAGA %s, Fill Sinks (Wang & Liu)" % saga.version(ruta_saga) if ruta_saga \
        else tr("Python interno (inundación por prioridad)")
    if not ruta_saga:
        advertir(tr("No se usa SAGA; el relleno se hace con el motor interno, que es más lento."))

    raiz = os.path.join(salida, "HidroRey_" + codigo)
    carpetas = {n: os.path.join(raiz, tr(n)) for n in
                ("01_DEM", "02_Hidrologia", "03_Exportar", "05_Control_calidad", "06_Mapas")}
    for c in carpetas.values():
        os.makedirs(c, exist_ok=True)

    # 1. DEM ------------------------------------------------------------------
    margen = p.margen_m or (3000 if p.limite == "oficial" else 10000)
    paso(2, tr("Preparando el DEM (recorte y reproyección a EPSG:%s)…") % utm.GetAuthorityCode(None))
    nombre_dem = p.dem or tr("Copernicus GLO-30 (descargado)")
    fuente = p.dem or dem.copernicus(g, utm, margen)
    z, valida, gt = dem.recortar(fuente, g, utm, margen, p.resolucion)
    res = (gt[1], -gt[5])
    if z.size > MAX_CELDAS:
        raise ErrorHidroRey(tr("El recorte tiene %.0f millones de celdas; use una resolución más "
                            "gruesa (ahora %.1f m) o una cuenca más pequeña.") % (z.size / 1e6, res[0]))
    dentro = dem.rasterizar([g], utm, gt, z.shape, tocar=True)
    faltan = int((dentro & ~valida).sum())
    if faltan:
        pct = 100.0 * faltan / dentro.sum()
        if pct > 2:
            raise ErrorHidroRey(tr("El DEM no cubre toda la cuenca: falta el %.1f %% del área.") % pct)
        z, valida = dem.cerrar_vacios(z, valida)
        if (dentro & ~valida).any():
            raise ErrorHidroRey(tr("El DEM tiene vacíos dentro de la cuenca que no se pueden interpolar."))
        advertir(tr("El DEM tenía %d celdas vacías dentro de la cuenca (%.3f %%); se interpolaron.")
                 % (faltan, pct))
    dem.guardar(os.path.join(carpetas["01_DEM"], tr("dem_recortado.tif")),
                np.where(valida, z, dem.NODATA).astype(np.float32), gt, utm, dem.NODATA)
    if rios:
        lineas = [dem.transformar(r, s, utm) for r, s in rios]
        z = np.where(dem.rasterizar(lineas, utm, gt, z.shape) & valida, z - p.quemado_m, z)

    celda_km2 = res[0] * res[1] / 1e6
    min_afl = max(2, int(round((p.area_min_km2 or CELDAS_AFLUENTE * celda_km2) / celda_km2)))
    if min_afl < CELDAS_UNIDAD:
        advertir(tr("El área mínima de afluente (%.4f km²) son solo %d celdas del DEM; los límites "
                 "más pequeños serán poco confiables.") % (min_afl * celda_km2, min_afl))

    with tempfile.TemporaryDirectory(prefix="hidrorey_") as tmp:
        # 2. Salida natural de la cuenca -----------------------------------------
        paso(8, tr("Rellenando depresiones con %s…") % motor)
        lleno = _rellenar(z, valida, res, p, ruta_saga, tmp, cancelado)
        subida = (lleno - z)[dentro]
        hondo = 100.0 * float((subida > 30).mean())
        if hondo > 5:
            advertir(tr("El %.1f %% de la cuenca queda en hoyos de más de 30 m de profundidad: puede "
                     "ser endorreica, tener un lago o errores del DEM. Revise el resultado.") % hondo)
        paso(25, tr("Calculando la dirección y la acumulación del flujo…"))
        rec = flujo.direccion_d8(lleno, valida, *res)
        a1 = flujo.Arbol(rec, peso=dentro.ravel().astype(np.int64), cancelado=cancelado)
        malla_dentro = np.flatnonzero(dentro.ravel())
        aporte = a1.acum[a1.local[malla_dentro]]
        candidatas = malla_dentro[aporte == aporte.max()]
        # Entre celdas con igual aporte, la de más aguas abajo (mayor área total).
        celda_salida = int(candidatas[np.argmax(a1.tam[a1.local[candidatas]])])
        acuerdo = 100.0 * float(aporte.max()) / malla_dentro.size
        if acuerdo < 90:
            advertir(tr("Según el DEM, solo el %.1f %% de la cuenca de partida desagua por su salida "
                     "principal. El límite de partida y el DEM no coinciden bien, o la cuenca "
                        "tiene varias salidas.") % acuerdo)

        celda_entrada = None
        if entrada is not None:
            celda_entrada = _celda_entrada(entrada, utm, gt, z.shape, a1, dentro)

        # 3. Árbol definitivo -------------------------------------------------------
        if p.limite == "oficial":
            # Fuera del límite se levanta un muro y solo queda abierta la salida: así
            # toda la cuenca oficial pertenece a un único árbol de drenaje.
            del a1
            paso(35, tr("Ajustando el flujo al límite de la cuenca de partida…"))
            muro = float(lleno[valida].max()) + 5000
            zm = np.where(dentro, z, muro).astype(np.float32)
            abierta = np.ones(z.shape, bool)
            abierta.ravel()[celda_salida] = False
            lleno2 = _rellenar(zm, abierta, res, p, ruta_saga, tmp, cancelado)
            activa = dentro & (lleno2 < muro)
            aisladas = int(dentro.sum() - activa.sum() - (not activa.ravel()[celda_salida]))
            if aisladas > 0:
                advertir(tr("%d celdas de la cuenca de partida están separadas del cuerpo principal y "
                         "no se incluyen.") % aisladas)
            activa.ravel()[celda_salida] = True
            lleno2.ravel()[celda_salida] = -1e6
            rec = flujo.direccion_d8(lleno2, activa, *res)
            final = lleno2
        else:
            paso(35, tr("Delimitando la cuenca según el DEM…"))
            a1.ordenar()
            c = a1.local[celda_salida]
            sub = (a1.pos >= a1.pos[c]) & (a1.pos < a1.pos[c] + a1.tam[c])
            activa = np.zeros(z.size, bool)
            activa[a1.celda[sub]] = True
            activa = activa.reshape(z.shape)
            if (activa[0].any() or activa[-1].any() or activa[:, 0].any() or activa[:, -1].any()):
                advertir(tr("La cuenca según el DEM llega al borde del recorte; aumente el margen."))
            del a1
            rec = np.where(activa.ravel(), rec, -2)
            rec[celda_salida] = -1
            final = lleno
        peso = None
        if celda_entrada is not None:
            peso = np.ones(z.size, np.int64)
            peso[celda_entrada] = int(activa.sum()) * 2
        paso(48, tr("Ordenando el árbol de drenaje…"))
        arbol = flujo.Arbol(rec, peso=peso, cancelado=cancelado).ordenar()
    pozos = arbol.raices.size - 1
    if pozos:
        sueltas = int(arbol.n - arbol.tam[arbol.raices[0]])
        advertir(tr("%d celdas (%.4f %% del área) no llegan a la salida y quedan sin unidad.")
                 % (sueltas, 100.0 * sueltas / arbol.n))

    acum = np.zeros(z.size, np.float32)
    acum[arbol.celda] = arbol.tam * celda_km2
    dem.guardar(os.path.join(carpetas["02_Hidrologia"], tr("acumulacion_km2.tif")),
                acum.reshape(z.shape), gt, utm, 0)
    dem.guardar(os.path.join(carpetas["02_Hidrologia"], tr("direccion_d8.tif")),
                _codigo_d8(rec, z.shape), gt, utm, 0)
    relleno = np.where(activa, final, dem.NODATA).astype(np.float32)
    if p.limite == "oficial":
        relleno.ravel()[celda_salida] = z.ravel()[celda_salida]
    dem.guardar(os.path.join(carpetas["01_DEM"], tr("dem_rellenado.tif")), relleno, gt, utm, dem.NODATA)
    del acum, relleno, final, lleno
    # El DEM original son metros enteros o casi: se entrega redondeado al decímetro.
    recorte = np.where(activa, np.round(z, 1), dem.NODATA).astype(np.float32)
    dem.guardar(os.path.join(carpetas["01_DEM"], tr("dem_cuenca_%s.tif") % codigo),
                recorte, gt, utm, dem.NODATA)

    # 4. Pfafstetter --------------------------------------------------------------
    paso(58, tr("Dividiendo y codificando hasta el nivel %d…") % p.nivel_final)
    niveles, decisiones = pfafstetter.subdividir(
        arbol, codigo, nivel0, p.nivel_final, min_afl, CELDAS_UNIDAD,
        avance=lambda n, k: paso(None, tr("  Nivel %d: %d unidades nuevas") % (n, k)))
    if not niveles[nivel0][0].dividida:
        raise ErrorHidroRey(tr("La cuenca %s no se puede dividir: %s.") % (codigo, niveles[nivel0][0].motivo))

    # 5. Polígonos y tablas ---------------------------------------------------------
    gpkg = os.path.join(raiz, "HidroRey_%s.gpkg" % codigo)
    if os.path.exists(gpkg):
        try:
            os.remove(gpkg)
        except OSError:
            raise ErrorHidroRey(tr("No se puede reemplazar %s: ciérrelo en QGIS o elija otra carpeta "
                                "de salida.") % gpkg)
    ds = ogr.GetDriverByName("GPKG").CreateDataSource(gpkg)
    if ds is None:
        raise ErrorHidroRey(tr("No se pudo crear %s") % gpkg)
    limite = g if p.limite == "oficial" else None
    resultado = {"carpeta": raiz, "gpkg": gpkg, "epsg": int(utm.GetAuthorityCode(None)),
                 "niveles": {}, "capas": {}, "codigo": codigo, "nivel_final": p.nivel_final,
                 "idioma": idioma.actual()}
    pruebas, tablas, separadas = {}, {}, []
    resultado["sin_dividir"], resultado["por_revisar"] = {}, {}
    zs = z.ravel()
    area_inicial = None
    lista = list(range(nivel0, p.nivel_final + 1))
    for i, nivel in enumerate(lista):
        us = niveles[nivel]
        paso(60 + 30 * i / len(lista), tr("Dibujando las %d unidades del nivel %d…") % (len(us), nivel))
        malla = pfafstetter.etiquetas(arbol, us, z.size).reshape(z.shape)
        borde = vector.etiquetas_en_borde(malla) if limite is not None else ()
        geoms = vector.poligonizar(malla, gt, utm, len(us), limite, borde)
        plana = malla.ravel()
        if nivel > nivel0:
            _tif_codigos(os.path.join(carpetas["02_Hidrologia"], tr("cuencas_nivel_%d.tif") % nivel),
                         malla, us, gt, utm)
            _vaciar_nivel(raiz, nivel)
            if p.por_separado and len(us) <= MAX_SEPARADAS:
                paso(None, tr("Recortando el DEM de cada cuenca del nivel %d…") % nivel)
                _dem_por_cuenca(raiz, nivel, recorte, malla, us, gt, utm)
                separadas.append(nivel)
            elif p.por_separado:
                paso(None, tr("El nivel %d tiene %d cuencas: se entregan juntas, no por separado (máximo %d).")
                     % (nivel, len(us), MAX_SEPARADAS))
        drena = []
        for u in us:
            abajo = arbol.rio_abajo[u.salida]
            drena.append(us[plana[arbol.celda[abajo]] - 1].codigo if abajo >= 0 else "")
        if area_inicial is None:
            area_inicial = g.GetArea() if limite is not None else geoms[0].GetArea()
        filas = []
        for u, gg, d in zip(us, geoms, drena):
            estado, motivo = u.estado, tr(u.motivo)
            if u.avisos:
                estado = pfafstetter.REVISAR
                motivo = "; ".join(tr(x) for x in ([u.motivo] if u.motivo else []) + sorted(set(u.avisos)))
            filas.append((gg, (u.codigo, u.madre, u.nivel, tr(u.tipo), gg.GetArea() / 1e6,
                               gg.Boundary().Length() / 1000,
                               float(arbol.tam[u.salida] * celda_km2),
                               float(zs[arbol.celda[u.salida]]), d, "", tr(estado), motivo)))
        nombre = "cuenca_inicial" if nivel == nivel0 else "cuencas_nivel_%d" % nivel
        vector.escribir_capa(ds, nombre, utm, ogr.wkbMultiPolygon, CAMPOS, filas)
        if nivel > nivel0:
            pruebas[nivel] = control.controlar(us, geoms, drena, nivel, area_inicial, codigo)
            tablas[nivel] = [f[1] for f in filas]
            resultado["capas"][nivel] = nombre
            propias = [u for u in us if u.nivel == nivel]
            resultado["sin_dividir"][nivel] = [
                (u.codigo, u.nivel, gg.GetArea() / 1e6, u.motivo)
                for u, gg in zip(us, geoms) if u.nivel < nivel]
            resultado["por_revisar"][nivel] = [
                (u.codigo, u.nivel, gg.GetArea() / 1e6, sorted(set(u.avisos)))
                for u, gg in zip(us, geoms) if u.avisos]
            resultado["niveles"][nivel] = {
                "unidades": len(us), "del_nivel": len(propias),
                "revisar": sum(1 for f in filas if f[1][10] == tr(pfafstetter.REVISAR)),
                "no_divididas": len(us) - len(propias),
                "cobertura": 100.0 * sum(u.celdas for u in propias) / arbol.tam[arbol.raices[0]]}
    paso(91, tr("Trazando ríos y salidas…"))
    vector.escribir_capa(ds, "rios", utm, ogr.wkbLineString,
                         [("codigo", str), ("nivel", int), ("tipo", str),
                          ("longitud_km", float), ("aporte_km2", float)],
                         _rios(arbol, niveles[p.nivel_final], min_afl, gt, z.shape[1], celda_km2))
    vector.escribir_capa(ds, "salidas", utm, ogr.wkbPoint,
                         [("codigo", str), ("nivel", int), ("aporte_km2", float), ("cota", float)],
                         [(vector.punto(arbol.celda[u.salida], gt, z.shape[1]),
                           (u.codigo, u.nivel, float(arbol.tam[u.salida] * celda_km2),
                            float(zs[arbol.celda[u.salida]])))
                          for n in lista for u in niveles[n] if u.nivel == n])
    campos_d = [("codigo", str), ("nivel", int), ("candidatos", int)] + \
               [("afluente_%d_km2" % i, float) for i in range(1, 6)] + [("ventaja_4_sobre_5_pct", float)]
    filas_d = []
    for d in decisiones:
        a = [x * celda_km2 for x in d["areas"]] + [None] * (5 - len(d["areas"]))
        filas_d.append((None, (d["codigo"], d["nivel"], d["candidatos"], *a,
                               None if a[4] is None else 100 * (a[3] - a[4]) / a[3])))
    dudosos = {c for v in resultado["por_revisar"].values() for c, _, _, avisos in v
               if pfafstetter.IGUALES in avisos}
    # Empate entre el 4.º y el 5.º afluente, para explicarlo con un caso de esta corrida.
    resultado["empates"] = [(d["codigo"], d["areas"][3] * celda_km2, d["areas"][4] * celda_km2)
                            for d in decisiones if d["codigo"] in dudosos]
    vector.escribir_capa(ds, "decisiones", None, ogr.wkbNone, campos_d, filas_d)
    ds = None

    # 6. Entregas -----------------------------------------------------------------
    paso(94, tr("Exportando Shapefile y KML…"))
    for capa in list(resultado["capas"].values()) + ["rios", "salidas"]:
        _exportar(gpkg, capa, carpetas["03_Exportar"])
    for nivel in separadas:
        paso(None, tr("Guardando por separado las %d cuencas del nivel %d…") % (len(niveles[nivel]), nivel))
        _vector_por_cuenca(gpkg, raiz, nivel, niveles[nivel])
    resultado["separadas"] = {n: [u.codigo for u in niveles[n]] for n in separadas}
    if vecinas:
        _contexto(gpkg, vecinas, srs, utm, g)
        resultado["contexto"] = True
    resultado["dem"] = nombre_dem
    paso(96, tr("Escribiendo tablas e informe…"))
    try:
        informe.excel(os.path.join(raiz, "HidroRey_%s.xlsx" % codigo), CAMPOS, tablas,
                      campos_d, [f[1] for f in filas_d])
    except (OSError, RuntimeError) as e:       # la tabla no debe costar toda la corrida
        advertir(tr("No se pudo escribir el Excel (¿está abierto?): %s") % e)
    resultado.update(version=VERSION, avisos=avisos, segundos=round(time.time() - t0, 1), motor=motor,
                     resolucion=res[0], area_min_km2=min_afl * celda_km2,
                     area_km2=area_inicial / 1e6, acuerdo=acuerdo)
    ahora = datetime.datetime.now()
    resultado["fecha"] = ahora.strftime("%Y-%m-%d %H:%M" if idioma.actual() == "en" else "%d/%m/%Y %H:%M")
    parametros = dict(asdict(p), version_hidrorey=VERSION, dem_usado=nombre_dem, motor_usado=motor,
                      epsg=resultado["epsg"], resolucion_m=res[0],
                      area_min_usada_km2=min_afl * celda_km2, margen_usado_m=margen,
                      rios_quemados=bool(rios), punto_entrada=entrada is not None,
                      fecha=ahora.isoformat(timespec="seconds"),
                      segundos=resultado["segundos"], gdal=gdal.__version__, numpy=np.__version__)
    cc = carpetas["05_Control_calidad"]
    with open(os.path.join(cc, tr("parametros.json")), "w", encoding="utf-8") as f:
        json.dump(parametros, f, ensure_ascii=False, indent=2)
    resultado["pruebas"] = pruebas
    resultado["correcto"] = all(x[1] for v in pruebas.values() for x in v)
    resultado["informe"] = os.path.join(cc, tr("informe.html"))
    informe.html(resultado["informe"], resultado, parametros, tablas)
    informe.leeme(os.path.join(raiz, tr("LEEME.txt")), resultado)
    if not resultado["correcto"]:
        advertir(tr("Alguna prueba de control falló; revise el informe."))
    paso(100, tr("Cálculo terminado en %.0f s.") % (time.time() - t0))
    return resultado


def _tif_codigos(ruta, malla, us, gt, utm):
    """TIF donde cada celda guarda el código de su cuenca."""
    valores = np.array([0] + [int(u.codigo) for u in us], np.float64)
    if valores.max() < 2 ** 31:
        dem.guardar(ruta, valores.astype(np.int32)[malla], gt, utm, 0)
    else:                                      # códigos de 10 o más dígitos
        dem.guardar(ruta, valores[malla], gt, utm, 0)


def carpeta_cuenca(raiz, nivel, codigo):
    return os.path.join(raiz, tr("04_Cuencas_por_separado"), tr("nivel_%d") % nivel, codigo)


def _vaciar_nivel(raiz, nivel):
    """Quita los archivos que HidroRey dejó en una corrida anterior de esta cuenca."""
    carpeta = os.path.dirname(carpeta_cuenca(raiz, nivel, "0"))
    if not os.path.isdir(carpeta):
        return
    for cod in os.listdir(carpeta):
        d = os.path.join(carpeta, cod)
        if not cod.isdigit() or not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            if re.fullmatch(r"(cuenca|rios|DEM|Mapa|basin|rivers|Map)_%s\.[a-z]+" % cod, f):
                os.remove(os.path.join(d, f))
        if not os.listdir(d):
            os.rmdir(d)


def _dem_por_cuenca(raiz, nivel, z, malla, us, gt, utm):
    orden = np.argsort(malla.ravel(), kind="stable")
    cortes = np.searchsorted(malla.ravel()[orden], np.arange(1, len(us) + 2))
    for i, u in enumerate(us):
        f, c = np.divmod(orden[cortes[i]:cortes[i + 1]], z.shape[1])
        f0, f1, c0, c1 = f.min(), f.max() + 1, c.min(), c.max() + 1
        parte = np.where(malla[f0:f1, c0:c1] == i + 1, z[f0:f1, c0:c1], dem.NODATA).astype(np.float32)
        d = carpeta_cuenca(raiz, nivel, u.codigo)
        os.makedirs(d, exist_ok=True)
        dem.guardar(os.path.join(d, "DEM_%s.tif" % u.codigo), parte,
                    (gt[0] + c0 * gt[1], gt[1], 0, gt[3] + f0 * gt[5], 0, gt[5]), utm, dem.NODATA)


def _vector_por_cuenca(gpkg, raiz, nivel, us):
    """Shapefile y KML de cada cuenca, y Shapefile de sus ríos."""
    for u in us:
        d, cod = carpeta_cuenca(raiz, nivel, u.codigo), u.codigo       # código: solo dígitos
        _exportar(gpkg, "cuencas_nivel_%d" % nivel, d, tr("cuenca_") + cod, "codigo = '%s'" % cod)
        _exportar(gpkg, "rios", d, tr("rios_") + cod, "codigo LIKE '%s%%'" % cod, kml=False)


def _exportar(gpkg, capa, carpeta, nombre="", filtro="", kml=True):
    if not nombre:                  # el archivo lleva el nombre de la capa, en el idioma elegido
        base = capa.rstrip("0123456789")
        nombre = tr(base) + capa[len(base):]
    ds = ogr.Open(gpkg)
    lyr = ds.GetLayerByName(capa)
    if filtro:
        lyr.SetAttributeFilter(filtro)
    n = lyr.GetFeatureCount()
    campos = [lyr.GetLayerDefn().GetFieldDefn(i).GetName()
              for i in range(lyr.GetLayerDefn().GetFieldCount())]
    geom = lyr.GetGeometryColumn()
    lyr = ds = None
    if not n:
        return
    # Texto fijo de este módulo: ni la capa ni los campos vienen del usuario.
    sql = "SELECT %s, %s FROM %s" % (geom, ", ".join(
        "%s AS %s" % (c, CAMPOS_SHP.get(c, c)) for c in campos), capa)  # nosec B608
    if filtro:
        sql += " WHERE " + filtro
    gdal.VectorTranslate(os.path.join(carpeta, nombre + ".shp"), gpkg, format="ESRI Shapefile",
                         SQLStatement=sql, layerCreationOptions=["ENCODING=UTF-8"], layerName=nombre)
    if kml and n <= MAX_KML:
        gdal.VectorTranslate(os.path.join(carpeta, nombre + ".kml"), gpkg, format="KML", layers=[capa],
                             where=filtro or None, layerName=nombre, dstSRS="EPSG:4326", reproject=True,
                             datasetCreationOptions=["NameField=codigo"])


def _contexto(gpkg, vecinas, srs, utm, g):
    """Unidades de la capa de partida, simplificadas, para el marco del mapa."""
    x0, x1, y0, y1 = g.GetEnvelope()
    mx, my = x1 - x0, y1 - y0
    filas = []
    for codigo, v in vecinas:
        v = dem.transformar(v, srs, utm)
        e = v.GetEnvelope()
        cerca = not (e[0] > x1 + mx or e[1] < x0 - mx or e[2] > y1 + my or e[3] < y0 - my)
        v = v.Simplify(100 if cerca else 1500)
        if v is not None and not v.IsEmpty():
            filas.append((ogr.ForceToMultiPolygon(v), (codigo, int(cerca))))
    ds = ogr.Open(gpkg, 1)
    vector.escribir_capa(ds, "contexto", utm, ogr.wkbMultiPolygon, [("codigo", str), ("cerca", int)],
                         filas)


def _celda_entrada(entrada, utm, gt, forma, a1, dentro, radio=2000):
    """Celda de la cuenca con más flujo total a menos de `radio` del punto dado."""
    pt = dem.transformar(entrada[0], entrada[1], utm)
    cerca = dem.rasterizar([pt.Buffer(radio)], utm, gt, forma) & dentro
    celdas = np.flatnonzero(cerca.ravel())
    if not celdas.size:
        raise ErrorHidroRey(tr("El punto de entrada está a más de %d m de la cuenca.") % radio)
    # La primera celda del río dentro de la cuenca: mucho flujo total, poco propio.
    loc = a1.local[celdas]
    return int(celdas[np.argmax(a1.tam[loc] - a1.acum[loc])])


def _codigo_d8(rec, forma):
    """Dirección en la codificación usual de ArcGIS (1 = este … 128 = noreste)."""
    nc = forma[1]
    sal = np.zeros(rec.size, np.uint8)
    dif = rec - np.arange(rec.size)
    for (df, dc), cod in zip(flujo.VECINOS, (64, 128, 1, 2, 4, 8, 16, 32)):
        sal[(rec >= 0) & (dif == df * nc + dc)] = cod
    return sal.reshape(forma)


def _rios(arbol, unidades, min_afl, gt, nc, celda_km2):
    for u in unidades:
        s = pfafstetter.cauce(arbol, u, min_afl)
        if not s.size:
            continue
        abajo = arbol.rio_abajo[u.salida]
        s = np.concatenate(([abajo], s)) if abajo >= 0 else s
        if s.size < 2:
            continue
        g = vector.linea(arbol.celda[s][::-1], gt, nc)      # en el sentido del agua
        yield g, (u.codigo, u.nivel, tr(u.tipo), g.Length() / 1000,
                  float(arbol.tam[u.salida] * celda_km2))
