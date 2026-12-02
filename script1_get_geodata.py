import sys

CITY = sys.argv[1]
SCOPE = sys.argv[2]
TEMPLATE = sys.argv[3]
GEODATA_DIR = 'geodata'

import requests
import geojson
import os
import geopandas as gpd
from shapely.geometry import shape
import matplotlib.pyplot as plt
from osmtogeojson import osmtogeojson
import osmnx as ox
import pyproj
from functions import *

bbox = get_coords(standardize(CITY).capitalize(),SCOPE)

query = f"""
[out:json][timeout:50];
(
  way["building"]{bbox};
  way["leisure"="park"]{bbox};
  way["natural"="water"]{bbox};
  way["highway"]{bbox};
  way["elevation"]{bbox};
  way["railway"]{bbox};
  way["natural"="coastline"]{bbox};
  relation["building"]{bbox};
  relation["boundary"="administrative"]["admin_level"="8"]{bbox};
);
out body;
>;
out skel qt;
"""

def get_geodata(query):
    response = requests.post(
        "https://overpass-api.de/api/interpreter",
        data={'data': query}
    )
    
    print("status: ", response.status_code)
    print("response: ", response)
    data = response.json()
    with open(f"{GEODATA_DIR}/{standardize(CITY)}_{standardize(SCOPE)}.geojson", "w") as f:
        geojson.dump(data, f)


get_geodata(query)