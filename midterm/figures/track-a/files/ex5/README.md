# Exercise 5 – Using Twinmotion to visualise data

Status (16 Dec 2026): done in Twinmotion 2027.1 (installed under C:\Program Files\Epic Games\Twinmotion2026.2). Operated through Claude's computer-use control on this laptop.

## Folder layout
- `0 Instructions/` – the 10 tutorial PDFs, numbered in section order
- `1 Twinmotion/UT_campus_Twinmotion.tm` – the scene
- `2 Video/UT_campus_Twinmotion_video.mp4` – 30 s, 1920×1080, 30 fps, 9 keyframes (exported to Documents\Video1.mp4, copied here)

## Imports and placement (no manual nudging)
| Item | File | Twinmotion transform |
|---|---|---|
| Landscape | Ex1 `UT_campus_DSM_heightmap_2017x4033_16bit.png` | largest dimension 2000 m, amplitude 2 m, no smoothing; position X −584.278, Y −189.809 (crop centre RD 255500, 473750) |
| Roads | Ex4 `UT_campus_road_network.fbx` (keep hierarchy) | Z +6.667 m (road top at about 1 m) |
| 3DBAG | Ex1 `UT_campus_3DBAG_LoD22_combined.obj` (keep hierarchy) | scale 10000 %, rotation X 90°, Z +6.667 m |
| New building | Ex3 `3 Export\New_building_Horst_3D.fbx` | X −439.278, Y +88.191, Z 1 m |
| Starting Ground | built-in | Z −1.1 m (ground outside the landscape); Starting Landscape (dunes) hidden, Starting Base deleted |

World origin = the Ex1 origin (RD 256084.278, 473560.191; NAP 36.667 m). Twinmotion Y = −Blender Y.

## Materials
- Roads: library materials (downloaded first) dragged onto the six road materials: asphalt on M_main, M_local and M_service, a red surface on M_cycle, paving on M_foot and M_parking. UV mapping set to Triplanar → World space (Smart UV from Blender packs a whole road class into one tile). Scales: M_parking 30, M_cycle 40, M_foot 30, M_local/M_main/M_service 50. At scale 1 the textures looked flat.
- 3DBAG: roofs (1, 1_001) Roof covering 24 and walls (2, 2_001) Plaster coating 04, both World space at scale 30. Ground (0, 0_001) unchanged.
- Own building: Plinth and Concrete Bare concrete 01; Facade_Brick Clean brick 01; Window_Frame, Tower_Cladding and Coping Brushed aluminium 01; Glass Aluminium siding 03 (a metal, as the tutorial suggests); Roof Roof covering 02 (World space, scale 25).

## Water, detail, settings
- Roads: reimported after the widths were measured in Exercise 4 (Import dock → reimport, 'Use scene material' for all), so the road materials stayed.
- Water: the Dig brush did not lower the ground in the courtyard in our tests, so the courtyard is not dug. Instead, a copy of Starting Ground (nested under Starting Ground) was set to 105 × 35 × 2 m, at X −439.278, Y 88.191, Z 0.2, rotated Z 8°, with River 01. The walls hide its edges. Still to do by hand if wanted: Sculpt → Dig + Smooth in the courtyard and a connector to a pond.
- Section 8: a Bicycle path with riders (7 points) along the road north of the building, 4 Grey Birch + 3 Sweet Birch trees, and 2 Wooden benches. Vegetation and terrain painting were not done (brushes).
- Base Starting Ground lowered from Z −1.1 to −5 m: where the AHN terrain is lower than the base, the sand-coloured base showed through (looked like a dug area east of the building). Dig was also tried by hand at 15% and 60% intensity without a visible change.
- Horizon (backdrop) is off. Autosave is on, every 15 min, 3 copies (Edit → Preferences → Save).
