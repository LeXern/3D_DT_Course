# Exercises – Answer Sheet

**Student name:** Sachin Ravi (S-3563545)
**Date:** 16 December 2026

## Chosen track

- [x] **Track A – no programming:** the 5 initial exercises
- [x] **Track B – advanced (programming needed):** cross-domain digital twin and sensor data integration
- [x] **Bonus:** I completed both tracks

> **How I worked.** I am a GeoAI (M-GEO) student and I work a lot in code. I tried some steps with scripts, and some by manually using the software. An AI assistant (Claude) helped me: it assisted in writing and running scripts with me, while I followed and made the decisions. The results were checked in the software itself. Scripts make every step repeatable: for example, I could rerun Exercise 8 and check that my numbers match the reference run exactly. When a step was done differently from the tutorial, the reflection says so and why. The Track A files (models, shapefiles, scripts, logs and a README with the exact steps per exercise) are in [`figures/track-a/files/`](figures/track-a/files/).

---

## Track A – no programming

### Exercise A1: Visualising existing data from AHN and 3DBAG

**Result**

![3DBAG LoD2.2 buildings of the UT campus, combined in Blender](figures/track-a/a1_3dbag_campus_lod22.jpg)

![AHN3 DSM heightmap of the campus crop](figures/track-a/a1_ahn_heightmap.jpg)

![Blender 5.3 window with UT_campus_3DBAG_LoD22.blend open (screenshot taken 16 Dec 2026)](figures/track-a/a1_blender_window.jpg)

![Section 4 in TerreSculptor 4.8: the campus crop after Invert, Crop and Resample to 2017 × 4033 (terrain height 1.99 m)](figures/track-a/a1_terresculptor_window.jpg)

![Left: the TerreSculptor export, made exactly as in the tutorial. Right: my scripted heightmap. Both with stretched contrast (1–99 %). The TerreSculptor version is almost all flat white; only the missing-data holes show](figures/track-a/a1_terresculptor_vs_scripted.png)

Output: two 3DBAG tiles (8-960-664, 8-968-664, LoD2.2, 3,058 buildings) combined into one [`UT_campus_3DBAG_LoD22.blend`](figures/track-a/files/ex1/buildings/UT_campus_3DBAG_LoD22.blend) / [OBJ](figures/track-a/files/ex1/buildings/UT_campus_3DBAG_LoD22_combined.obj); AHN3 DSM tile R_34FN2 cropped to the campus and saved as a [16-bit heightmap](figures/track-a/files/ex1/terrain/UT_campus_DSM_heightmap_2017x4033_16bit.png) (the [TerreSculptor export](figures/track-a/files/ex1/terrain/UT_campus_DSM_heightmap_2017x4033_TerreSculptor.png) is kept for comparison). Files and scripts: [`files/ex1/`](figures/track-a/files/ex1/). The raw AHN tile (490 MB) and 3DBAG tiles are not included; they can be downloaded again from AHN and 3dbag.nl.

**Reflection**

- **What did you do?**
  Downloaded the AHN3 DSM tile for the campus and two 3DBAG OBJ tiles, then I cropped the DSM to the campus and exported it as a heightmap. In Blender 5.3, I imported the 3DBAG buildings, joined them, moved them to the origin and exported them as one OBJ. First, I did the TerreSculptor step (crop and export) with a short Python script and later installed TerreSculptor 4.8 (demo mode) and did Section 4 manually, exactly as written: import, spacing 50/50/50, Invert, Crop (left 0, top 500, 2000 × 4000), height spacing 4 (terrain height 1.99 m), Unreal Engine sizes, Resample to 2017 × 4033, and export as a 16-bit PNG.
