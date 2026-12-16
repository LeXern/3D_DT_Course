# Exercises – Answer Sheet

**Student name:** Sachin Ravi (S-3563545)
**Date:** 16 December 2026

## Chosen track

- [x] **Track A – no programming:** the 5 initial exercises
- [x] **Track B – advanced (programming needed):** cross-domain digital twin and sensor data integration
- [x] **Bonus:** I completed both tracks

> **How I worked (honest note).** As a GeoAI (M-GEO) student who works in code, I chose a scripted workflow for most steps instead of clicking, with help from an AI assistant (Claude), and checked the results in the software myself (Blender, QGIS 3.44, the browser). Track A does not forbid code, and for a digital twin, reproducibility matters: every step can be re-run and checked, which is how I could confirm that my Exercise 8 run matches the reference run exactly. Where a step was done differently from the tutorial, the reflection says so. Each exercise folder also has a README with the exact steps, logs and deviations.

---

## Track A – no programming

### Exercise A1: Visualising existing data from AHN and 3DBAG

**Result**

![3DBAG LoD2.2 buildings of the UT campus, combined in Blender](figures/track-a/a1_3dbag_campus_lod22.jpg)

![AHN3 DSM heightmap of the campus crop](figures/track-a/a1_ahn_heightmap.jpg)

![Blender 5.3 window with UT_campus_3DBAG_LoD22.blend open (screenshot taken 16 Dec 2026)](figures/track-a/a1_blender_window.jpg)

![Section 4 redone in TerreSculptor 4.8 on 16 Dec: the campus crop after Invert, Crop and Resample to 2017 × 4033 (terrain height 1.99 m)](figures/track-a/a1_terresculptor_window.jpg)

![Left: TerreSculptor export following the tutorial exactly. Right: my scripted heightmap. Both contrast-stretched (1–99 %). The TerreSculptor version is almost entirely flat white, with only the NoData holes showing](figures/track-a/a1_terresculptor_vs_scripted.png)

Output: two 3DBAG tiles (8-960-664, 8-968-664, LoD2.2, 3,058 buildings) combined into one `UT_campus_3DBAG_LoD22.blend` / OBJ; AHN3 DSM tile R_34FN2 cropped to the campus and saved as a 16-bit heightmap.

**Reflection**

- **What did you do?**
  I downloaded the AHN3 DSM tile for the campus and two 3DBAG OBJ tiles, cropped the DSM to the campus and exported it as a heightmap, then imported, joined and re-centred the 3DBAG buildings in Blender 5.3 and exported them as one OBJ. TerreSculptor was not installed at first, so I did its crop-and-export step with a short Python script. On 16 Dec I installed TerreSculptor 4.8 (demo mode) and redid Section 4 by clicks, exactly as written: import, spacing 50/50/50, Invert, Crop (left 0, top 500, 2000 × 4000), height spacing 4 (terrain height 1.99 m), Unreal Engine sizes, Resample to 2017 × 4033, and export as a 16-bit PNG.
- **What did you struggle with, and how did you solve it?**
  Three things went beyond clicking. (1) After "move to origin" the model was still about 246 m × 175 m off: at RD coordinates (~256,000 m) Blender's 32-bit floats are not precise enough. I re-centred with a double-precision mean and wrote the offset down (X 256084.278, Y 473560.191, Z 36.667) so the model can be georeferenced again. (2) "Separate by Loose Parts" threw away the BAG building IDs (3,058 named buildings became 3,381 unnamed pieces). Importing with *Split by Object* keeps one object per building with its ID, which matters for any twin that wants to attach data to buildings. (3) The AHN tile is a DSM, so it already contains the buildings; putting 3DBAG on top doubles them. A DTM is the right ground. The tutorial's "invert" step was really a NoData problem (4 % of pixels were 3.4×10³⁸). Redoing it in TerreSculptor confirmed this. With the default import, TerreSculptor stretches the height range up to the void value, so 95 % of the exported pixels are pure white and the real 25–92 m NAP terrain collapses to one level. Invert only makes the preview look plausible. Ticking "Fill voids" at import did not remove the voids either. The tutorial-exact export (correlation 0.09 with mine) is kept as evidence, and the scripted heightmap, with voids filled from the nearest valid height, remains the one used in A5.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Very useful: 3DBAG and AHN are exactly the 3D context of my campus PM2.5 twin. In the final I will use them in a different form: 3DBAG as 3D Tiles in CesiumJS, the AHN **DTM** (not the DSM) to turn NAP heights of the UAV profiles into heights above ground, and DSM − DTM as the tree layer for the clearance check of node and drone positions. The lesson about building IDs and georeferencing carries over directly.

