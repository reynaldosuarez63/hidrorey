"""English texts of HidroRey: Spanish text in the code -> English text."""

TEXTOS = {
    "Comparar con una referencia": "Compare with a reference",
    "Compara las unidades de HidroRey con otra delimitación del mismo nivel (la manual o "
    "la del GeoSIARH). Empareja por forma y calcula el IoU, la diferencia de área y si "
    "el código coincide. La capa de HidroRey debe estar en metros (UTM), como la entrega.":
        "Compares the HidroRey units with another delineation of the same level (drawn by "
        "hand or official). Units are matched by shape; the IoU, the area difference and "
        "whether the codes agree are computed. The HidroRey layer must be in metres (UTM), "
        "as delivered.",
    "Unidades de HidroRey": "HidroRey units",
    "Campo del código": "Code field",
    "Unidades de referencia": "Reference units",
    "Campo del código de referencia": "Code field of the reference",
    "Informe de comparación": "Comparison report",
    "Página web (*.html)": "Web page (*.html)",
    "Falta una de las dos capas.": "One of the two layers is missing.",
    "La capa de HidroRey debe estar en un sistema en metros (UTM).":
        "The HidroRey layer must use a coordinate system in metres (UTM).",
    "%s ↔ %s   IoU %.3f   diferencia de área %.2f %%": "%s ↔ %s   IoU %.3f   area difference %.2f %%",
    "IoU medio %.3f, códigos iguales %d de %d": "Mean IoU %.3f, equal codes %d of %d",
    "La referencia parece numerada al revés (de la naciente a la salida).":
        "The reference seems to be numbered backwards (from the headwaters to the outlet).",
    "Mapa: título": "Map: title",
    "MAPA DE UNIDADES HIDROGRÁFICAS": "MAP OF HYDROGRAPHIC UNITS",
    "Mapa: universidad o institución": "Map: university or institution",
    "Mapa: carrera, maestría o área": "Map: department or programme",
    "Mapa: elaborado por": "Map: prepared by",
    "Mapa: referencia": "Map: reference",
    "Mapa: logo izquierdo (PNG, JPG o SVG; vacío: sin logo)":
        "Map: left logo (PNG, JPG or SVG; empty: no logo)",
    "Mapa: logo derecho (PNG, JPG o SVG; vacío: sin logo)":
        "Map: right logo (PNG, JPG or SVG; empty: no logo)",
    "Subdividir y codificar cuencas": "Subdivide and code basins",
    "Divide una cuenca en sus nueve unidades Pfafstetter y repite el proceso hasta el "
    "nivel que usted elija (6, 7, 8, 9, 10…).\n"
    "\n"
    "Código de la cuenca: por ejemplo 46448. Si lo deja vacío, se usan los objetos "
    "seleccionados en la capa.\n"
    "\n"
    "DEM: su modelo de elevación. Si lo deja vacío, se descarga Copernicus GLO-30 (30 m, "
    "gratuito).\n"
    "\n"
    "Nivel final: cuanto más alto, más pequeñas son las unidades. Las que ya no tienen 4 "
    "afluentes del área mínima se quedan en su nivel y el informe dice cuántas son.\n"
    "\n"
    "Datos del mapa: título, cuenca, universidad, carrera, autor, referencia y los dos "
    "logos. Cámbielos por los suyos; quedan guardados para la próxima vez.\n"
    "\n"
    "Área mínima de un afluente: con 0 se usan 500 celdas del DEM (0,45 km² a 30 m).\n"
    "\n"
    "Carpeta de SAGA: solo si HidroRey no la encuentra solo. Es la carpeta que contiene "
    "saga_cmd.exe. Sin SAGA se usa un motor interno, más lento.\n"
    "\n"
    "Punto de entrada: solo si la cuenca de partida es una intercuenca (código impar "
    "distinto de 9): marque por dónde entra el río principal.":
        "Divides a basin into its nine Pfafstetter units and repeats the process down to the "
        "level you choose (6, 7, 8, 9, 10…).\n"
        "\n"
        "Basin code: for example 46448. If you leave it empty, the features selected in the "
        "layer are used.\n"
        "\n"
        "DEM: your elevation model. If you leave it empty, Copernicus GLO-30 is downloaded "
        "(30 m, free).\n"
        "\n"
        "Final level: the higher it is, the smaller the units. Those that no longer have 4 "
        "tributaries of the minimum area stay at their level, and the report says how many "
        "there are.\n"
        "\n"
        "Map data: title, basin, university, department, author, reference and the two "
        "logos. Replace them with your own; they are remembered for next time.\n"
        "\n"
        "Minimum tributary area: 0 uses 500 DEM cells (0.45 km² at 30 m).\n"
        "\n"
        "SAGA folder: only if HidroRey does not find it by itself. It is the folder that "
        "contains saga_cmd.exe. Without SAGA an internal engine is used, which is slower.\n"
        "\n"
        "Inflow point: only if the starting basin is an interbasin (odd code other than 9): "
        "mark where the main river enters.",
    "Capa con la cuenca de partida": "Layer with the starting basin",
    "Campo con el código Pfafstetter": "Field with the Pfafstetter code",
    "Código de la cuenca (vacío: usar la selección)": "Basin code (empty: use the selection)",
    "Nivel final": "Final level",
    "DEM (vacío: descargar Copernicus GLO-30)": "DEM (empty: download Copernicus GLO-30)",
    "Crear los mapas en PDF y PNG": "Create the maps in PDF and PNG",
    "Guardar además cada cuenca por separado (Shapefile, KML, DEM y mapa)":
        "Also save each basin separately (Shapefile, KML, DEM and map)",
    "Mapa: nombre de la cuenca o río (vacío: el de la capa)":
        "Map: name of the basin or river (empty: the one in the layer)",
    "Imágenes (*.png *.jpg *.jpeg *.svg)": "Images (*.png *.jpg *.jpeg *.svg)",
    "Carpeta de salida": "Output folder",
    "Límite de la cuenca de partida": "Boundary of the starting basin",
    "Respetar el polígono de partida (oficial)": "Keep the starting polygon (official)",
    "Calcularlo con el DEM": "Compute it from the DEM",
    "Área mínima de un afluente, en km² (0: automática)": "Minimum tributary area, in km² (0: automatic)",
    "Tamaño de celda, en metros (0: el del DEM)": "Cell size, in metres (0: that of the DEM)",
    "Relleno de depresiones": "Depression filling",
    "Automático (SAGA si está instalado)": "Automatic (SAGA if installed)",
    "Motor interno": "Internal engine",
    "Carpeta de SAGA": "SAGA folder",
    "Ríos para quemar en el DEM": "Rivers to burn into the DEM",
    "Profundidad del quemado, en metros": "Burning depth, in metres",
    "Punto de entrada del río principal": "Inflow point of the main river",
    "GeoPackage de resultados": "Results GeoPackage",
    "Informe de control": "Control report",
    "El DEM debe ser un archivo ráster, no un servicio web.":
        "The DEM must be a raster file, not a web service.",
    "Hay varias cuencas: cada mapa lleva el nombre de la capa, no «%s».":
        "There are several basins: each map takes its name from the layer, not «%s».",
    "\n"
    "Cuenca %s (%d de %d)":
        "\n"
        "Basin %s (%d of %d)",
    "Proceso cancelado por el usuario.": "Process cancelled by the user.",
    "Cuenca %s: %s": "Basin %s: %s",
    "  Nivel %d: %d unidades; %.1f %% del área alcanzó este nivel; %d por revisar":
        "  Level %d: %d units; %.1f %% of the area reached this level; %d to review",
    "  En el nivel %d, el %.0f %% del área se quedó en un nivel anterior: ese es el "
    "límite práctico de este DEM.":
        "  At level %d, %.0f %% of the area stayed at an earlier level: that is the "
        "practical limit of this DEM.",
    "Ninguna cuenca se pudo dividir; revise los mensajes.":
        "No basin could be divided; check the messages.",
    "No hay ninguna cuenca con el código %s en el campo %s.":
        "There is no basin with code %s in field %s.",
    "Escriba el código de la cuenca o selecciónela en el mapa.":
        "Type the basin code or select the basin on the map.",
    "La cuenca elegida no tiene geometría.": "The chosen basin has no geometry.",
    "Hay %d cuencas seleccionadas; el máximo por corrida es %d.":
        "%d basins are selected; the maximum per run is %d.",
    "No se encontró el logo %s: el mapa sale sin él.": "Logo not found: %s. The map is made without it.",
    "Los datos están completos, pero falló la creación de mapas: %s":
        "The data are complete, but creating the maps failed: %s",
    "Subdividir y codificar cuencas…": "Subdivide and code basins…",
    "Comparar con una referencia…": "Compare with a reference…",
    "Manual": "Manual",
    "Active el complemento «Processing» (Procesos) de QGIS.": "Enable the QGIS core plugin «Processing».",
    "manual.html": "manual_en.html",
    "no se pudo escribir %s (¿está abierto?)": "could not write %s (is it open?)",
    "Página %d de %d": "Page %d of %d",
    "HidroRey %s, creado por %s · Cuenca %s · %s": "HidroRey %s, created by %s · Basin %s · %s",
    "Informe de control %s": "Control report %s",
    "<h1>Constancia de resultados</h1>": "<h1>Record of results</h1>",
    "<p>HidroRey dividió y codificó la cuenca <b>%s</b> hasta el nivel <b>%d</b>, con el "
    "método Pfafstetter.</p>":
        "<p>HidroRey divided and coded basin <b>%s</b> down to level <b>%d</b>, with the "
        "Pfafstetter method.</p>",
    "<h2>Datos de la corrida</h2>": "<h2>Run data</h2>",
    "Fecha": "Date",
    "Elaborado por": "Prepared by",
    "Área de la cuenca": "Basin area",
    "DEM usado": "DEM used",
    "%s, celda de %s m": "%s, %s m cells",
    "Sistema de coordenadas": "Coordinate system",
    "Referencia": "Reference",
    "Control de calidad": "Quality control",
    "Cumple todas las pruebas": "Passes every test",
    "<span class=mal>No cumple: %s</span>": "<span class=mal>Fails: %s</span>",
    "Carpeta": "Folder",
    "Programa": "Program",
    "Creador de HidroRey": "Creator of HidroRey",
    "<h2>Cuencas generadas</h2>": "<h2>Basins produced</h2>",
    "<h2>Avisos</h2><ul>%s</ul>": "<h2>Warnings</h2><ul>%s</ul>",
    "<h2>Qué hay en la carpeta</h2>": "<h2>What is in the folder</h2>",
    "Proyecto de QGIS: abre todas las capas con sus colores":
        "QGIS project: opens every layer with its colours",
    "Todas las capas en un solo archivo": "All the layers in a single file",
    "Tabla de Excel con códigos y áreas": "Excel table with codes and areas",
    "Relieve en TIF: recortado a la cuenca y rellenado":
        "Terrain in TIF: clipped to the basin and filled",
    "02_Hidrologia": "02_Hydrology",
    "Dirección y acumulación del agua, y código de cada celda, en TIF":
        "Water direction and accumulation, and the code of each cell, in TIF",
    "03_Exportar": "03_Export",
    "Todas las cuencas juntas, un archivo por nivel; ríos y salidas. En Shapefile y KML":
        "All the basins together, one file per level; rivers and outlets. In Shapefile and "
        "KML",
    "04_Cuencas_por_separado/nivel_%d": "04_Separate_basins/level_%d",
    "%d carpetas, una por cuenca: límite, ríos, DEM y mapa":
        "%d folders, one per basin: boundary, rivers, DEM and map",
    "05_Control_calidad": "05_Quality_control",
    "Este control en PDF y HTML, y los datos usados": "This report in PDF and HTML, and the data used",
    "06_Mapas/Mapa_%s_nivel_%d": "06_Maps/Map_%s_level_%d",
    "Mapa general del nivel %d, en PDF y PNG": "General map of level %d, in PDF and PNG",
    "Cuencas_nivel_%d_con_sus_subcuencas_nivel_%d": "Level_%d_basins_with_their_subbasins_level_%d",
    "06_Mapas/": "06_Maps/",
    "Un mapa por cada cuenca de nivel %d con sus subcuencas: unidos en un PDF, y sueltos "
    "en PNG":
        "One map for each level %d basin with its sub-basins: together in one PDF, and "
        "separately in PNG",
    "Archivo o carpeta": "File or folder",
    "Qué es": "What it is",
    "<h2>Qué es cada tipo de archivo</h2>": "<h2>What each type of file is</h2>",
    "Malla de celdas con un valor en cada una, como la altura. Se abre en QGIS, ArcGIS y "
    "SAGA.":
        "Grid of cells with a value in each one, such as the elevation. Opens in QGIS, "
        "ArcGIS and SAGA.",
    "Dibujo de las cuencas con su tabla. Son varios archivos con el mismo nombre (.shp, "
    ".dbf, .shx, .prj, .cpg): se copian siempre juntos.":
        "Drawing of the basins with their table. It is several files with the same name "
        "(.shp, .dbf, .shx, .prj, .cpg): always copy them together.",
    "Lo mismo que el Shapefile, con todas las capas en un solo archivo.":
        "The same as the Shapefile, with every layer in a single file.",
    "Para ver las cuencas en Google Earth.": "To see the basins in Google Earth.",
    "Proyecto de QGIS. Guarda colores y mapas, no los datos: no lo saque de su carpeta.":
        "QGIS project. It stores colours and maps, not the data: do not take it out of its "
        "folder.",
    "Tabla de Excel.": "Excel table.",
    "Tipo": "Type",
    "Para qué sirve": "What it is for",
    "<h2>Cómo se numera</h2><p>Desde la desembocadura hacia la naciente. Los cuatro "
    "afluentes mayores llevan 2, 4, 6 y 8; las intercuencas, 1, 3, 5 y 7; la cabecera, "
    "9.</p><p class=gris>Los códigos de los niveles generados son una propuesta técnica, "
    "no una codificación oficial.</p>":
        "<h2>How the basins are numbered</h2><p>From the mouth towards the headwaters. The "
        "four largest tributaries take 2, 4, 6 and 8; the interbasins, 1, 3, 5 and 7; the "
        "headwater basin, 9.</p><p class=gris>The codes of the levels produced are a "
        "technical proposal, not an official coding.</p>",
    "LEEME.pdf": "README.pdf",
    "Constancia HidroRey %s": "HidroRey record %s",
    "intercuenca de la salida": "outlet interbasin",
    "1.er afluente": "1st tributary",
    "2.º afluente": "2nd tributary",
    "3.er afluente": "3rd tributary",
    "4.º afluente": "4th tributary",
    "no se pudo abrir la capa %s": "could not open layer %s",
    "Armando el proyecto de QGIS…": "Building the QGIS project…",
    "Escribiendo el informe y el LEEME en PDF…": "Writing the report and the README in PDF…",
    "Códigos únicos y bien formados": "Unique, well-formed codes",
    "%d repetidos, %d mal formados": "%d repeated, %d malformed",
    "Nueve hijas por cada unidad dividida": "Nine children for each divided unit",
    "%d unidades divididas, %d incompletas": "%d divided units, %d incomplete",
    "Cada unidad desagua en la que indica su código": "Each unit drains into the one its code indicates",
    "sin errores": "no errors",
    "errores: ": "errors: ",
    "Polígonos válidos": "Valid polygons",
    "%d vacíos, %d inválidos": "%d empty, %d invalid",
    "La suma de áreas es la de la cuenca de partida": "The areas add up to the starting basin",
    "%.3f km² frente a %.3f km²": "%.3f km² against %.3f km²",
    "Sin solapes": "No overlaps",
    "Sin huecos": "No gaps",
    "Sin huecos ni solapes": "No gaps or overlaps",
    "comprobado por malla (cada celda tiene una sola unidad) y por suma de áreas":
        "checked on the grid (each cell has a single unit) and by adding the areas",
    "No se pudo descargar el DEM Copernicus. Revise su conexión a internet o elija un "
    "DEM propio.":
        "The Copernicus DEM could not be downloaded. Check your internet connection or "
        "choose your own DEM.",
    "No se pudo abrir el DEM.": "The DEM could not be opened.",
    "El DEM no tiene sistema de coordenadas definido.": "The DEM has no coordinate system defined.",
    "No se pudo reproyectar el DEM a UTM.": "The DEM could not be reprojected to UTM.",
    "No se pudo recortar el DEM: ": "The DEM could not be clipped: ",
    "No se pudo escribir %s": "Could not write %s",
    "Proceso cancelado.": "Process cancelled.",
    "No hay celdas para calcular el flujo.": "There are no cells to compute the flow.",
    "La dirección de flujo tiene ciclos; el DEM rellenado no es válido.":
        "The flow direction has cycles; the filled DEM is not valid.",
    "_nivel_%d.csv": "_level_%d.csv",
    "nivel_%d": "level_%d",
    "Nivel %d": "Level %d",
    "Decisiones": "Decisions",
    "Al dividirla, su 4.º y su 5.º afluente miden casi lo mismo (menos de 5 % de "
    "diferencia).":
        "When dividing it, its 4th and 5th tributaries are almost the same size (less than 5 "
        "% apart).",
    "Con otro DEM podría elegirse el otro afluente, y cambiarían los códigos de sus "
    "subcuencas. Compárela con otro DEM o con un mapa de ríos.":
        "With another DEM the other tributary could be chosen, and the codes of its "
        "sub-basins would change. Compare it with another DEM or a river map.",
    "Al dividirla, dos afluentes grandes llegan al mismo punto del río y se tomó el "
    "mayor.":
        "When dividing it, two large tributaries reach the same point of the river and the "
        "larger one was taken.",
    "Mire en el mapa si los dos ríos se juntan ahí o uno llega un poco antes.":
        "Check on the map whether the two rivers meet there or one arrives a little earlier.",
    "Es muy pequeña para el DEM: tiene menos de 100 celdas.":
        "It is very small for the DEM: it has fewer than 100 cells.",
    "Su límite es poco preciso. Compruébelo con una imagen satelital o un DEM más "
    "detallado.":
        "Its boundary is not precise. Check it with a satellite image or a more detailed DEM.",
    "Que ningún código se repita y que todos empiecen con el de la cuenca":
        "That no code is repeated and all of them start with the basin code",
    "Que cada cuenca dividida tenga sus 9 subcuencas, del 1 al 9":
        "That each divided basin has its 9 sub-basins, from 1 to 9",
    "Que el agua pase de una cuenca a otra en el orden de la numeración":
        "That water passes from one basin to another in the order of the numbering",
    "Que los dibujos no tengan errores de geometría": "That the drawings have no geometry errors",
    "Que no falte ni sobre área": "That no area is missing or left over",
    "Que ninguna cuenca tape a otra": "That no basin covers another",
    "Que no queden espacios sin cuenca": "That no space is left without a basin",
    "Que ninguna cuenca tape a otra ni queden espacios vacíos":
        "That no basin covers another and no empty space is left",
    "Nivel": "Level",
    "Cuencas en el mapa": "Basins on the map",
    "Son de ese nivel": "Of that level",
    "No se dividieron": "Not divided",
    "Área que alcanzó el nivel": "Area that reached the level",
    "Por revisar": "To review",
    "la cuenca %s se dividió en 9": "basin %s was divided into 9",
    "las %d del nivel %d se dividieron en 9 cada una (%d × 9 = %d)":
        "the %d of level %d were divided into 9 each (%d × 9 = %d)",
    "cuenca se dividió": "basin was divided",
    "cuencas se dividieron": "basins were divided",
    "no se dividió": "was not divided",
    "no se dividieron": "were not divided",
    "<li><b>Nivel %d: %d.</b> %s.</li>": "<li><b>Level %d: %d.</b> %s.</li>",
    "en el nivel %d, el %s %% del área se pudo dividir; el %s restante es de %s":
        "at level %d, %s %% of the area could be divided; the remaining %s belongs to %s",
    "pequeño resto": "small remainder",
    "cuenca que se quedó": "basin that stayed",
    "cuencas que se quedaron": "basins that stayed",
    " en un nivel anterior": " at an earlier level",
    "<h3>Qué significan estos números</h3>": "<h3>What these numbers mean</h3>",
    "<p><b>Cuencas en el mapa:</b> todas las que se ven en ese nivel.</p><ul>%s</ul>":
        "<p><b>Basins on the map:</b> all those shown at that level.</p><ul>%s</ul>",
    "<p><b>Área que alcanzó el nivel:</b> %s.</p>": "<p><b>Area that reached the level:</b> %s.</p>",
    "100 % quiere decir que toda la cuenca se dividió hasta ese nivel":
        "100 % means that the whole basin was divided down to that level",
    "<p><b>No se dividieron:</b> cuencas a las que les faltan afluentes. El método "
    "necesita 4 afluentes de %s km² o más. Si no los hay, la cuenca se queda entera y "
    "conserva su código más corto. No es un error.</p>":
        "<p><b>Not divided:</b> basins that lack tributaries. The method needs 4 tributaries "
        "of %s km² or more. If there are not that many, the basin stays whole and keeps its "
        "shorter code. It is not an error.</p>",
    "<p><b>Por revisar:</b> cuencas bien calculadas, pero con un aviso. No son errores: "
    "conviene mirarlas en el mapa antes de darlas por definitivas. Una cuenca que no se "
    "dividió y tiene un aviso se cuenta también en los niveles siguientes.</p>":
        "<p><b>To review:</b> basins that were computed correctly but carry a warning. They "
        "are not errors: look at them on the map before accepting them as final. An "
        "undivided basin with a warning is also counted at the following levels.</p>",
    "<h2>Cuencas que no se dividieron</h2>": "<h2>Basins that were not divided</h2>",
    "<p>%s. No es un error: les faltan afluentes. En el mapa del nivel %d van en color "
    "<b>morado</b>.</p>":
        "<p>%s. It is not an error: they lack tributaries. On the level %d map they are "
        "shown in <b>purple</b>.</p>",
    "Código": "Code",
    "Se quedó en el nivel": "Stayed at level",
    "Área (km²)": "Area (km²)",
    "Por qué": "Why",
    "<p>Ninguna: todas se dividieron hasta el nivel %d.</p>":
        "<p>None: all of them were divided down to level %d.</p>",
    "<h2>Cuencas por revisar</h2>": "<h2>Basins to review</h2>",
    "<p>Ninguna.</p>": "<p>None.</p>",
    "<p>Revisar quiere decir: mirarla en el mapa antes de darla por buena. No es un "
    "error. En los mapas llevan el <b>borde rojo</b>. Los Anexos explican cada "
    "motivo.</p>":
        "<p>To review means: look at it on the map before accepting it. It is not an error. "
        "On the maps they have a <b>red border</b>. The Annexes explain each reason.</p>",
    "<b>Nivel %d:</b> %s": "<b>Level %d:</b> %s",
    "… y %d más (están en el Excel)": "… and %d more (they are in the Excel file)",
    "Revisar estas cuencas": "Review these basins",
    "Qué hacer": "What to do",
    "<h2>Anexos</h2>": "<h2>Annexes</h2>",
    "<h3>Anexo 1. Qué quiere decir el estado de cada cuenca</h3>":
        "<h3>Annex 1. What the status of each basin means</h3>",
    "Estado": "Status",
    "Qué quiere decir": "What it means",
    "En el mapa": "On the map",
    "Qué hace usted": "What you do",
    "<b>Bien</b>": "<b>OK</b>",
    "La cuenca se calculó sin dudas.": "The basin was computed without doubts.",
    "Color normal": "Normal colour",
    "Nada.": "Nothing.",
    "<b>Por revisar</b>": "<b>To review</b>",
    "La cuenca está hecha, pero el programa tuvo una duda y le avisa. Es como decir: "
    "mírela con sus propios ojos antes de darla por buena. No es un error.":
        "The basin is done, but the program had a doubt and is telling you. It is like "
        "saying: look at it with your own eyes before accepting it. It is not an error.",
    "Borde rojo": "Red border",
    "Revisarla con los pasos del Anexo 4.": "Review it with the steps in Annex 4.",
    "<b>No se dividió</b>": "<b>Not divided</b>",
    "La cuenca se quedó entera porque no tiene los 4 afluentes que pide el método. "
    "Conserva su código, más corto que el de las demás. No es un error.":
        "The basin stayed whole because it does not have the 4 tributaries the method asks "
        "for. It keeps its code, shorter than the others. It is not an error.",
    "Color morado, en el mapa del nivel al que no llegó":
        "Purple, on the map of the level it did not reach",
    "Nada. El motivo está en el Anexo 2.": "Nothing. The reason is in Annex 2.",
    "<p>Una cuenca puede tener los dos estados a la vez: no dividirse y además tener un "
    "aviso.</p>":
        "<p>A basin can have both statuses at once: not divided and also carrying a "
        "warning.</p>",
    "<h3>Anexo 2. Por qué una cuenca no se divide</h3><p>Para dividir una cuenca en 9 se "
    "buscan sus 4 afluentes más grandes: son los números 2, 4, 6 y 8. Los tramos que "
    "quedan entre ellos son 1, 3, 5 y 7, y la parte alta es 9. Un afluente cuenta solo "
    "si junta el agua de %s km² o más; eso es el <b>área mínima</b>. Con menos de 4, no "
    "salen las 9 partes y la cuenca se queda como está.</p>":
        "<h3>Annex 2. Why a basin is not divided</h3><p>To divide a basin into 9, its 4 "
        "largest tributaries are found: they are numbers 2, 4, 6 and 8. The stretches left "
        "between them are 1, 3, 5 and 7, and the upper part is 9. A tributary only counts if "
        "it collects the water of %s km² or more; that is the <b>minimum area</b>. With "
        "fewer than 4, the 9 parts cannot be made and the basin stays as it is.</p>",
    "No hay ningún río lateral de %s km² o más. Suele ser un tramo corto o muy pequeño.":
        "There is no side river of %s km² or more. It is usually a short stretch or a very "
        "small basin.",
    "Tiene 1 de los 4. Le faltan 3.": "It has 1 of the 4. It lacks 3.",
    "Tiene 2 de los 4. Le faltan 2.": "It has 2 of the 4. It lacks 2.",
    "Tiene 3 de los 4. Le falta 1.": "It has 3 of the 4. It lacks 1.",
    "Motivo que escribe HidroRey": "Reason written by HidroRey",
    "En esta corrida": "In this run",
    "<p>Si de verdad necesita dividir una de ellas, baje el valor «Área mínima de un "
    "afluente» en los parámetros avanzados y repita la corrida. Los límites saldrán "
    "menos confiables.</p>":
        "<p>If you really need to divide one of them, lower the value «Minimum tributary "
        "area» in the advanced parameters and run it again. The boundaries will be less "
        "reliable.</p>",
    "<h3>Anexo 3. Por qué una cuenca queda por revisar</h3>":
        "<h3>Annex 3. Why a basin is marked for review</h3>",
    "Se eligen los 4 afluentes más grandes, pero el 4.º y el 5.º casi empatan.":
        "The 4 largest tributaries are chosen, but the 4th and 5th are almost tied.",
    " Ejemplo de esta corrida: en la %s el 4.º mide %s km² y el 5.º, %s km². Se tomó el "
    "de %s. Con otro DEM podría ganar el otro, y la división cambiaría.":
        " Example from this run: in %s the 4th measures %s km² and the 5th, %s km². The one "
        "of %s was taken. With another DEM the other could win, and the division would "
        "change.",
    " Con otro DEM podría ganar el otro, y la división cambiaría.":
        " With another DEM the other could win, and the division would change.",
    "Dos ríos grandes llegan juntos al mismo lugar del río principal. El método pide uno "
    "por punto, así que se tomó el mayor.":
        "Two large rivers reach the same place of the main river together. The method asks "
        "for one per point, so the larger one was taken.",
    "La cuenca tiene menos de 100 celdas del DEM. Con tan pocas, su límite se ve "
    "escalonado y es poco preciso.":
        "The basin has fewer than 100 DEM cells. With so few, its boundary looks stepped and "
        "is not precise.",
    "Aviso que escribe HidroRey": "Warning written by HidroRey",
    "<h3>Anexo 4. Cómo revisar una cuenca</h3><ol><li>Abra <b>HidroRey_%s.qgz</b> en "
    "QGIS y busque la cuenca por su código.</li><li>Ponga debajo una imagen "
    "satelital.</li><li>Mire si los ríos y los límites coinciden con el "
    "terreno.</li><li>Si coinciden, la cuenca queda aceptada.</li><li>Si no coinciden, "
    "anote el código y repita la corrida con otro DEM, para ver si el límite "
    "cambia.</li></ol>":
        "<h3>Annex 4. How to review a basin</h3><ol><li>Open <b>HidroRey_%s.qgz</b> in QGIS "
        "and find the basin by its code.</li><li>Put a satellite image "
        "underneath.</li><li>Check whether the rivers and boundaries match the "
        "terrain.</li><li>If they match, the basin is accepted.</li><li>If they do not, "
        "write down the code and repeat the run with another DEM, to see whether the "
        "boundary changes.</li></ol>",
    "<h3>Anexo 5. Palabras que aparecen en los resultados</h3>":
        "<h3>Annex 5. Words used in the results</h3>",
    "Palabra": "Word",
    "<b>Nivel</b>": "<b>Level</b>",
    "Cuántas cifras tiene el código. Cada nivel divide en 9 las cuencas del anterior.":
        "How many digits the code has. Each level divides the basins of the previous one "
        "into 9.",
    "<b>Afluente</b>": "<b>Tributary</b>",
    "Cuenca de un río lateral que entrega su agua al río principal. Termina en número "
    "par: 2, 4, 6 u 8.":
        "Basin of a side river that delivers its water to the main river. It ends in an even "
        "number: 2, 4, 6 or 8.",
    "<b>Intercuenca</b>": "<b>Interbasin</b>",
    "Tramo del río principal entre dos afluentes. Termina en 1, 3, 5 o 7. Recibe agua de "
    "las cuencas de más arriba.":
        "Stretch of the main river between two tributaries. It ends in 1, 3, 5 or 7. It "
        "receives water from the basins upstream.",
    "<b>Cabecera</b>": "<b>Headwater basin</b>",
    "Parte alta, donde nace el río principal. Termina en 9.":
        "Upper part, where the main river is born. It ends in 9.",
    "<b>Tramo superior de intercuenca</b>": "<b>Upper interbasin stretch</b>",
    "También termina en 9, pero dentro de una intercuenca: el río no nace ahí, sigue "
    "hacia arriba en otra cuenca.":
        "It also ends in 9, but inside an interbasin: the river is not born there, it "
        "continues upstream in another basin.",
    "<b>Desagua en</b>": "<b>Drains into</b>",
    "La cuenca que recibe su agua. «Salida» quiere decir que el agua deja la %s.":
        "The basin that receives its water. «Outlet» means that the water leaves %s.",
    "<b>DEM</b>": "<b>DEM</b>",
    "Mapa de alturas del terreno, hecho de celdas.": "Map of terrain elevations, made of cells.",
    "Ninguna": "None",
    "… y %d más, en el Excel": "… and %d more, in the Excel file",
    "<p>Se muestran %d de %d; todas están en el Excel.</p>":
        "<p>%d of %d are shown; all of them are in the Excel file.</p>",
    "Cumple": "Passes",
    "No cumple": "Fails",
    "Prueba": "Test",
    "Qué comprueba": "What it checks",
    "<h2>Resumen</h2>": "<h2>Summary</h2>",
    "Dato": "Item",
    "Valor": "Value",
    "Qué significa": "What it means",
    "Superficie de toda la cuenca %s": "Surface of the whole basin %s",
    "Límite usado": "Boundary used",
    "Oficial": "Official",
    "Calculado con el DEM": "Computed from the DEM",
    "Se respetó el polígono de partida": "The starting polygon was kept",
    "El borde sale del relieve, no del polígono de partida":
        "The edge comes from the terrain, not from the starting polygon",
    "Mapa de alturas con el que se calculó por dónde corre el agua":
        "Elevation map used to compute where the water flows",
    "WGS 84 / UTM, en metros": "WGS 84 / UTM, in metres",
    "Quita los hoyos falsos del DEM para que el agua no quede atrapada":
        "Removes false pits from the DEM so that water is not trapped",
    "Área mínima de un afluente": "Minimum tributary area",
    "Los afluentes más pequeños no se toman en cuenta para dividir":
        "Smaller tributaries are not taken into account when dividing",
    "Área que sale por la desembocadura": "Area that leaves through the mouth",
    "Parte de la cuenca que, según el DEM, desagua por la salida principal. Cerca de 100 "
    "% quiere decir que el DEM y el límite de partida coinciden bien; por debajo de 90 % "
    "sale un aviso":
        "Part of the basin that, according to the DEM, drains through the main outlet. Close "
        "to 100 % means that the DEM and the starting boundary agree well; below 90 % a "
        "warning is given",
    "Tiempo de cálculo": "Computing time",
    "Sin contar el dibujo de los mapas": "Not counting the drawing of the maps",
    "<h2>Avisos</h2><div class=nota><ul>%s</ul></div>":
        "<h2>Warnings</h2><div class=nota><ul>%s</ul></div>",
    "<h2>Control de calidad</h2><p>Pruebas que HidroRey hace solo a sus resultados.</p>":
        "<h2>Quality control</h2><p>Tests that HidroRey runs on its own results.</p>",
    "<h2>Unidades del nivel %d</h2>": "<h2>Units of level %d</h2>",
    "<p>Se muestran las primeras %d de %d; la lista completa está en el Excel.</p>":
        "<p>The first %d of %d are shown; the full list is in the Excel file.</p>",
    "Desagua en": "Drains into",
    "Motivo": "Reason",
    "<p class=gris>Los códigos de nivel 6 en adelante son una propuesta técnica, no una "
    "codificación oficial.</p>":
        "<p class=gris>The codes from level 6 on are a technical proposal, not an official "
        "coding.</p>",
    "<p class=gris>HidroRey %s. Creado por %s</p>": "<p class=gris>HidroRey %s. Created by %s</p>",
    "Cuenca %s: división hasta el nivel %d": "Basin %s: division down to level %d",
    "<p>Cada unidad de referencia se empareja con la unidad de HidroRey que más se le "
    "parece en forma, sin mirar el código. IoU es el área común dividida entre el área "
    "total de ambas: 1 es coincidencia perfecta.</p>":
        "<p>Each reference unit is matched with the HidroRey unit most similar in shape, "
        "without looking at the code. IoU is the common area divided by the total area of "
        "both: 1 is a perfect match.</p>",
    "Medida": "Measure",
    "IoU medio": "Mean IoU",
    "IoU mínimo": "Minimum IoU",
    "Códigos iguales": "Equal codes",
    "<div class=nota>La referencia parece numerada al revés: sus códigos van de la "
    "naciente a la salida, y Pfafstetter numera desde la salida hacia arriba.</div>":
        "<div class=nota>The reference seems to be numbered backwards: its codes go from the "
        "headwaters to the outlet, and Pfafstetter numbers from the outlet upwards.</div>",
    "Código de referencia": "Reference code",
    "Código HidroRey": "HidroRey code",
    "Área ref. (km²)": "Ref. area (km²)",
    "Área HidroRey (km²)": "HidroRey area (km²)",
    "Diferencia": "Difference",
    "Comparación con la referencia": "Comparison with the reference",
    "tramo superior de intercuenca": "upper interbasin stretch",
    "por revisar": "to review",
    "al dividirla, el 4.º y el 5.º afluente tienen áreas casi iguales: sus hijas pueden "
    "cambiar con otro DEM":
        "when dividing it, the 4th and 5th tributaries have almost equal areas: its children "
        "may change with another DEM",
    "al dividirla, dos afluentes grandes llegan al mismo punto y se tomó el mayor":
        "when dividing it, two large tributaries reach the same point and the larger one was "
        "taken",
    "ningún afluente llega al área mínima; se necesitan 4":
        "no tributary reaches the minimum area; 4 are needed",
    "solo 1 afluente llega al área mínima; se necesitan 4":
        "only 1 tributary reaches the minimum area; 4 are needed",
    "solo 2 afluentes llegan al área mínima; se necesitan 4":
        "only 2 tributaries reach the minimum area; 4 are needed",
    "solo 3 afluentes llegan al área mínima; se necesitan 4":
        "only 3 tributaries reach the minimum area; 4 are needed",
    "unidad muy pequeña para la resolución del DEM": "very small unit for the resolution of the DEM",
    "Las unidades no cubren la cuenca de forma continua.":
        "The units do not cover the basin continuously.",
    "AVISO: ": "WARNING: ",
    "El código de partida debe tener solo dígitos: «%s».":
        "The starting code must contain digits only: «%s».",
    "La cuenca %s es de nivel %d: el nivel final debe estar entre %d y %d.":
        "Basin %s is level %d: the final level must be between %d and %d.",
    "La cuenca %s termina en 0: es endorreica (el agua no sale) y no se divide con estas "
    "reglas.":
        "Basin %s ends in 0: it is endorheic (the water does not leave) and is not divided "
        "with these rules.",
    "La cuenca %s es una intercuenca (termina en impar): recibe un río desde aguas "
    "arriba. Indique el punto de entrada de ese río o el cauce principal puede salir "
    "equivocado.":
        "Basin %s is an interbasin (it ends in an odd number): it receives a river from "
        "upstream. Give the inflow point of that river or the main channel may come out "
        "wrong.",
    "La cuenca de partida no tiene un polígono válido.": "The starting basin has no valid polygon.",
    "Motor desconocido: %s": "Unknown engine: %s",
    "No se encontró SAGA. Indique su carpeta en «Carpeta de SAGA».":
        "SAGA was not found. Give its folder in «SAGA folder».",
    "Python interno (inundación por prioridad)": "Internal Python engine (priority flood)",
    "No se usa SAGA; el relleno se hace con el motor interno, que es más lento.":
        "SAGA is not used; the filling is done with the internal engine, which is slower.",
    "06_Mapas": "06_Maps",
    "Preparando el DEM (recorte y reproyección a EPSG:%s)…":
        "Preparing the DEM (clipping and reprojecting to EPSG:%s)…",
    "Copernicus GLO-30 (descargado)": "Copernicus GLO-30 (downloaded)",
    "El recorte tiene %.0f millones de celdas; use una resolución más gruesa (ahora %.1f "
    "m) o una cuenca más pequeña.":
        "The clip has %.0f million cells; use a coarser resolution (now %.1f m) or a smaller "
        "basin.",
    "El DEM no cubre toda la cuenca: falta el %.1f %% del área.":
        "The DEM does not cover the whole basin: %.1f %% of the area is missing.",
    "El DEM tiene vacíos dentro de la cuenca que no se pueden interpolar.":
        "The DEM has gaps inside the basin that cannot be interpolated.",
    "El DEM tenía %d celdas vacías dentro de la cuenca (%.3f %%); se interpolaron.":
        "The DEM had %d empty cells inside the basin (%.3f %%); they were interpolated.",
    "dem_recortado.tif": "dem_clipped.tif",
    "El área mínima de afluente (%.4f km²) son solo %d celdas del DEM; los límites más "
    "pequeños serán poco confiables.":
        "The minimum tributary area (%.4f km²) is only %d DEM cells; the smallest boundaries "
        "will not be reliable.",
    "Rellenando depresiones con %s…": "Filling depressions with %s…",
    "El %.1f %% de la cuenca queda en hoyos de más de 30 m de profundidad: puede ser "
    "endorreica, tener un lago o errores del DEM. Revise el resultado.":
        "%.1f %% of the basin lies in pits more than 30 m deep: it may be endorheic, contain "
        "a lake or have DEM errors. Check the result.",
    "Calculando la dirección y la acumulación del flujo…": "Computing flow direction and accumulation…",
    "Según el DEM, solo el %.1f %% de la cuenca de partida desagua por su salida "
    "principal. El límite de partida y el DEM no coinciden bien, o la cuenca tiene "
    "varias salidas.":
        "According to the DEM, only %.1f %% of the starting basin drains through its main "
        "outlet. The starting boundary and the DEM do not agree well, or the basin has "
        "several outlets.",
    "Ajustando el flujo al límite de la cuenca de partida…":
        "Adjusting the flow to the boundary of the starting basin…",
    "%d celdas de la cuenca de partida están separadas del cuerpo principal y no se "
    "incluyen.":
        "%d cells of the starting basin are separated from the main body and are not "
        "included.",
    "Delimitando la cuenca según el DEM…": "Delineating the basin from the DEM…",
    "La cuenca según el DEM llega al borde del recorte; aumente el margen.":
        "The basin computed from the DEM reaches the edge of the clip; increase the margin.",
    "Ordenando el árbol de drenaje…": "Sorting the drainage tree…",
    "%d celdas (%.4f %% del área) no llegan a la salida y quedan sin unidad.":
        "%d cells (%.4f %% of the area) do not reach the outlet and are left without a unit.",
    "acumulacion_km2.tif": "accumulation_km2.tif",
    "direccion_d8.tif": "direction_d8.tif",
    "dem_rellenado.tif": "dem_filled.tif",
    "dem_cuenca_%s.tif": "dem_basin_%s.tif",
    "Dividiendo y codificando hasta el nivel %d…": "Dividing and coding down to level %d…",
    "  Nivel %d: %d unidades nuevas": "  Level %d: %d new units",
    "La cuenca %s no se puede dividir: %s.": "Basin %s cannot be divided: %s.",
    "No se puede reemplazar %s: ciérrelo en QGIS o elija otra carpeta de salida.":
        "%s cannot be replaced: close it in QGIS or choose another output folder.",
    "No se pudo crear %s": "Could not create %s",
    "Dibujando las %d unidades del nivel %d…": "Drawing the %d units of level %d…",
    "cuencas_nivel_%d.tif": "basins_level_%d.tif",
    "Recortando el DEM de cada cuenca del nivel %d…": "Clipping the DEM of each level %d basin…",
    "El nivel %d tiene %d cuencas: se entregan juntas, no por separado (máximo %d).":
        "Level %d has %d basins: they are delivered together, not separately (maximum %d).",
    "Trazando ríos y salidas…": "Tracing rivers and outlets…",
    "Exportando Shapefile y KML…": "Exporting Shapefile and KML…",
    "Guardando por separado las %d cuencas del nivel %d…": "Saving separately the %d basins of level %d…",
    "Escribiendo tablas e informe…": "Writing tables and report…",
    "No se pudo escribir el Excel (¿está abierto?): %s":
        "The Excel file could not be written (is it open?): %s",
    "parametros.json": "parameters.json",
    "informe.html": "report.html",
    "LEEME.txt": "README.txt",
    "Alguna prueba de control falló; revise el informe.": "A control test failed; check the report.",
    "Cálculo terminado en %.0f s.": "Computation finished in %.0f s.",
    "04_Cuencas_por_separado": "04_Separate_basins",
    "El punto de entrada está a más de %d m de la cuenca.":
        "The inflow point is more than %d m away from the basin.",
    "No se encontró %s en la carpeta indicada: %s": "%s was not found in the given folder: %s",
    "No se pudo abrir SAGA (%s): %s": "SAGA could not be opened (%s): %s",
    "SAGA no pudo rellenar el DEM:\n": "SAGA could not fill the DEM:\n",
    "SAGA devolvió una malla de otro tamaño.": "SAGA returned a grid of a different size.",
    "No se pudo crear la capa %s: %s": "Could not create layer %s: %s",
    "Límite de la cuenca %s": "Boundary of basin %s",
    "Salidas": "Outlets",
    "Ríos principales": "Main rivers",
    "Todos los ríos": "All rivers",
    "Límites de nivel %d": "Level %d boundaries",
    "Cuencas de nivel %d": "Level %d basins",
    "Cuencas vecinas": "Neighbouring basins",
    "Ubicación": "Location",
    "Cuenca en el país": "Basin in the country",
    "Códigos": "Codes",
    "Guías": "Leader lines",
    "Coordenadas": "Coordinates",
    "CUENCA ": "BASIN ",
    "Datum: WGS-84\n"
    "Proyección: UTM zona %d %s":
        "Datum: WGS-84\n"
        "Projection: UTM zone %d %s",
    "Sur": "South",
    "Norte": "North",
    "Referencia: ": "Reference: ",
    "Codificación Pfafstetter. HidroRey %s, creado por %s":
        "Pfafstetter coding. HidroRey %s, created by %s",
    "Elaborado por: ": "Prepared by: ",
    "Mapa nivel %d": "Level %d map",
    "Detalle de la %s   (1:%s)": "Detail of %s   (1:%s)",
    "DE NIVEL %d": "LEVEL %d",
    "Leyenda": "Legend",
    "Cuenca de nivel %d": "Level %d basin",
    "Salida de la cuenca": "Outlet of the basin",
    "No se dividió al nivel %d (%d)": "Not divided to level %d (%d)",
    "Conviene revisarla (%d)": "To review (%d)",
    "%d cuencas en el mapa. Tono fuerte: cuenca (par).\n"
    "Tono claro: intercuenca (impar).":
        "%d basins on the map. Strong tone: basin (even).\n"
        "Light tone: interbasin (odd).",
    "Cuenca\n"
    "%s":
        "Basin\n"
        "%s",
    "Cuenca %s": "Basin %s",
    "CUENCA %s (NIVEL %d)": "BASIN %s (LEVEL %d)",
    "Área": "Area",
    "Perímetro": "Perimeter",
    "Altura de la salida": "Outlet elevation",
    "fuera de la ": "outside ",
    "No se dividió: %s.": "Not divided: %s.",
    "Revisar: %s": "Review: %s",
    "Conviene revisarla": "To review",
    "Dentro de la\n"
    "cuenca\n"
    "%s":
        "Inside\n"
        "basin\n"
        "%s",
    "El nivel %d tiene %d cuencas: no se hace un mapa de cada una (máximo %d).":
        "Level %d has %d basins: no individual maps are made (maximum %d).",
    "Cuencas_nivel_%d_con_sus_subcuencas": "Level_%d_basins_with_their_subbasins",
    "_nivel_%d": "_level_%d",
    "Mapas de cada cuenca del nivel %d: %d de %d…": "Maps of each level %d basin: %d of %d…",
    "Mapa_": "Map_",
    "Mapa del nivel %d…": "Map of level %d…",
    "Mapa_%s_nivel_%d": "Map_%s_level_%d",
    "codigos_de_los_mapas.gpkg": "map_codes.gpkg",
    "no se pudo escribir %s": "could not write %s",
    "Mapa de ubicación": "Location map",
    "DEM e hidrología (TIF)": "DEM and hydrology (TIF)",
    "DEM de la cuenca": "DEM of the basin",
    "DEM rellenado": "Filled DEM",
    "Acumulación de flujo (km²)": "Flow accumulation (km²)",
    "afluente": "tributary",
    "intercuenca": "interbasin",
    "cabecera": "headwater basin",
    "inicial": "starting basin",
    "salida": "outlet",
    "bien": "ok",
    "cuenca": "basin",
    "cuencas": "basins",
    "cuencas_nivel_": "basins_level_",
    "cuenca_inicial": "starting_basin",
    "rios": "rivers",
    "salidas": "outlets",
    "cuenca_": "basin_",
    "rios_": "rivers_",
    "informe.pdf": "report.pdf",
    "Río": "River",
    "Idioma de los resultados": "Language of the results",
    "Celda": "Cell",
    "Cuadrito del DEM. Con una celda de 30 m, cada cuadrito mide 30 × 30 metros en el "
    "terreno.":
        "Small square of the DEM. With a 30 m cell, each square measures 30 × 30 metres on "
        "the ground.",
    "Área mínima": "Minimum area",
    "Tamaño desde el que un río lateral cuenta como afluente.":
        "Size from which a side river counts as a tributary.",
    "Quitar los hoyos falsos del DEM, para que el agua calculada no quede atrapada.":
        "Removing the false pits of the DEM, so that the computed water is not trapped.",
    "Punto más bajo, por donde el agua deja la cuenca. En el mapa es un triángulo.":
        "Lowest point, where the water leaves the basin. On the map it is a triangle.",
    "Tono fuerte y tono claro": "Strong tone and light tone",
    "En el mapa, el tono fuerte es un afluente o cuenca (número par) y el tono claro es "
    "una intercuenca (número impar). El color indica de qué cuenca del nivel anterior "
    "viene.":
        "On the map, the strong tone is a tributary or basin (even number) and the light "
        "tone is an interbasin (odd number). The colour shows which basin of the previous "
        "level it comes from.",
    "Escala 1:500.000": "Scale 1:500,000",
    "Un centímetro del mapa son 500.000 centímetros del terreno, es decir, 5 km. Con "
    "otro número se lee igual.":
        "One centimetre on the map is 500,000 centimetres on the ground, that is, 5 km. "
        "Other numbers are read the same way.",
    "Datum WGS-84": "WGS-84 datum",
    "Modelo de la Tierra que usa el GPS. Las coordenadas del mapa parten de él.":
        "Model of the Earth used by GPS. The coordinates of the map are based on it.",
    "UTM y EPSG": "UTM and EPSG",
    "UTM es el sistema de coordenadas en metros. EPSG es el número con el que QGIS lo "
    "reconoce.":
        "UTM is the coordinate system in metres. EPSG is the number QGIS uses to recognise "
        "it.",
    "KML, Shapefile, GeoPackage, TIF": "KML, Shapefile, GeoPackage, TIF",
    "Tipos de archivo. La constancia (LEEME.pdf) dice para qué sirve cada uno.":
        "Types of file. The record (README.pdf) says what each one is for.",
    "<h3>Anexo 6. Columnas de las tablas y de las capas</h3><p>Son las mismas en el "
    "Excel, en el GeoPackage y en los Shapefile. Entre paréntesis, el nombre corto del "
    "Shapefile.</p>":
        "<h3>Annex 6. Columns of the tables and layers</h3><p>They are the same in the Excel "
        "file, the GeoPackage and the Shapefiles. Their names are in Spanish; the short name "
        "used in the Shapefile is in brackets.</p>",
    "Columna": "Column",
    "Código Pfafstetter de la cuenca.": "Pfafstetter code of the basin.",
    "Código de la cuenca de la que salió, un nivel antes.": "Code of the parent basin, one level before.",
    "Nivel de la cuenca: cuántas cifras tiene su código.":
        "Level of the basin: how many digits its code has.",
    "Afluente, intercuenca o cabecera. El Anexo 5 explica cada palabra.":
        "Type: tributary, interbasin or headwater basin. Annex 5 explains each word.",
    "Área de la cuenca, en kilómetros cuadrados.": "Area of the basin, in square kilometres.",
    "Largo de su borde, en kilómetros.": "Perimeter: length of its edge, in kilometres.",
    "Área total que desagua por su salida: la suya más la de todas las de arriba.":
        "Total area that drains through its outlet: its own plus that of all the basins "
        "upstream.",
    "Altura del terreno en su salida, en metros sobre el nivel del mar.":
        "Terrain elevation at its outlet, in metres above sea level.",
    "Código de la cuenca que recibe su agua. Vacío: el agua deja la cuenca de partida.":
        "Code of the basin that receives its water. Empty: the water leaves the starting "
        "basin.",
    "Vacío, para que usted escriba el nombre del río.": "Empty, for you to type the name of the river.",
    "Bien, por revisar o no se dividió. Lo explica el Anexo 1.":
        "Status: ok, to review or was not divided. See Annex 1.",
    "Por qué no se dividió o por qué conviene revisarla. Lo explican los Anexos 2 y 3.":
        "Reason why it was not divided or should be reviewed. See Annexes 2 and 3.",
    "Solo en la capa de ríos: largo del río dentro de la cuenca, en kilómetros.":
        "Only in the rivers layer: length of the river inside the basin, in kilometres.",
    "FINALIZADO": "FINISHED",
    "Cerrar": "Close",
    "Abrir la carpeta": "Open the folder",
    "HidroRey terminó: los datos, los mapas y los informes están en esta carpeta.":
        "HidroRey has finished: the data, maps and reports are in this folder.",
    "Dibujando los mapas. QGIS puede no responder unos minutos: no lo cierre. Cuando "
    "acabe del todo saldrá FINALIZADO.":
        "Drawing the maps. QGIS may not respond for a few minutes: do not close it. When "
        "everything is done it will say FINISHED.",
    "04_Cuencas_por_separado\n"
    "  nivel_N\\<codigo>\\           Una carpeta por cada cuenca, con lo suyo:\n"
    "     cuenca_<codigo>.shp      su limite (tambien en KML)\n"
    "     rios_<codigo>.shp        sus rios\n"
    "     DEM_<codigo>.tif         su relieve\n"
    "     Mapa_<codigo>.pdf y .png su mapa (en niveles con 100 cuencas o menos)\n":
        "04_Separate_basins\n"
        "  level_N\\<code>\\             One folder per basin, with its own files:\n"
        "     basin_<code>.shp         its boundary (also in KML)\n"
        "     rivers_<code>.shp        its rivers\n"
        "     DEM_<code>.tif           its terrain\n"
        "     Map_<code>.pdf and .png  its map (at levels with 100 basins or fewer)\n",
    "HIDROREY %s - CUENCA %s - NIVELES %s\n"
    "============================================================\n"
    "\n"
    "POR DONDE EMPEZAR\n"
    "  LEEME.pdf es la constancia de esta corrida, lista para imprimir.\n"
    "  Para ver los mapas: carpeta 06_Mapas (PDF para imprimir, PNG para pegar en Word).\n"
    "  Para trabajar en QGIS: doble clic en HidroRey_%s.qgz. Abre todas las capas "
    "juntas.\n"
    "  No cambie de lugar los archivos dentro de esta carpeta: el proyecto los busca "
    "aqui.\n"
    "\n"
    "QUE ES CADA TIPO DE ARCHIVO\n"
    "  .tif   Raster: una malla de celdas con un valor en cada una (altura, codigo...).\n"
    "         Se abre en QGIS, ArcGIS y SAGA.\n"
    "  .shp   Shapefile: dibujos (poligonos, lineas, puntos) con su tabla de datos. Son "
    "varios\n"
    "         archivos con el mismo nombre (.shp .dbf .shx .prj .cpg): siempre copielos "
    "juntos.\n"
    "         Se abre en QGIS y ArcGIS.\n"
    "  .gpkg  GeoPackage: lo mismo que el Shapefile, pero todas las capas en un solo "
    "archivo.\n"
    "  .kml   Para ver las cuencas en Google Earth.\n"
    "  .qgz   Proyecto de QGIS. No guarda los datos: guarda colores, etiquetas y los "
    "mapas listos.\n"
    "  .xlsx  Tabla de Excel con codigos y areas.\n"
    "\n"
    "QUE HAY EN CADA CARPETA\n"
    "01_DEM\n"
    "  dem_cuenca_%s.tif        Alturas del terreno, recortadas a la cuenca (metros)\n"
    "  dem_recortado.tif          Alturas del terreno con un margen alrededor\n"
    "  dem_rellenado.tif          DEM sin hoyos, el que se usa para calcular el agua\n"
    "02_Hidrologia\n"
    "  direccion_d8.tif           Hacia donde corre el agua en cada celda\n"
    "                             (1=E 2=SE 4=S 8=SO 16=O 32=NO 64=N 128=NE)\n"
    "  acumulacion_km2.tif        Area que drena hasta cada celda (km2)\n"
    "  cuencas_nivel_N.tif        Codigo de la cuenca en cada celda\n"
    "03_Exportar\n"
    "  cuencas_nivel_N            TODAS las cuencas del nivel juntas en un solo archivo\n"
    "  rios, salidas              Todos los rios y puntos de salida\n"
    "                             (cada uno en Shapefile y en KML)\n"
    "%s05_Control_calidad\n"
    "  informe.pdf                Resumen y pruebas, para imprimir\n"
    "  informe.html               Lo mismo, para ver en el navegador\n"
    "  parametros.json            Datos usados, para repetir la corrida\n"
    "06_Mapas\n"
    "  Mapa_%s_nivel_N          Mapa en PDF y PNG\n"
    "  Cuencas_nivel_6_con_sus_subcuencas_nivel_7   (o los niveles que correspondan)\n"
    "                             Un mapa por cada cuenca con sus 9 subcuencas:\n"
    "                             todos unidos en un solo PDF, y sueltos en PNG\n"
    "\n"
    "NUMERACION (metodo Pfafstetter)\n"
    "  Desde la desembocadura hacia la naciente. Pares 2, 4, 6, 8: los cuatro afluentes "
    "mayores.\n"
    "  Impares 1, 3, 5, 7: intercuencas. 9: la cabecera.\n"
    "  Los codigos de estos niveles son una propuesta tecnica, no una codificacion "
    "oficial.\n"
    "\n"
    "Sistema de coordenadas: WGS 84 / UTM, EPSG:%d. Celda de %s m.\n":
        "HIDROREY %s - BASIN %s - LEVELS %s\n"
        "============================================================\n"
        "\n"
        "WHERE TO START\n"
        "  README.pdf is the record of this run, ready to print.\n"
        "  To see the maps: folder 06_Maps (PDF to print, PNG to paste in documents).\n"
        "  To work in QGIS: double click HidroRey_%s.qgz. It opens every layer together.\n"
        "  Do not move the files inside this folder: the project looks for them here.\n"
        "\n"
        "WHAT EACH TYPE OF FILE IS\n"
        "  .tif   Raster: a grid of cells with a value in each one (elevation, code...).\n"
        "         Opens in QGIS, ArcGIS and SAGA.\n"
        "  .shp   Shapefile: drawings (polygons, lines, points) with their data table. It is "
        "several\n"
        "         files with the same name (.shp .dbf .shx .prj .cpg): always copy them "
        "together.\n"
        "         Opens in QGIS and ArcGIS.\n"
        "  .gpkg  GeoPackage: the same as the Shapefile, but every layer in a single file.\n"
        "  .kml   To see the basins in Google Earth.\n"
        "  .qgz   QGIS project. It does not store the data: it stores colours, labels and "
        "the maps.\n"
        "  .xlsx  Excel table with codes and areas.\n"
        "\n"
        "WHAT IS IN EACH FOLDER\n"
        "01_DEM\n"
        "  dem_basin_%s.tif         Terrain elevations, clipped to the basin (metres)\n"
        "  dem_clipped.tif            Terrain elevations with a margin around\n"
        "  dem_filled.tif             DEM without pits, the one used to compute the water "
        "flow\n"
        "02_Hydrology\n"
        "  direction_d8.tif           Where the water flows in each cell\n"
        "                             (1=E 2=SE 4=S 8=SW 16=W 32=NW 64=N 128=NE)\n"
        "  accumulation_km2.tif       Area that drains into each cell (km2)\n"
        "  basins_level_N.tif         Code of the basin in each cell\n"
        "03_Export\n"
        "  basins_level_N             ALL the basins of the level together in a single file\n"
        "  rivers, outlets            All the rivers and outlet points\n"
        "                             (each one in Shapefile and in KML)\n"
        "%s05_Quality_control\n"
        "  report.pdf                 Summary and tests, to print\n"
        "  report.html                The same, to see in the browser\n"
        "  parameters.json            Data used, to repeat the run\n"
        "06_Maps\n"
        "  Map_%s_level_N           Map in PDF and PNG\n"
        "  Level_6_basins_with_their_subbasins_level_7   (or the levels that apply)\n"
        "                             One map per basin with its 9 sub-basins:\n"
        "                             all together in a single PDF, and separately in PNG\n"
        "\n"
        "NUMBERING (Pfafstetter method)\n"
        "  From the mouth towards the headwaters. Even numbers 2, 4, 6, 8: the four largest\n"
        "  tributaries. Odd numbers 1, 3, 5, 7: interbasins. 9: the headwater basin.\n"
        "  The codes of these levels are a technical proposal, not an official coding.\n"
        "\n"
        "Coordinate system: WGS 84 / UTM, EPSG:%d. Cell of %s m.\n",
}
