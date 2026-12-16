# Exercise 4 – Creating a 3D road network from OSM data

Status (16 Dec 2026): done. QGIS part by script (`2 QGIS/ex4_osm_roads.py`, run with the Exercise 8 Python environment), Blender part by script (`3 Blender/ex4_blender.py`). The QGIS layout was exported by QGIS 3.44.7 (`..\QGIS exports\qgis_exports.py`).

## Folder layout
- `0 Instructions/` – the 6 tutorial PDFs, numbered in section order
- `2 QGIS/`
  - `1_boundary/project_boundary.shp` – boundary a bit larger than the campus (4.06 km², RD New)
  - `2_osm_raw/` – unchanged OSM downloads (`osm_lines_raw.gpkg`: 1,191 highway lines, 117 fields; `osm_amenity_raw.gpkg`), `roads_clipped.gpkg`, `roads_buffered_all.gpkg`, OSMnx cache
  - `3_shapefiles/` – `parking.shp` (146 polygons) and `roads_main/local/service/cycle/foot.shp` (buffered, dissolved per group)
  - `buffer_summary.csv` – ways, width and area per highway type; `ex4_log.txt` – run log
  - `ex4_qgis_layout_roads.png`, `UT_campus_roads.qgz` – QGIS layout and project
- `3 Blender/`
  - `UT_campus_road_network.blend` / `.fbx` (Forward X, Up Z) – 0.3 m slabs, Smart UV, normals outward
  - `render_roads_with_3dbag.png`, `render_roads_top.png`, `ex4_blender_log.json`

## Deviations from the tutorial
1. overpass-api.de (behind QuickOSM) returned "502, at capacity" on 15 Dec, so OSMnx used the mirror `maps.mail.ru/osm/tools/overpass/api`. Same OSM data.
2. Widths come from one table per `highway` type (half-width buffers, flat caps) instead of selecting roads by hand: primary 9 m, secondary 7.5, tertiary 6.5, residential/unclassified 5.5, living street 5, busway 6.5, service 4, cycleway/track 3, footway/path/steps 2, pedestrian 4. `construction` and `platform` were left out.
3. Buffers were dissolved per group so overlapping junctions do not create internal faces.

## Georeference
Same origin as Exercise 1: add X = 256084.278, Y = 473560.191 for RD New. Road tops are at Z = 31.0 − 36.667 = −5.667 (ground ≈ 31 m NAP), so they line up with the Exercise 1 3DBAG model and the Exercise 3 building in Twinmotion.

## Road widths measured (16 Dec 2026)
Measured in QGIS (Measure Line, Esri World Imagery), one sample per type: primary 3.7 m per one-way carriageway (model: 9.0), busway 7.4 (6.5), tertiary 8.1 (6.5), residential 5.6 (5.5), service 5.4 (4.0), cycleway 3.3 (3.0). See `2 QGIS/road_width_measurements_16dec.csv`. The roads were rebuilt with these widths (`ex4_osm_roads.py`, then `ex4_blender.py`), and the new FBX was reimported in Twinmotion. Types that were not measured keep the estimates. The old files are in `_to_delete/estimated_widths_15dec/`.