### Exercise A2: Making a 2D building plot in QGIS and exporting it to Blender

**Result**

![Steps 4–7 in QGIS: outline, buffer, difference, water connector](figures/track-a/a2_qgis_plot_steps.jpg)

![The plot imported in Blender (top view)](figures/track-a/a2_blender_top_view.jpg)

![QGIS 3.44.7 window with New_building_plot_Horst.qgs open (screenshot taken 16 Dec 2026)](figures/track-a/a2_qgis_window.jpg)

![Blender 5.3 window with New_building_plot_Horst.blend open, top view (screenshot taken 16 Dec 2026)](figures/track-a/a2_blender_window.jpg)

![Section 5, step 10 redone on 16 Dec: OpenStreetMap exported from QGIS (Export Map to Image) as the reference image under the plot in Blender](figures/track-a/a2_blender_osm_reference.jpg)

Output: `New_building_plot_Horst.qgs` (RD New), shapefiles `New_building_outline`, `Building`, `Water`, and the Blender file with both meshes.

**Reflection**

- **What did you do?**
  I designed a plot on the open field north of parking P3 and the Horst pond: an elongated hexagon of 136 × 60 m, a −14 m buffer for a courtyard, the difference as a building ring, and an 8 m water connector to the pond. I exported the shapefiles and brought them into Blender (Knife Project, Merge by Distance).
- **What did you struggle with, and how did you solve it?**
  The tutorial's −20 m buffer would leave a 20 m courtyard in a 60 m plot, so I used −14 m to keep a realistic building depth. My first DSM crop was of the wrong area (east of campus); I checked the location against OSM and 3DBAG footprints and redid it. Knife Project needs an open 3D viewport, which a script does not have, so I reproduced it with a 2D line intersection. Because the `.qgs` was written by a script, I opened it with QGIS 3.44.7 afterwards to check it: it loads with all six layers valid. On 16 Dec, opening it interactively showed that QGIS did not recognise the project CRS the script had written (the map ran with "No CRS"), so I set it to EPSG:28992 in Project Properties and saved the project. For the reference image (step 10) I first used an image built from AHN and 3DBAG, because OpenStreetMap tiles could not be downloaded in the workspace I used. On 16 Dec I redid the step as in the tutorial: in QGIS I showed only the OpenStreetMap layer and used Project → Import/Export → Export Map to Image with the extent 255420–255900 × 473260–473620 (480 × 360 m), then replaced the image in Blender (Image → Replace). Instead of scaling it by eye with S and G, I kept the image at its known extent, and the connector ends exactly at the Horst pond.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Moderately. I am not designing buildings, but the same QGIS operations (buffers, differences, RD New, shapefile/GeoPackage export) are what I need to build the campaign-site outline, the bike-loop buffer and the road-segment validation blocks.

### Exercise A3: Creating a 3D building in Blender

**Result**

![The building, aerial view from the south-east](figures/track-a/a3_building_aerial.jpg)

![North entrance and higher block](figures/track-a/a3_building_entrance.jpg)

![Blender 5.3 window with New_building_Horst_3D.blend open (screenshot taken 16 Dec 2026)](figures/track-a/a3_blender_window.jpg)

Output: `New_building_Horst_3D.blend` and `New_building_Horst_3D.fbx` (Z up).

**Reflection**

- **What did you do?**
  On the A2 plot I extruded a ground floor plus three floors (16 m), raised one wing two more floors (24 m), left an open 8 × 4 m passage where the water leaves the courtyard, added 830 inset windows, a glass entrance and eight materials, then checked and exported to FBX.
