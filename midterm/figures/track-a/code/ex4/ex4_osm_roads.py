"""Exercise 4, Sections 3-4 (QGIS part) as a script.

Same steps as the tutorial, in the same order:
  S3 1-3  boundary polygon a bit larger than the UT campus (RD New)      -> 1_boundary/project_boundary.shp
  S3 4-7  OSM data inside the boundary (QuickOSM = Overpass API)        -> 2_osm_raw/*.gpkg (unchanged copy)
  S4 1-7  keep parking + bicycle_parking polygons                        -> 3_shapefiles/parking.shp
  S4 8-12 clip the lines to the boundary, drop unused fields             -> 2_osm_raw/roads_clipped.gpkg
  S4 13   reproject to RD New (EPSG:28992) before buffering
  S4 14-19 buffer by road type (half the width, flat caps), mark Buffered=1
  S4 20   one shapefile per road group                                   -> 3_shapefiles/roads_*.shp
Run with the Exercise 8 environment:  ..\\..\\8 - Neighbourhood DT\\twin_twekkelerveld\\.venv\\Scripts\\python.exe ex4_osm_roads.py
"""
from pathlib import Path

import geopandas as gpd
import osmnx as ox
import pandas as pd
from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent
OUT_B, OUT_RAW, OUT_SHP = HERE / "1_boundary", HERE / "2_osm_raw", HERE / "3_shapefiles"
for d in (OUT_B, OUT_RAW, OUT_SHP):
    d.mkdir(exist_ok=True)
RD = "EPSG:28992"
ox.settings.use_cache = True
ox.settings.cache_folder = str(OUT_RAW / "osm_cache")
# overpass-api.de answered "502 at capacity" on 15 Dec 2026; use a public mirror instead
ox.settings.overpass_url = "https://maps.mail.ru/osm/tools/overpass/api"
ox.settings.overpass_rate_limit = False
ox.settings.requests_timeout = 300

# S3 Steps 1-3: a hand-drawn-style polygon a bit beyond the campus (RD New vertices, metres)
boundary = gpd.GeoDataFrame(
    {"id": [1]},
    geometry=[Polygon([(254750, 472650), (256450, 472600), (256650, 473500),
                       (256350, 474950), (255150, 475000), (254650, 473900)])],
    crs=RD)
boundary.to_file(OUT_B / "project_boundary.shp")
area_wgs = boundary.to_crs("EPSG:4326").geometry.iloc[0]
print(f"boundary: {boundary.area.iloc[0] / 1e6:.2f} km2")

# S3 Steps 4-7: OSM lines (roads, paths) and polygons (land use incl. parking)
lines = ox.features_from_polygon(area_wgs, tags={"highway": True})
lines = lines.reset_index()
lines = lines[lines.geometry.geom_type.isin(["LineString", "MultiLineString"])]
landuse = ox.features_from_polygon(area_wgs, tags={"amenity": ["parking", "bicycle_parking"]}).reset_index()
print(f"OSM: {len(lines)} highway lines with {lines.shape[1]} fields; {len(landuse)} amenity features")

def to_gpkg(gdf, name):
    g = gdf.copy()
    for c in g.columns:
        if c != "geometry" and g[c].dtype == object:
            g[c] = g[c].astype(str)
    g.to_file(OUT_RAW / f"{name}.gpkg", driver="GPKG")

to_gpkg(lines, "osm_lines_raw")
to_gpkg(landuse, "osm_amenity_raw")

# S4 Steps 1-7: parking polygons only, in RD New
parking = landuse[landuse.geometry.geom_type.isin(["Polygon", "MultiPolygon"])
                  & landuse["amenity"].isin(["parking", "bicycle_parking"])].to_crs(RD)
parking = parking[["amenity", "geometry"]].copy()
parking = parking.clip(boundary)
parking.to_file(OUT_SHP / "parking.shp")
print(f"parking: {len(parking)} polygons ({(parking.amenity == 'bicycle_parking').sum()} bicycle)")