- **What did you struggle with, and how did you solve it?**
  (1) After "move to origin", the model was still about 246 m × 175 m away from the origin. The reason: RD coordinates are large (about 256,000 m), and Blender's 32-bit numbers are not precise enough for them. I moved the model with a more precise (double-precision) mean and wrote down the offset (X 256084.278, Y 473560.191, Z 36.667), so I can put the model back in its real place later. (2) "Separate by Loose Parts" removed the BAG building IDs: 3,058 named buildings became 3,381 pieces without names. Importing with *Split by Object* keeps one object per building, with its ID. A twin needs these IDs to link data to buildings. (3) The AHN tile is a DSM, so it already contains the buildings. If you put 3DBAG on top, every building is there twice. A DTM is the better ground. (4) TerreSculptor did not give a usable heightmap for this tile. AHN marks missing pixels (4 % here) with a very large value (3.4×10³⁸). TerreSculptor includes this value in the height range, so in the export 95 % of the pixels are pure white and the real terrain (25–92 m NAP) becomes one flat level. The Invert step only makes the preview look normal. Ticking "Fill voids" at import did not help. So I keep the TerreSculptor export only for comparison (its correlation with my heightmap is 0.09). In A5 I used my scripted heightmap, where missing pixels are filled with the nearest valid height.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Very useful. 3DBAG and AHN are the 3D context of my campus PM2.5 twin. In the final I will use them in a different form: 3DBAG as 3D Tiles in CesiumJS, the AHN **DTM** (not the DSM) to change the NAP heights of the UAV profiles into heights above the ground, and DSM − DTM as a tree layer to check that sensor nodes and the drone are clear of trees. The lessons about building IDs and georeferencing apply directly.

### Exercise A2: Making a 2D building plot in QGIS and exporting it to Blender

**Result**

![Steps 4–7 in QGIS: outline, buffer, difference, water connector](figures/track-a/a2_qgis_plot_steps.jpg)

![The plot imported in Blender (top view, with the first reference image made from AHN and 3DBAG)](figures/track-a/a2_blender_top_view.jpg)

![QGIS 3.44.7 window with New_building_plot_Horst.qgs open (screenshot taken 16 Dec 2026)](figures/track-a/a2_qgis_window.jpg)

![Blender 5.3 window with New_building_plot_Horst.blend open, top view, with the first reference image (screenshot taken 16 Dec 2026)](figures/track-a/a2_blender_window.jpg)

![Section 5, step 10: OpenStreetMap exported from QGIS (Export Map to Image), used as the reference image under the plot in Blender](figures/track-a/a2_blender_osm_reference.jpg)

Output: [`New_building_plot_Horst.qgs`](figures/track-a/files/ex2/qgis/New_building_plot_Horst.qgs) (RD New), shapefiles `New_building_outline`, `Building`, `Water`, and [the Blender file](figures/track-a/files/ex2/blender/New_building_plot_Horst.blend) with both meshes and the OpenStreetMap reference image next to it. Files and scripts: [`files/ex2/`](figures/track-a/files/ex2/).

**Reflection**

- **What did you do?**
  Drew a plot on the open field north of parking P3 and the Horst pond: a long hexagon of 136 × 60 m. A −14 m buffer gave the courtyard, the difference gave the building ring, and an 8 m wide channel connects the courtyard to the pond. I exported the shapefiles and imported them into Blender (Knife Project, Merge by Distance).
- **What did you struggle with, and how did you solve it?**
  The tutorial's −20 m buffer would leave a courtyard only 20 m wide in a 60 m plot, so I used −14 m to give it a slightly more realistic building depth. My first DSM crop showed the wrong area (east of the campus). I checked the location against OSM and 3DBAG footprints and made the crop again. Knife Project needs an open 3D viewport, which a script does not have, so in the script I did the same cut with a 2D line intersection. A script wrote the `.qgs` project, so I opened it in QGIS 3.44.7 to check it. All six layers load, but QGIS did not read the project CRS (the map showed "No CRS"), so I set it to EPSG:28992 in Project Properties and saved the project. For the reference image (step 10) I first made an image from AHN and 3DBAG and later made it as the tutorial does: in QGIS I showed only the OpenStreetMap layer and used Project → Import/Export → Export Map to Image for the area 255420–255900 × 473260–473620 (480 × 360 m). In Blender, I replaced the old image with it (Image → Replace). I did not scale it by eye with S and G, because I know the exact size of the image. The water channel now ends exactly at the Horst pond.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Partly. I do not design buildings, but I need the same QGIS steps (buffer, difference, RD New, shapefile or GeoPackage export) to make the outline of the campaign site, the buffer around the bike loop and the road-segment blocks for validation.