- **What did you struggle with, and how did you solve it?**
  Extrusions left 41 loose interior edges that *Merge by Distance* does not remove; *Delete Loose* does. Some normals pointed inwards until *Recalculate Outside*. I avoided the tutorial's "Dissolve Orthogonal Edges" for the passage because it creates double vertices; leaving the passage face out of the extrusion gives the same shape cleanly. Final check: one closed manifold shell, all normals outward, and the FBX re-imports with the same vertices and materials.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Not much as modelling: my twin needs existing objects, not new ones. It did make the LoD trade-off concrete: this one building took hours at roughly LoD3, which is only worth it when the user's question needs facade detail. Mine does not; at my site the trees matter more than the buildings, which is why my plan uses 3DBAG LoD1.2 plus an AHN canopy model.

### Exercise A4: Creating a 3D road network from OSM data

**Result**

![QGIS layout: OSM roads buffered by type](figures/track-a/a4_qgis_layout_roads.jpg)

![The 0.3 m road slabs in Blender, aligned with the 3DBAG campus from A1](figures/track-a/a4_roads_3d_with_3dbag.jpg)

![Measuring road widths on aerial imagery in QGIS (16 Dec): the Hengelosebaan busway, 7.4 m](figures/track-a/a4_qgis_width_measurement.jpg)

| Road type | Example | Measured (m) | Estimate used in the model (m) |
|---|---|---|---|
| primary | Hengelosestraat, one one-way carriageway | 3.7 | 9.0 |
| busway | Hengelosebaan | 7.4 | 6.5 |
| tertiary | Horstlindelaan | 8.1 | 6.5 |
| residential | De Zul | 5.6 | 5.5 |
| service | parking aisle | 5.4 | 4.0 |
| cycleway | Hengelosestraat cycle path | 3.3 | 3.0 |

Code: [`figures/track-a/code/ex4/`](figures/track-a/code/ex4/). Output: `project_boundary.shp`, `parking.shp`, `roads_main/local/service/cycle/foot.shp` (RD New), `UT_campus_road_network.blend` and `.fbx` (X forward, Z up).

**Reflection**

- **What did you do?**
  I drew a boundary slightly larger than the campus (4.1 km²), downloaded the OSM data inside it (1,191 highway lines with 117 fields, 159 parking features), kept 146 parking polygons, clipped the lines, reprojected them to RD New **before** buffering, and buffered each road type with half its width (flat caps): primary 9 m, tertiary 6.5 m, residential/unclassified 5.5 m, service 4 m, cycleway and track 3 m, footway and path 2 m. In Blender every layer became a 0.3 m slab with Smart UV and outward normals, and I exported FBX.
- **What did you struggle with, and how did you solve it?**
  The main Overpass server (behind QuickOSM) answered "502, at capacity" all evening, so I switched to a public Overpass mirror; the result is the same OSM data. Instead of selecting each road by hand with expressions, I used one width table per `highway` type, which is faster and documents my assumptions; two types (construction, platform) got no width on purpose. Overlapping buffers at junctions gave internal faces, so I dissolved each road group before exporting. I also placed the slabs with the A1 origin (X 256084.278, Y 473560.191) and the ground at ≈31 m NAP, so roads and 3DBAG buildings line up for Twinmotion. The widths were first my estimates. On 16 Dec I measured them as the tutorial asks, with the QGIS Measure Line tool on aerial imagery (Esri World Imagery), one sample per type (table above; `road_width_measurements_16dec.csv`). Residential and cycleway roads were close to my estimates, while tertiary, busway and service roads were 1–1.6 m wider. The big error is the primary road: OSM maps Hengelosestraat as two one-way carriageways of 3.7 m each, and I buffered each one by 9 m, so the model makes it far too wide. Unclassified roads, footways and paths are not measured, because I found no clear spot outside the tree cover. The 3D model in A4/A5 still uses the estimates: rebuilding means rerunning the buffer script and the Blender and Twinmotion steps, and I did not do that before the deadline. The `MEASURED` table in the script is ready for that rebuild. BGT road polygons would be more accurate still.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Partly. As 3D geometry, roads are only context in my twin. But the OSM cycle paths and the buffer logic are exactly what I need to cut the bike loop into **road-segment blocks** for validation (indicator I1), and the OSM licence (ODbL, attribution and share-alike) is now in my data inventory.