# S4 Steps 8-12: clip to the boundary and keep only the useful fields (QGIS: max 250 fields)
KEEP = ["osmid", "id", "highway", "name", "maxspeed", "lanes", "width", "surface", "oneway", "bicycle", "geometry"]
lines = lines[[c for c in KEEP if c in lines.columns]]
# S4 Step 13: to RD New before buffering, so distances are in metres
roads = lines.to_crs(RD).clip(boundary)
roads = roads[~roads.geometry.is_empty]
roads["Buffered"] = None
to_gpkg(roads, "roads_clipped")

# S4 Steps 14-19: buffer each road type with half its width (flat end caps)
# Full widths in metres: my estimates of typical widths per road type (not measured; the tutorial measures them, e.g. in Google Earth)
# 16 Dec 2026: measured on aerial imagery in QGIS (see road_width_measurements_16dec.csv), one sample each:
#   primary 3.7 per one-way carriageway (!), busway 7.4, tertiary 8.1, residential 5.6, service 5.4, cycleway 3.3.
#   The exported 3D model still uses the estimates below; rebuilding with MEASURED needs a rerun of this script and of the Blender/Twinmotion steps.
MEASURED = {"primary": 3.7, "busway": 7.4, "tertiary": 8.1, "residential": 5.6, "service": 5.4, "cycleway": 3.3}
WIDTH = {
    "primary": 9.0,          # Hengelosestraat (2 lanes + markings)
    "secondary": 7.5, "tertiary": 6.5,
    "unclassified": 5.5, "residential": 5.5, "living_street": 5.0,
    "service": 4.0, "busway": 6.5, "bus_guideway": 6.5,
    "cycleway": 3.0, "track": 3.0,
    "footway": 2.0, "path": 2.0, "pedestrian": 4.0, "steps": 2.0, "bridleway": 2.0,
}
for link in ["primary", "secondary", "tertiary"]:
    WIDTH[f"{link}_link"] = WIDTH[link] - 2
GROUP = {"primary": "main", "secondary": "main", "tertiary": "main",
         "primary_link": "main", "secondary_link": "main", "tertiary_link": "main",
         "unclassified": "local", "residential": "local", "living_street": "local",
         "service": "service", "busway": "main", "bus_guideway": "main",
         "cycleway": "cycle", "track": "cycle",
         "footway": "foot", "path": "foot", "pedestrian": "foot", "steps": "foot", "bridleway": "foot"}

roads["highway"] = roads["highway"].astype(str)
pieces = []
for hw, w in WIDTH.items():
    sel = roads["highway"] == hw              # select by expression, "Buffered" is NULL
    if not sel.any():
        continue
    part = roads[sel].copy()
    part["geometry"] = part.geometry.buffer(w / 2, cap_style="flat", join_style="mitre", mitre_limit=2)
    part["width_m"] = w
    part["group"] = GROUP[hw]
    roads.loc[sel, "Buffered"] = 1           # field calculator: Buffered = 1
    pieces.append(part)
buffered = gpd.GeoDataFrame(pd.concat(pieces), crs=RD)
skipped = roads[roads["Buffered"].isna()]["highway"].value_counts()
print("not buffered (types without a width):", dict(skipped))

# S4 Step 20: one shapefile per group, dissolved so overlapping buffers become one surface
for grp, g in buffered.groupby("group"):
    d = g.dissolve().explode(index_parts=False)[["geometry"]]
    d["group"] = grp
    d.to_file(OUT_SHP / f"roads_{grp}.shp")
    print(f"roads_{grp}.shp: {len(g)} OSM ways -> {len(d)} polygons, {d.area.sum() / 1e4:.2f} ha")
buffered.drop(columns=[c for c in ["osmid", "id"] if c in buffered.columns]).to_file(
    OUT_RAW / "roads_buffered_all.gpkg", driver="GPKG")
summary = buffered.groupby("highway").agg(ways=("width_m", "size"), width_m=("width_m", "first"),
                                          area_m2=("geometry", lambda s: s.area.sum()))
summary.round(0).to_csv(HERE / "buffer_summary.csv")
print(summary.round(0).to_string())