### Exercise A3: Creating a 3D building in Blender

**Result**

![The building, aerial view from the south-east](figures/track-a/a3_building_aerial.jpg)

![North entrance and higher block](figures/track-a/a3_building_entrance.jpg)

![Blender 5.3 window with New_building_Horst_3D.blend open (screenshot taken 16 Dec 2026)](figures/track-a/a3_blender_window.jpg)

Output: [`New_building_Horst_3D.blend`](figures/track-a/files/ex3/New_building_Horst_3D.blend) and [`New_building_Horst_3D.fbx`](figures/track-a/files/ex3/New_building_Horst_3D.fbx) (Z up). Files and scripts: [`files/ex3/`](figures/track-a/files/ex3/).

**Reflection**

- **What did you do?**
  On the A2 plot, I extruded a ground floor and three more floors (16 m). I made one wing two floors higher (24 m) and left an open passage of 8 × 4 m where the water leaves the courtyard. Then, I added 830 inset windows, a glass entrance and eight materials. Then I checked the model and exported it to FBX.
- **What did you struggle with, and how did you solve it?**
  The extrusions left 41 loose edges inside the model. *Merge by Distance* does not remove them, but *Delete Loose* does. Some normals pointed inwards until I used *Recalculate Outside*. For the passage I did not use the tutorial's "Dissolve Orthogonal Edges", because it creates double vertices. Instead, I left the passage face out of the extrusion, which gives the same shape without errors. Final check: one closed (manifold) shell, all normals point outwards, and the FBX imports again with the same vertices and materials.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Not much for modelling: my twin needs existing objects, not new ones. But it showed me the cost of detail. This one building took hours at about LoD3. That is only worth it when the user's question needs facade detail. My question does not: at my site the trees matter more than the buildings. That is why my plan uses 3DBAG LoD1.2 and a tree-height model from AHN.

### Exercise A4: Creating a 3D road network from OSM data

**Result**

![QGIS layout: OSM roads buffered by type (first version, with my estimated widths)](figures/track-a/a4_qgis_layout_roads.jpg)

![The 0.3 m road slabs in Blender with the 3DBAG campus from A1 (first version, with my estimated widths; the A5 video frames show the roads with measured widths)](figures/track-a/a4_roads_3d_with_3dbag.jpg)

![Measuring road widths on aerial imagery in QGIS: the Hengelosebaan busway, 7.4 m](figures/track-a/a4_qgis_width_measurement.jpg)

| Road type | Where I measured | Measured width, used in the model (m) | My first estimate (m) |
|---|---|---|---|
| primary | Hengelosestraat, one of its two one-way roads | 3.7 | 9.0 |
| busway | Hengelosebaan | 7.4 | 6.5 |
| tertiary | Horstlindelaan | 8.1 | 6.5 |
| residential | De Zul | 5.6 | 5.5 |
| service | parking aisle | 5.4 | 4.0 |
| cycleway | Hengelosestraat cycle path | 3.3 | 3.0 |

Measured with the QGIS Measure Line tool on Esri World Imagery, one place per type. The cycleway width comes from a colour profile across the red path, scaled with the Measure Line tool (3.0–3.7 m, middle value 3.3 m). Not measured (estimates kept): unclassified 5.5 m, living street 5 m, track 3 m, pedestrian 4 m, footway, path and steps 2 m.

