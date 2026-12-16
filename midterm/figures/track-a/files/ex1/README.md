# Exercise 1 – Visualizing existing data from AHN and 3DBAG

Status: Sections 2, 5, 6 and 7 done. Section 4 done first with a script, later also in TerreSculptor 4.8 by clicks (see `2 Terrain (TerreSculptor)/heightmap_info.txt`: the TerreSculptor export is not usable because of the AHN no-data value, so the scripted heightmap is used).
(The Introduction says no deliverable is required.)

## Folder layout
- `0 Instructions/` – the 7 tutorial PDFs, numbered in section order
- `1 Data/AHN/` – `R_34FN2.zip` + `R_34FN2.TIF` (AHN3 DSM, 0.5 m, 10000×12500 px, RD New x 255000–260000, y 468750–475000)
- `1 Data/3DBAG/` – tiles 8-960-664 and 8-968-664 (v2025.09.03), OBJ in LoD1.2 / 1.3 / 2.2
- `2 Terrain (TerreSculptor)/` – cropped campus heightmap (16-bit PNG, 2017×4033) + `heightmap_info.txt` (height range for scaling)
- `3 Buildings (Blender)/` – `UT_campus_3DBAG_LoD22.blend`, combined OBJ export, the scripts run in Blender, and `section7_log.txt`

## Georeference you need later
The buildings were moved to the origin. To put them back in RD New / NAP, **add**
X = 256084.278, Y = 473560.191, Z = 36.667 m
(the double-precision mean of all 97 261 LoD2.2 vertices). The exported OBJ uses Blender's default
Y-up axes (file columns = X, height, −Y); re-import with Up Axis = Y or export with Up Axis = Z.

## Things that differ from, or go beyond, the tutorial
1. **Step 7 median does not go to 0 because of float32 precision, not user error.** At ~256 000 m, Blender's float32
   median was off by (245.6, 175.5) m. `section7_fix_recentre.py` re-centres with a double-precision mean.
   Importing at real-world coordinates also snaps vertices to ~1.6–3 cm (the cause of the flicker).
2. **Step 10 "Separate by Loose Parts" loses the building IDs.** The source tiles hold 3 058 named
   buildings (`NL.IMBAG.Pand.<id>`); after separating there are 3 381 unnamed objects (some buildings split apart).
   Importing with Split By Object **on** keeps one object per BAG building, with its ID.
3. **Terrain and buildings do not cover the same area.** The Figure 4-5 crop is x 255000–256000, y 472750–474750
   (1 × 2 km). The two 3DBAG tiles cover x 253535–257619, y 472872–474892 (~4 × 2 km). Most of tile 8-960-664 falls
   in AHN sheet 34FN1, which the tutorial skips.
4. **It's a DSM, not a terrain model.** R_34FN2 includes buildings and trees, so placing 3DBAG buildings on it
   doubles them. For a ground surface under the buildings, use the DTM `M_34FN2.zip` (AHN3) or the newer AHN4/AHN5 sheet.
5. **"Invert" in Step 6 is probably a NoData effect.** 4.0 % of the crop is NoData = 3.4×10³⁸. A min–max stretch
   makes those pixels white and squashes real heights to black. Inverting flips the heights too, so check
   that rooftops end up high. The scripted heightmap fills NoData instead.
6. **Height range.** The cropped DSM spans 25.2–92.2 m NAP (67 m), not the ~25 m in Step 10. Setting Y spacing to 4
   makes the terrain 2 m tall on purpose, so it no longer matches the buildings' true heights.