### Exercise A5: Using Twinmotion to visualise data

**Result**

![Twinmotion 2027.1 window with the scene and the road materials in world-space UVs (screenshot taken 16 Dec 2026)](figures/track-a/a5_twinmotion_window.jpg)

![Video frame: the new building from A2/A3 on its plot, with the A4 roads and the A1 3DBAG buildings](figures/track-a/a5_video_building.jpg)

![Video frame: low pass over the campus](figures/track-a/a5_video_oblique.jpg)

Video (30 s, here re-encoded to 720p): [a5_twinmotion_video_720p.mp4](figures/track-a/a5_twinmotion_video_720p.mp4). The full 1080p export (234 MB) and the project `UT_campus_Twinmotion.tm` are kept locally, as they are too large for GitHub.

Output: one Twinmotion scene with the A1 AHN heightmap as landscape, the A1 3DBAG LoD2.2 buildings, the A4 road network and the A3 building, all with library materials, plus water in the courtyard, a bicycle path with riders, birch trees and benches. It also has a 30 s, 9-keyframe video (overview → the new building → a low pass → top view).

**Reflection**

- **What did you do?**
  In Twinmotion 2027.1 I imported the A1 heightmap as a landscape (largest dimension 2000 m, the true size of my 1 × 2 km crop, amplitude 2 m as in the tutorial), then the A4 roads (FBX), the A1 3DBAG buildings (OBJ) and the A3 building (FBX). I gave the six road classes library materials (asphalt for main, local and service roads, a red surface for cycle paths as in the Netherlands, paving for footpaths and parking). I gave the 3DBAG roofs and walls library materials (Roof covering 24, Plaster coating 04) and gave my own building library materials slot by slot: bare concrete for the plinth and concrete, clean brick for the facade, brushed aluminium for the frames, tower cladding and coping, Roof covering 02 for the roof, and a metal (Aluminium siding 03) for the glass, as the tutorial suggests, because there is no interior behind it. I added water in the courtyard (Section 6), and for Section 8 a bicycle path with moving riders along the road north of the building, a few birch trees and two benches. I turned off the horizon backdrop (it was already off in 2027.1) and turned on autosave every 15 minutes (Section 2). Then I set up a video with nine keyframes and exported it as MP4. Like the other exercises, this was done with an AI assistant (Claude), which this time operated Twinmotion's interface on my laptop.