Code: [`figures/track-a/code/ex4/`](figures/track-a/code/ex4/). Output: `project_boundary.shp`, `parking.shp`, `roads_main/local/service/cycle/foot.shp` (RD New, in [`files/ex4/qgis/`](figures/track-a/files/ex4/qgis/)), [`UT_campus_road_network.blend`](figures/track-a/files/ex4/blender/UT_campus_road_network.blend) and [`.fbx`](figures/track-a/files/ex4/blender/UT_campus_road_network.fbx) (X forward, Z up), all with the measured widths.

**Reflection**

- **What did you do?**
  I drew a boundary a bit larger than the campus (4.1 km²) and downloaded the OSM data inside it: 1,191 road lines with 117 fields and 159 parking features. I kept 146 parking polygons, clipped the lines to the boundary and reprojected them to RD New **before** buffering, so that distances are in metres. Then I buffered each road type by half its width (flat ends). I measured the widths on aerial imagery in QGIS with the Measure Line tool (table above). In Blender every layer became a 0.3 m thick slab with Smart UV and outward normals, and I exported it as FBX.
- **What did you struggle with, and how did you solve it?**
  The main Overpass server (used by QuickOSM) kept answering "502, at capacity", so I used a public Overpass mirror. It gives the same OSM data. Instead of selecting each road type by hand, I used one width table per `highway` type. This also writes down my assumptions. Two types (construction, platform) got no width on purpose. Buffers overlap at junctions and gave faces inside the slabs, so I dissolved each road group before the export. I placed the slabs with the A1 origin (X 256084.278, Y 473560.191) and the ground at about 31 m NAP, so the roads and the 3DBAG buildings line up in Twinmotion. My first widths were estimates. When I measured them (one place per type, on Esri World Imagery, see `road_width_measurements_16dec.csv`), residential roads and cycleways were close to my estimates, and tertiary, busway and service roads were 1–1.6 m wider. The primary road was the big error: OSM draws Hengelosestraat as two one-way roads, each 3.7 m wide, and my estimate gave each of them 9 m. I rebuilt the roads with the measured widths. The primary roads now cover 1.3 ha instead of 3.2 ha. I did not measure unclassified roads, footways and paths, because the places I looked at were under trees, so I kept the estimates for them. BGT road polygons would be even more accurate.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Partly. In my twin, 3D roads are only background. But I need the OSM cycle paths and the buffer method to cut the bike loop into **road-segment blocks** for validation (indicator I1). Measuring the widths also showed me that OSM lines need checking before I use them. The OSM licence (ODbL: give credit and share alike) is now in my data list.

### Exercise A5: Using Twinmotion to visualise data

**Result**

![Twinmotion 2027.1 window with the scene and the road materials in world-space UVs (screenshot taken 16 Dec 2026, before the road widths were measured)](figures/track-a/a5_twinmotion_window.jpg)

![Video frame: the new building from A2/A3 on its plot, with the A4 roads (measured widths) and the A1 3DBAG buildings](figures/track-a/a5_video_building.jpg)

![Video frame: low flight over the campus](figures/track-a/a5_video_oblique.jpg)

Video (30 s, here made smaller to 720p): [a5_twinmotion_video_720p.mp4](figures/track-a/a5_twinmotion_video_720p.mp4). The full 1080p export (149 MB) and the project `UT_campus_Twinmotion.tm` (153 MB) are not in the repository, because GitHub does not accept files over 100 MB. Settings and positions: [`files/ex5/README.md`](figures/track-a/files/ex5/README.md).

Output: one Twinmotion scene with the A1 AHN heightmap as landscape, the A1 3DBAG LoD2.2 buildings, the A4 roads (measured widths) and the A3 building, all with library materials. It also has water in the courtyard, a bicycle path with riders, birch trees and benches, and a 30 s video with 9 keyframes (overview → the new building → a low flight → top view).

**Reflection**

