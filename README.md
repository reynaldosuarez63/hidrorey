# HidroRey

QGIS tool that divides a river basin into its Pfafstetter units, codes them down to the level you
choose, and writes the maps, tables and files by itself.

*Herramienta de QGIS que divide y codifica cuencas con el método Pfafstetter. Todo está en español
e inglés; el manual en español es `manual.html`.*

Created by **Ing. Reynaldo Suarez Lima - Bolivia** · reynaldosuarez63@gmail.com

## What it does

- Starts from one coded basin (for example 46448) and a DEM, and goes down to level 12.
- Writes GeoPackage, Shapefile, KML, TIF, Excel, a QGIS project, PDF/PNG maps and a control report.
- Shows undivided basins in purple and basins to review with a red border, and explains why.
- Compares the result with another delineation of the same level.
- Works in English and Spanish. Map title, names and logos are chosen in the window.

## Requirements

- QGIS 3.28 or later, including QGIS 4 (Windows or Linux). Nothing to install with pip.
- Optional: SAGA GIS, used for filling depressions when it is installed. Without it, an internal
  engine does the same work more slowly.
- Internet only if no DEM is given: Copernicus GLO-30 is then downloaded.

## Use

*Plugins → HidroRey → Subdivide and code basins*. The full manual is `manual_en.html`.

The codes produced are a technical proposal, not an official coding.

## License

GNU General Public License, version 2 or later. See `LICENSE`.
Copernicus DEM: © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under
COPERNICUS by the European Union and ESA; all rights reserved.