- **What did you struggle with, and how did you solve it?**
  Instead of moving each model by eye against a map, as the tutorial does, I placed them with the offsets I had written down in A1–A4: the roads and 3DBAG share the A1 origin, the building has the A2 origin (−439.28 m, +88.19 m from it; Twinmotion's Y axis is flipped relative to Blender's), and the landscape is centred on its crop centre (−584.28 m, −189.81 m). Everything then lined up without manual nudging (I checked it against parking P3 next to the plot, and the plot sits on the open field in the AHN data), which shows why writing down the georeference offsets in A1 was worth it. The OBJ came in at 1/100 of its size and lying on its side (Twinmotion read metres as centimetres and kept the OBJ's Y-up), so it needed a scale of 10000 % and a 90° rotation; the FBX files did not. Heights needed one offset: the A1/A4 models are at NAP − 36.667 m, so I raised them by 6.667 m to sit about 1 m above the flattened landscape. Dragging library materials onto the roads first failed through the remote control; after downloading the materials, I dragged them onto the six road materials myself. The tutorial fixes an oversized texture with the scale slider. My roads were unwrapped with Smart UV in Blender, which packs a whole road class (kilometres of road) into one texture tile, so the texture was stretched over hundreds of metres. I switched the six road materials to world-space triplanar mapping, which gives the texture the same real-world size everywhere. At scale 1.0 the tiles were tiny and the roads looked flat, so I set scales of 30–50 (about 1–2 m tiles), and 25–30 for the roofs and walls. The DSM heightmap is a weak terrain: with 2 m amplitude the trees and buildings become low bumps, and outside the 1 × 2 km crop there is only the default ground. The sculpt and paint brushes (Dig, Smooth, vegetation and terrain painting) did not respond to the remote input, and when I tried Dig myself in the courtyard the ground did not visibly lower, so I could not dig the courtyard as in Section 6.4–6.7. A sand-coloured patch east of the building turned out to be the base Starting Ground showing through where the AHN terrain is lower than it; lowering the base from Z −1.1 to −5 m fixed that. Instead, I resized a copy of Starting Ground to the courtyard (105 × 35 m, rotated 8° to match the building), gave it the River 01 material and set it just above the ground. The walls hide its edges, so it looks the same from outside, but there is no dug basin and no connector to a pond. For the same reason, I placed single trees instead of painting vegetation and did not paint the terrain.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Not as the twin itself: my twin has to serve live data through OGC API – Features and a CesiumJS interface, which Twinmotion does not do. It is useful for communication. A short flythrough of the campus, the bike loop and the sensor and drone positions is a good way to open my recorded presentation, and the same alignment lesson applies to CesiumJS: everything must share one georeference, and an AHN **DTM**, not a DSM, should be the ground.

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
  I built the small neighbourhood twin of Twekkelerveld from open data only: the boundary and statistics from CBS (OGC API Features), buildings and units from the BAG WFS, heights and roofs from the 3D BAG WFS, a canopy height model from AHN DSM − DTM (WCS), PV yield from PVGIS and bus stops and chargers from OSM. All domains hang on one spine, the BAG `pand_id`, in RD New. I completed the TODOs (representative-point filter, stripping the `NL.IMBAG.Pand.` prefix, aggregating roof parts, the canopy condition, OSM tags, the two missing provenance rows), filled in the licences in the manifest, and ran parts 0–6 in a virtual environment on my laptop.
- **What did you struggle with, and how did you solve it?**
  (1) The scripts only exist as listings in the PDFs, so I rebuilt them carefully and checked them by comparing my numbers with the reference run; they match exactly. (2) Overpass was at capacity, so part 5 hung until I pointed OSMnx at a mirror. (3) The key conceptual point: the 3D BAG layer has **one row per roof part** (9,344 parts for 3,804 buildings). Summing per-building values such as roof area would double count, so they are taken once ("first") and only the highest part uses "max"; the plausibility check (17.5 ha of roof on 84.6 ha of land) catches the mistake. (4) Of the 33 columns, 15 are modelled, 11 derived, 6 registered, 1 assumed and **0 measured**. That is the honest summary of an open-data twin: a planner gets estimates, not observations.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Very. I will reuse the architecture pattern directly: a manifest that holds all area knowledge, cached raw downloads, provenance per column, and "figures of record" as the only source for numbers in my report and presentation. My PM2.5 twin is the opposite case to Twekkelerveld: it is built around **measured** values (static, bike and UAV sensors), with kriging-modelled values and their uncertainty kept clearly apart, which this exercise showed is what makes a twin trustworthy.

**Part 7 answers (the part the workbook asks to hand in)**

- **Question 18 – where is area knowledge written down?** Almost all of it is in `area_manifest.json` (boundary, codes, CBS figures, assumptions, sources). Outside it: the buurt code `BU01530301` is hard-coded in `01_area.py` (the manifest is written from it), the output name `twin_twekkelerveld.gpkg` is in `twin_utils.py`, the CBS collection year (`wijken-en-buurten-2024`) is in the service URL in `twin_utils.py`, and the licences I typed into the manifest are overwritten when parts 1 and 3 run again. The cached downloads in `data/raw` are also area-specific, but `01_area.py` refuses a cache from another buurt. For Aadorp (Almelo) tomorrow I would move the buurt code and the output name into the manifest (or a command-line argument), look up Aadorp's code in the CBS table, clear `data/raw`, re-enter the licences, and check whether the assumptions still fit a village with mostly sloped roofs and owner-occupied houses (PV usable fraction, CBS averages per dwelling).
- **Question 19 – classes of the 33 columns.** 6 registered, 0 measured, 15 modelled, 11 derived, 1 assumed (see point 4 above): a planner gets estimates built on registers, not observations, so every decision figure needs its class and its assumption shown next to it.
- **Question 20 – one validation with open data.** The modelled gas use per building (CBS average per dwelling × dwellings) can be checked against the measured annual gas use per postcode range that Dutch grid operators publish as open small-consumption data. I would sum the modelled values per postcode range, join them to the measured values, and report the error per range and for the whole buurt in `figures_of_record.json`. Ranges with large errors would show where the "average dwelling" assumption fails, for example in blocks with many small rental flats.

### Exercise B2: Sensor data integration

**Result**

![The Enschede temperature twin served by FastAPI: sensor panel and map](figures/track-b/b2_sensor_twin_page.jpg)

Output: [response of my own `/api/twin` endpoint](figures/track-b/b2_api_twin_response.json). Code: [`figures/track-b/code/ex9_enschede_sensor_twin/`](figures/track-b/code/ex9_enschede_sensor_twin/) (`main.py`, `config.json`, `static/`) (RIVM Samen Meten box SMC_19460, temperature datastream 55965).

**Sections 15 and 16 (experiments and a second sensor, 16 Dec)**

![Section 15: threshold set to 5 °C and stale_hours to 0 – the same 7.3 °C reading is now "Above teaching threshold" and labelled old](figures/track-b/b2_section15_threshold_stale.jpg)

![Section 16: the same code switched to OHN_tw-5004 (Thing 12337, datastream 56014) – a recent observation, 10.6 °C at 11:00 UTC](figures/track-b/b2_section16_ohn_tw5004.jpg)

In Section 15 I changed the browser refresh to 30 s, the upstream request interval to 600 s, the threshold to 5 °C and `stale_hours` to 0, restarted, and then restored all four values. Only the interpretation changed (label and colour), never the measurement. In Section 16 I pointed `config.json` at the Ohnics box OHN_tw-5004 on campus; the marker, sensor model (DS18B20) and reading changed without touching the code, and the observation was recent. Checkpoint Task 1: the application works with any SensorThings temperature datastream because everything that identifies the source (Thing ID, Datastream ID) is in `config.json`, and the backend checks unit, property and location instead of assuming them; to connect another box you change those two IDs (and, for permanent use, `twin_id` in `main.py`). I restored the original SMC_19460 configuration afterwards so the files match the result above.

**Reflection**

- **What did you do?**
  I built the whole chain from the workbook: a Python FastAPI backend that reads the Thing, Datastream and last 24 Observations from the RIVM Samen Meten SensorThings API, checks them (right Thing, temperature, °C, point location, numeric values, time zone), caches the upstream request for 5 minutes, and serves one simplified JSON at `/api/twin`; and a web page (HTML, CSS, JavaScript, Leaflet) that asks my API every minute and shows the latest value, the observation time, a map and the history table.
- **What did you struggle with, and how did you solve it?**
  The pinned package versions installed cleanly in a fresh environment. The interesting part was the data itself: when I ran it on 15 Dec, the sensor's newest observation was from **10 Dec 03:00 UTC (138 hours old)**, and the history had gaps (e.g. no values between 9 Dec 04:00 and 15:00). The twin did what it was designed to do: it said "Last source request succeeded · Old observation" and turned the panel border brown, instead of presenting a 5-day-old 7.3 °C as current. A successful API call does not mean fresh data; the twin must track both. Reading the PDF code listings also taught me to check indentation and line breaks carefully.
- **How useful is it for your own digital twin? Will you use it in your final?**
  Directly. My thesis reference station (NL10821) and the Ohnics OHN-2 boxes are on the same Samen Meten SensorThings API, so this backend is the template for my live layer (F2) and indicator I8. I will change the observed property from `temp` to PM2.5, add the openSenseMap nodes, and expose the result through OGC API – Features instead of a custom endpoint. The staleness logic (observation age, source status, threshold) goes straight into my design, because low-cost nodes on LoRa drop out too.