- **What did you do?**
  In Twinmotion 2027.1 I imported the A1 heightmap as a landscape (largest dimension 2000 m, the real size of my 1 × 2 km crop; amplitude 2 m as in the tutorial). Then I imported the A4 roads (FBX), the A1 3DBAG buildings (OBJ) and the A3 building (FBX). I gave the six road groups library materials: asphalt for main, local and service roads, a red surface for cycle paths (as in the Netherlands), and paving for footpaths and parking. The 3DBAG roofs and walls got Roof covering 24 and Plaster coating 04. My own building got a material per slot: bare concrete for the plinth, clean brick for the facade, brushed aluminium for the frames, tower cladding and coping, Roof covering 02 for the roof, and a metal (Aluminium siding 03) for the glass. The tutorial suggests a metal for glass because the building has no interior. I added water in the courtyard (Section 6). For Section 8, I added a bicycle path with moving riders along the road north of the building, some birch trees and two benches. I checked that the horizon backdrop was off and turned on autosave every 15 minutes (Section 2). After I measured the road widths in A4, I reimported the new road FBX (the materials stayed). Then I made a video with nine keyframes and exported it as MP4. The AI assistant (Claude) also helped here, by controlling Twinmotion on my laptop.
- **What did you struggle with, and how did you solve it?**
  The tutorial places each model by eye on a map. I placed them with the offsets I wrote down in A1–A4: the roads and 3DBAG use the A1 origin, the building uses the A2 origin (−439.28 m, +88.19 m from it; Twinmotion's Y axis points the other way from Blender's), and the landscape is centred on its crop centre (−584.28 m, −189.81 m). Everything lined up without moving it by hand. I checked it against parking P3 next to the plot, and the plot sits on the open field in the AHN data. This shows why it was useful to write down the offsets in A1. The OBJ came in 100 times too small and lying on its side (Twinmotion read metres as centimetres and kept the OBJ's Y-up axis), so it needed a scale of 10000 % and a 90° rotation. The FBX files did not have this problem. The heights needed one offset: the A1 and A4 models are at NAP − 36.667 m, so I raised them by 6.667 m to sit about 1 m above the flat landscape. Library materials must be downloaded first; only then can you drag them onto a material. The tutorial fixes a texture that is too large with the scale slider. My roads were unwrapped with Smart UV in Blender, which puts a whole road group (kilometres of road) into one texture tile, so the texture was stretched over hundreds of metres. I set the six road materials to world-space triplanar mapping, which gives the texture the same real size everywhere. At scale 1.0 the tiles were tiny and the roads looked flat, so I used scales of 30–50 (tiles of about 1–2 m) and 25–30 for roofs and walls. The DSM heightmap is not a good terrain: with 2 m amplitude, trees and buildings become low bumps, and outside the 1 × 2 km crop there is only the default ground. A sand-coloured area east of the building was the base Starting Ground showing through where the AHN terrain is lower than it. Moving the base down from Z −1.1 to −5 m fixed this. The Dig brush did not lower the ground in the courtyard in my tests, so I could not dig the courtyard as in Section 6.4–6.7. Instead, I made a copy of Starting Ground the size of the courtyard (105 × 35 m, rotated 8° to match the building), gave it the River 01 material and set it just above the ground. The walls hide its edges, so from outside it looks the same, but there is no dug basin and no channel to a pond. The vegetation and terrain paint brushes did not work for me either, so I placed single trees and did not paint the terrain.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Not as the twin itself: my twin must serve live data through OGC API – Features and a CesiumJS viewer, and Twinmotion cannot do that. It is useful for communication. A short flight over the campus, the bike loop and the sensor and drone positions is a good start for my presentation. The alignment lesson also applies to CesiumJS: all data must share one georeference, and the ground should be an AHN **DTM**, not a DSM.

---

## Track B – advanced

### Exercise B1: Cross-domain digital twin

**Result**

![QGIS print layout: rooftop PV potential per building in Twekkelerveld](figures/track-b/b1_qgis_layout_pv.jpg)

Code: [`figures/track-b/code/ex8_twin_twekkelerveld/`](figures/track-b/code/ex8_twin_twekkelerveld/). Outputs: `twin_twekkelerveld.gpkg` (layers boundary, buildings, vbo_points, bus_stops, charge_points), [`area_manifest.json`](figures/track-b/b1_area_manifest.json), [`columns_provenance.csv`](figures/track-b/b1_columns_provenance.csv), [`figures_of_record.json`](figures/track-b/b1_figures_of_record.json), [run log](figures/track-b/b1_run_log.txt).

| Figure of record | My run | Reference run |
| --- | --- | --- |
| Buildings in use | 2,571 | 2,571 |
| Dwellings counted (CBS stock 2,351) | 2,385 | 2,385 |
| 3D BAG match | 87.5 % | 87.5 % |
| PV yield (PVGIS 5.3) | 1,007 kWh/kWp | 1,007 kWh/kWp |
| PV potential, all roofs | 12.722 GWh/yr | 12.722 GWh/yr |
| Tree canopy cover | 8.5 % | 8.5 % |
| Bus stops / chargers (OSM) | 34 / 7 | 34 / 7 |

**Reflection**

- **What did you do?**
  I built the small neighbourhood twin of Twekkelerveld from open data only: the boundary and statistics from CBS (OGC API Features), buildings and units from the BAG WFS, heights and roofs from the 3D BAG WFS, a tree-height model from AHN DSM − DTM (WCS), PV yield from PVGIS, and bus stops and chargers from OSM. All data are linked through one key, the BAG `pand_id`, in RD New. I completed the TODOs (representative-point filter, removing the `NL.IMBAG.Pand.` prefix, combining roof parts, the canopy condition, OSM tags, the two missing provenance rows), filled in the licences in the manifest, and ran parts 0–6 in a virtual environment on my laptop.
- **What did you struggle with, and how did you solve it?**
  (1) The scripts are only printed in the PDFs, so they had to be rebuilt from the listings (with help from the AI assistant). I checked them by comparing my numbers with the reference run. They match exactly. (2) The Overpass server was full, so part 5 stopped until I pointed OSMnx at a mirror server. (3) The main idea: the 3D BAG layer has **one row per roof part** (9,344 parts for 3,804 buildings). If you add up per-building values such as roof area, you count them twice. So these values are taken once ("first"), and only the highest part uses "max". The check "17.5 ha of roof on 84.6 ha of land" finds this mistake. (4) Of the 33 columns, 15 are modelled, 11 derived, 6 registered, 1 assumed and **0 measured**. This is the real picture of an open-data twin: a planner gets estimates, not measurements.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Very useful. I will reuse its structure: a manifest with all knowledge about the area, saved raw downloads, the source of every column, and "figures of record" as the only source for numbers in my report and presentation. My PM2.5 twin is the opposite of Twekkelerveld: it is built on **measured** values (static, bike and UAV sensors). I will keep the kriging values and their uncertainty clearly separate from the measurements. This exercise showed that this separation makes a twin trustworthy.

**Part 7 answers (the part the workbook asks to hand in)**

- **Question 18 – where is area knowledge written down?** Almost all of it is in `area_manifest.json` (boundary, codes, CBS figures, assumptions, sources). Some is outside it: the buurt code `BU01530301` is written in `01_area.py` (the manifest is made from it), the output name `twin_twekkelerveld.gpkg` is in `twin_utils.py`, the CBS year (`wijken-en-buurten-2024`) is in the service URL in `twin_utils.py`, and the licences I typed into the manifest are overwritten when parts 1 and 3 run again. The saved downloads in `data/raw` also belong to one area, but `01_area.py` refuses saved data from another buurt. For Aadorp (Almelo) I would move the buurt code and the output name into the manifest (or a command-line argument), look up Aadorp's code in the CBS table, empty `data/raw`, enter the licences again, and check if the assumptions still fit a village with mostly sloped roofs and owner-occupied houses (usable roof share for PV, CBS averages per dwelling).
- **Question 19 – classes of the 33 columns.** 6 registered, 0 measured, 15 modelled, 11 derived, 1 assumed (see point 4 above). A planner gets estimates based on registers, not measurements, so every number used for a decision should show its class and its assumption.
- **Question 20 – one validation with open data.** The modelled gas use per building (CBS average per dwelling × number of dwellings) can be compared with the measured yearly gas use per postcode range. Dutch grid operators publish this as open small-consumption data. I would add up the modelled values per postcode range, join them to the measured values, and report the error per range and for the whole buurt in `figures_of_record.json`. Ranges with large errors show where the "average dwelling" assumption is wrong, for example in blocks with many small rental flats.

### Exercise B2: Sensor data integration

**Result**

![The Enschede temperature twin served by FastAPI: sensor panel and map](figures/track-b/b2_sensor_twin_page.jpg)

Output: [response of my own `/api/twin` endpoint](figures/track-b/b2_api_twin_response.json). Code: [`figures/track-b/code/ex9_enschede_sensor_twin/`](figures/track-b/code/ex9_enschede_sensor_twin/) (`main.py`, `config.json`, `static/`) (RIVM Samen Meten box SMC_19460, temperature datastream 55965).

**Sections 15 and 16 (experiments and a second sensor)**

![Section 15: threshold set to 5 °C and stale_hours to 0 – the same 7.3 °C reading is now "Above teaching threshold" and labelled old](figures/track-b/b2_section15_threshold_stale.jpg)

![Section 16: the same code switched to OHN_tw-5004 (Thing 12337, datastream 56014) – a recent observation, 10.6 °C at 11:00 UTC](figures/track-b/b2_section16_ohn_tw5004.jpg)

In Section 15 I changed the browser refresh to 30 s, the time between requests to the source to 600 s, the threshold to 5 °C and `stale_hours` to 0. I restarted the app and then set all four values back. Only the interpretation changed (label and colour), never the measurement. In Section 16 I pointed `config.json` at the Ohnics box OHN_tw-5004 on campus. The marker, the sensor type (DS18B20) and the reading changed without any change to the code, and the observation was recent. Checkpoint Task 1: the app works with any SensorThings temperature datastream, because everything that identifies the source (Thing ID, Datastream ID) is in `config.json`, and the backend checks the unit, property and location instead of assuming them. To connect another box, you change those two IDs (and, for long-term use, `twin_id` in `main.py`). Afterwards I set the original SMC_19460 settings back, so the files match the result above.

**Reflection**

- **What did you do?**
  I built the whole chain from the workbook. A Python FastAPI backend reads the Thing, the Datastream and the last 24 Observations from the RIVM Samen Meten SensorThings API. It checks them (right Thing, temperature, °C, point location, numbers, time zone), keeps the answer for 5 minutes (cache) and serves one simple JSON at `/api/twin`. A web page (HTML, CSS, JavaScript, Leaflet) asks my API every minute and shows the latest value, the observation time, a map and the history table.
- **What did you struggle with, and how did you solve it?**
  The fixed package versions installed without problems in a new environment. The interesting part was the data. When I ran it on 15 Dec, the sensor's newest observation was from **10 Dec 03:00 UTC (138 hours old)**, and the history had gaps (for example no values between 9 Dec 04:00 and 15:00). The twin did what it should: it said "Last source request succeeded · Old observation" and made the panel border brown, instead of showing a 5-day-old 7.3 °C as the current value. A successful API call does not mean the data is new; the twin must check both. Code copied from the PDF listings needs careful checks of indentation and line breaks.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Directly. My thesis reference station (NL10821) and the Ohnics OHN-2 boxes are on the same Samen Meten SensorThings API, so this backend is the starting point for my live layer (F2) and indicator I8. I will change the measured property from `temp` to PM2.5, add the openSenseMap nodes, and publish the result through OGC API – Features instead of my own endpoint. The check for old data (observation age, source status, threshold) goes straight into my design, because low-cost nodes on LoRa also stop sending sometimes.
