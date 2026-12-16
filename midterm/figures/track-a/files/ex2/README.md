# Exercise 2 – Making a 2D building plot in QGIS and exporting it to Blender

Status (6 Dec 2026): Sections 2–5 done. The building plot is north of the Horst complex, on the open field above parking P3.
The Overview says no deliverable is required, but files should be saved and kept organised. Everything is in this folder.

## Folder layout
- `0 Instructions/` – the 5 tutorial PDFs, numbered in section order
- `1 Data/` – `AHN3_DSM_Horst_x255000-256000_y472800-473800.tif`: 1 × 1 km crop of the AHN3 DSM (0.5 m, RD New, NoData = −9999), cut from `R_34FN2.TIF` in Exercise 1
- `2 QGIS/`
  - `New_building_plot_Horst.qgs` – QGIS project: CRS RD New (EPSG:28992), ellipsoid Bessel 1841, OpenStreetMap XYZ, all layers below. Snapping is on and set to vertex and segment, with topological editing.
  - `New_building_outline.shp` – the polygon from Step 4 (6 vertices)
  - `Building.shp` – the Step 6 Difference (building ring)
  - `Water.shp` – the Step 5 Buffered courtyard plus the Step 7 connector to the Horst pond (2 features)
  - `section3_steps_4-7.png` – figure of Steps 4–7
  - the scripts that made these files
- `3 Blender/`
  - `New_building_plot_Horst.blend` – Blender 5.3 file with the Building and Water objects and a reference image. The image is packed into the file and can't be selected.
  - `reference_OSM_Horst_x255420-255900_y473260-473620.png` + `.pgw` – the reference image now used in Blender (16 Dec): the OpenStreetMap layer exported from QGIS with Project → Import/Export → Export Map to Image, extent 255420–255900 × 473260–473620, 3357 × 2520 px (0.143 m). Replaced in Blender via Image → Replace; not packed, so keep it next to the .blend.
  - `reference_Horst_north_…png` + `.pgw` – the earlier reference image (AHN3 hillshade, water, 3DBAG footprints, P3), kept for comparison.
  - `check_mesh_top_view.png`, `render_top_view.png` – checks of the final meshes
  - `section5_blender.py`, `section5_log.txt` – the Section 5 steps and what they reported
- `_to_delete/` – a DSM crop of the wrong area (residential Enschede east of campus). You can delete it.

## The design
| | |
|---|---|
| Location | open field north of parking P3 and the Horst pond, centre RD (255645, 473472), long axis rotated −12° to follow the field and P3 |
| Step 4 outline | elongated hexagon 136 × 60 m, 7 200 m² |
| Step 5 buffer | **−14 m** (flat cap, miter join) → courtyard 3 063 m², about 32 m wide |
| Step 6 building | ring 14 m deep, 4 137 m², 6 wings, so Step 8 in Blender is 6 edge pairs |
| Step 7 connector | 8 m wide, ~94 m long. It runs from the south side of the courtyard, under the south wing, across P3 and the tree belt, into the Horst pond (687 m²) |
| Blender result | Building: 12 → 16 vertices, 8 faces after Knife Project. Water: 12 → 10 vertices after Merge by Distance, 2 faces |

The tutorial's −20 m example would leave a courtyard only ~20 m wide in a 60 m wide plot. 14 m keeps the wings at a normal depth for a daylit office building.

## Georeference you need later
Blender coordinates are local. **Add X = 255645, Y = 473472** (RD New) to get real coordinates. These values are also stored the way BlenderGIS stores them, in the scene properties `crs = EPSG:28992`, `crsx` and `crsy`, so BlenderGIS recognises the georeference.
Z = 0 is not NAP. The ground in the plot is about 30–31.5 m NAP (DSM p10–p90).
**To place the plot in the Exercise 1 model** (origin 256084.278, 473560.191, 36.667), move it by
**X −439.278, Y −88.191**. Set Z to about **−6.0** so the plot sits on the ground (31 m NAP − 36.667).

## Things that differ from, or go beyond, the tutorial
1. **Done with scripts, not by clicking.** Every step is in the scripts, in tutorial order. Three things are replicated rather than run with the real tool:
   - **BlenderGIS import:** each ring becomes its own face, which matches the "two faces" in Section 5 Step 7.
   - **Knife Project:** it needs an open 3D viewport. The water outline was projected straight down and cut into the faces it crosses, which gives the same result: 2 new edges across the south wing.
   - **The `.qgs` file:** it was written as XML and has **not been opened in QGIS yet**. Open it once and check that all 6 layers load.
2. **Step 7's snapping tip is not enough on its own.** With snapping set to Vertex only, the connector's corners can snap only to the courtyard's *corners*. A connector that meets the courtyard in the *middle* of an edge needs **Vertex and Segment** snapping plus **Topological editing**, so that QGIS also adds the two vertices to the courtyard ring (here it goes from 6 to 8 vertices). Without them, Blender's Merge by Distance has nothing to merge, and you are left with a T-junction that you have to fix with Merge At Last.
3. **The order of Steps 6 and 7 is what makes the water "pass under" the building.** The connector is added *after* the Difference, so the ring stays closed. In reality this would be a culvert. It is ~94 m long and also crosses P3 and the tree belt.
4. **The reference image is placed by its coordinates, not by hand.** The tutorial drags in an image without georeferencing and lines it up with S and G, which is only accurate to a few metres. Here the image extent is known (480 × 360 m), so the image empty is set to exactly that size and location. The first image was made from AHN3 + 3DBAG (the same data as Exercise 1), with the OSM outline of P3 added. It was later replaced by the OpenStreetMap export from QGIS, as in the tutorial.
5. **Check the site on current imagery.** OSM tags the area as parking P3, but the AHN3 DSM (flown 2014–2019) shows a mostly empty, flat surface there with no cars. The field is open grass; 6 % of the footprint is more than 1.5 m above ground, mostly a few single trees along the southern edge.
6. **Areas are planar RD values.** The Bessel ellipsoid in the project only changes QGIS's ellipsoidal measurements, and only by a fraction of a percent here.

## Where the location came from
The Horst pond, parking P3 and the land use come from OpenStreetMap (Overpass API, 6 Dec 2026). They were projected to RD with the RD polynomial approximation, accurate to about 1 m, and line up with the AHN water (NoData). The OSM outlines that were used are in `2 QGIS/osm_reference_features.py`.
