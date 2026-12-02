import sys
CITY = sys.argv[1]
SCOPE = sys.argv[2]
TEMPLATE = sys.argv[3]

SVG_MAP_DIR = 'maps_svg'
GEODATA_DIR = 'geodata'

import requests
import geojson
import os
import geopandas as gpd
from shapely.geometry import shape
import matplotlib.pyplot as plt
from osmtogeojson import osmtogeojson
import json
import osmnx as ox
import pyproj
from functions import *

with open(f"{GEODATA_DIR}/{standardize(CITY)}_{standardize(SCOPE)}.geojson") as f:
    overpass_data = json.load(f)
geojson_data = osmtogeojson.process_osm_json(overpass_data)

features = geojson_data["features"]

# Convert to GeoDataFrame
gdf = gpd.GeoDataFrame.from_features(features)
gdf = gdf[~gdf.geometry.is_empty & gdf.geometry.notnull()]
gdf.set_crs(epsg=4326, inplace=True)
gdf = gdf.to_crs(epsg=3857)

# for col in gdf.columns:
#     print(col)

buildings = gdf[gdf["building"].notnull()]
water = gdf[gdf["water"].notnull()]
coastline = gdf[gdf["natural"].notnull()]
roads_all = gdf[gdf["highway"].notnull()]
roads_named = gdf[gdf["highway"].notnull() & gdf["name"].notnull()]
railways = gdf[(gdf.get("railway") == "rail") & (gdf.get("railway") != "subway")]
admin = gdf[gdf.get("boundary") == "administrative"]
admin = admin[admin["admin_level"].isin(["6", "8"])]



##Loading all the necessary stuff from template_config

with open('template_params.json') as f:
    config = json.load(f)
proportion = config[TEMPLATE]["FRAME_H"]/config[TEMPLATE]["FRAME_W"]
layers = config[TEMPLATE]["layers"]
colors = config[TEMPLATE]["colors"]
linewidths = config[TEMPLATE]["linewidths"]



project = pyproj.Transformer.from_crs("epsg:4326", "epsg:3857", always_xy=True)
bbox = get_coords(standardize(CITY).capitalize(),SCOPE)
minx, miny = project.transform(bbox[1], bbox[0])  
maxx, maxy = project.transform(bbox[3], bbox[2])
#Korekcja maxy zeby miescilo sie w ramce:
# maxy = miny + proportion*(maxx-minx)-750



fig, ax = plt.subplots(figsize=(16, 9))
ax.set_facecolor(colors["background"])
fig.patch.set_facecolor(colors["background"])

if "roads_named" in layers:
    roads_named.plot(ax=ax, linewidth=linewidths["roads"], edgecolor=colors["roads_edge"], color=colors["roads_fill"],zorder=2)
if "roads_all" in layers:
    roads_all.plot(ax=ax, linewidth=linewidths["roads"], edgecolor=colors["roads_edge"], color=colors["roads_fill"],zorder=2)
if "buildings" in layers:
    buildings.plot(ax=ax, linewidth=linewidths["buildings"], edgecolor=colors["buildings_edge"],color=colors["buildings_fill"],zorder=4)
if "water" in layers:
    water.plot(ax=ax, linewidth=linewidths["water"],color=colors["water"],zorder=1)
if "railway" in layers:
    railways.plot(ax=ax, color=colors["railway"], linewidth=linewidths["railway"], linestyle="--",zorder=3)
if "coastline" in layers:
    coastline.plot(ax=ax, edgecolor="black", facecolor=colors["water"], linewidth=0.02,zorder=4)
if "admin" in layers:
    admin.plot(ax=ax, edgecolor=colors["admin_edge"], facecolor=colors["admin_face"],color=colors["admin_fill"], linewidth=linewidths["admin"],zorder=0)


#PRINTING STREET NAMES
# for _, row in named_roads.iterrows():
#     geom = row.geometry
#     if geom.geom_type == "LineString":
#         x, y = geom.interpolate(0.5, normalized=True).xy
#     elif geom.geom_type == "MultiLineString":
#         part = max(geom.geoms, key=lambda g: g.length)
#         x, y = part.interpolate(0.5, normalized=True).xy
#     else:
#         continue
#     ax.text(x[0], y[0], row["name"], fontsize=0.5, color="black", ha="center", va="center")



ax.set_aspect('equal')  
ax.set_xlim(minx, maxx)
ax.set_ylim(miny, maxy)
plt.axis("off")
for artist in plt.gca().get_children():
    if not artist.get_visible():
        artist.remove() 
plt.savefig(f"{SVG_MAP_DIR}/{standardize(CITY)}_{SCOPE.lower()}_{TEMPLATE.lower()}.svg", format="svg", bbox_inches="tight")
# plt.show()