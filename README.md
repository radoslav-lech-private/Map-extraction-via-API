# Map Extraction — Print-Ready City Map Posters

An automated pipeline that turns **OpenStreetMap** data into **minimalist city map posters** ready to print. You pick a city, an area and a poster template, and the scripts download the geodata, render a styled vector map, place it in a designed frame with the city's name, and export both **SVG** and **PDF**.

## How it works

```
script0_master.py
   │
   ├─ script1_get_geodata.py      Overpass API  ──►  geodata/<city>_<scope>.geojson
   ├─ script2_get_svg_map.py      GeoPandas + Matplotlib  ──►  maps_svg/<city>_<scope>_<template>.svg
   └─ script3_embed_in_template.py   SVG/XML compositing + CairoSVG  ──►  ready_svg/*.svg, ready_pdf/*.pdf
```

1. **Data extraction**: an Overpass QL query fetches buildings, parks, water, roads, railways, coastline and administrative boundaries inside the bounding box defined in `coords.json`.
2. **Map rendering**: the OSM JSON is converted to GeoJSON (`osmtogeojson`), loaded into a GeoDataFrame and reprojected to Web Mercator (EPSG:3857). Each layer (named roads, buildings, railways, water, coastline, admin areas) is then drawn in the template's own colour palette, line widths and z-order, and exported as SVG with no axes.
3. **Poster composition**: the map SVG is scaled and positioned inside the template's frame (`FRAME_W/H/X0/Y0`). It goes onto a blank canvas, under the decorative template layer. The `MIASTO` placeholder in the template is replaced with the city name, and the result is converted to PDF with CairoSVG.

## Templates and styles

Poster designs live in `templates/` (made in Inkscape). Each `template_*.svg` has a matching `canvas_*.svg`:

| Template | Format |
|----------|--------|
| `template_B1_hor` | B1, landscape |
| `template_B2_hor` / `template_B2_ver` | B2, landscape / portrait |
| `template_60x40_ver` | 60 × 40 cm, portrait |
| `template_urban_dense_B2_*` / `template_urban_sparse_B2_*` | B2 variants tuned for dense vs. sparse urban areas |

Styling lives in `template_params.json`: frame geometry, visible layers, colours and line widths per template. You can create a new look without touching any code.

## Cities included

`coords.json` contains ready-made bounding boxes, with one or more *scopes* (`BIG`, `MEDIUM`, `HISTORIC_CENTER`, `LAKE`) for:

Barcelona · Beijing · Bergamo · Bordeaux · Bucharest · Cape Town · Genoa · Kaunas · Kraków · Lake Como · Lake Iseo · Łódź · Lyon · Milan · Naples · Reykjavík · Rotterdam · Wrocław · Zakopane

City names are normalised (Polish and other diacritics are stripped), so `Kraków` and `Krakow` both work.

## Getting started

```bash
pip install -r requirements.txt
mkdir geodata maps_svg ready_svg ready_pdf   # if not present
```

Set the city, scope and template in `script0_master.py`:

```python
CITY = "LAGO DI COMO"
SCOPE = "MEDIUM"
TEMPLATE = "template_60x40_ver"
```

Then run:

```bash
python script0_master.py
```

You can also run each step on its own:

```bash
python script1_get_geodata.py "Genova" MEDIUM template_B2_hor
python script2_get_svg_map.py "Genova" MEDIUM template_B2_hor
python script3_embed_in_template.py "Genova" MEDIUM template_B2_hor
```

To add a new city, add its bounding box `[south, west, north, east]` to `coords.json`.

## Project structure

```
Map_extraction/
├── script0_master.py             # runs the pipeline
├── script1_get_geodata.py        # Overpass query → GeoJSON
├── script2_get_svg_map.py        # GeoJSON → styled SVG map
├── script3_embed_in_template.py  # SVG map → poster SVG + PDF
├── functions.py                  # name normalisation, coords lookup, mm↔pt
├── coords.json                   # bounding boxes per city / scope
├── template_params.json          # styling and frame geometry per template
├── templates/                    # Inkscape poster templates and canvases
├── geodata/  maps_svg/  ready_svg/  ready_pdf/   # pipeline outputs
└── requirements.txt
```

## Tech stack

Python · GeoPandas · Shapely · pyproj · Matplotlib · OSMnx · osmtogeojson · CairoSVG · ElementTree (SVG/XML) · Overpass API · Inkscape

## Author

**Radosław Lech** — [GitHub](https://github.com/radoslavlech)

Map data © OpenStreetMap contributors, available under the ODbL.
