# Exercise 3 – Creating a 3D building in Blender

Status (6 Dec 2026): Sections 3–5 are done. The building is modelled on the Exercise 2 plot (the hexagonal ring north of parking P3 and the Horst pond).
The Overview says no deliverable is required (ask the teacher if you want feedback), but files should be saved and kept organised. Everything is in this folder.

## Folder layout
- `0 Instructions/` – the 5 tutorial PDFs, numbered in section order
- `1 Practice (Sections 3-4)/` – `practice_basic_tools_cube.blend`: the default cube after Subdivide, Loop Cut, Inset, Extrude, Bevel, two materials, Recalculate Outside and Smart UV Project, plus the script and its log
- `2 Building (Section 5)/`
  - `New_building_Horst_3D.blend` – Blender 5.3 file with the 3D Building, the Water and the reference image from Exercise 2. It opens in Material Preview.
  - `render_aerial_southeast.png`, `render_north_entrance.png`, `render_water_passage.png` – Cycles renders of the result
  - `check_face_orientation.png` – the Face Orientation check (blue = outside; there is no red)
  - `section5_create_building.py`, `section5_log.txt` – the Section 5 steps and what they reported. `render_views.py` makes the images.
- `3 Export/New_building_Horst_3D.fbx` – Step 9 export: Selected Objects (Building only), Forward X, Up Z

Input: `..\2 - Making a 2D building plot in QGIS and exporting it to Blender\3 Blender\New_building_plot_Horst.blend` (not changed).

## The building
| | |
|---|---|
| Floors | ground floor + 3, all 4 m (Extrude, Move Z = 4) → **16 m** |
| Higher part (Step 2) | two loop cuts across the north wing make a 24 × 14 m block that goes up 2 more floors → **24 m** |
| Water passage (Step 3) | ground floor left open where the Exercise 2 connector crosses the south wing: **8 m wide, 4 m high**, so the courtyard water can leave |
| Roof | inset 0.4 m and lowered 0.6 m → a parapet on both roof levels |
| Windows (Step 6) | horizontal edges subdivided into bays of about 3 m → **830 windows**: Inset (Individual) 0.30 m on the ground floor, 0.60 m upstairs, 0.40 m on the higher block; then a 0.08 m frame and the glass set 0.15 m back |
| Entrance (Step 7) | 4 ground-floor bays of the north facade, under the higher block, extruded 3 m out into a 12 m glass vestibule |
| Materials (Step 5) | Plinth (ground floor), Facade_Brick, Tower_Cladding, Window_Frame, Glass, Roof, Coping (parapet), Concrete (underside, passage). Each has its own colour. |
| Mesh | 11 075 vertices, 10 899 faces, one closed shell: 0 non-manifold edges, all normals outward, volume 65 608 m³ |
| Glass | 4 274 m², about 40 % of the facade area |

## Checks (Section 4 Steps 6–9, Section 5 Step 8)
- **Merge by Distance** (0.001 m) removed 0 vertices: the method below makes no double vertices.
- **Delete Loose** removed 41 loose edges that the extrusions left inside the building. Merge by Distance does not remove these, so it is worth running Select > All by Trait > Loose Geometry as well.
- **Recalculate Outside**: every edge is shared by exactly 2 faces, and the winding is consistent. The signed volume is positive, which means all normals face outward. The render check shows only blue.
- **Smart UV Project** (angle limit 66°) was run on all faces → UV map `UVMap`.
- **The FBX was imported back into Blender** and has the same 11 075 vertices, all 8 materials and the UV map. Its extent is 133 × 80 × 24 m, Z up.

## Things that differ from, or go beyond, the tutorial
1. **Done with scripts, not by clicking**, like Exercise 2. Every step is in the scripts in tutorial order. The interactive tools (loop cut, extrude, inset, bevel) are run with their bmesh equivalents, which give the same geometry.
2. **Step 3 is done without "Dissolve Orthogonal Edges".** The tutorial extrudes the passage's bottom face up and lets Blender dissolve the walls, which "can generate double vertices" (Step 4). Here the passage face is left out of the ground-floor extrusion, and the floor above it is closed with one face. The result is the same, with no double vertices to merge.
3. **The Exercise 2 faces all had their normals pointing down (−Z).** After extruding, Recalculate Outside is needed. Without it the bottom and walls can show red in Face Orientation.
4. **The entrance projects outwards instead of being recessed.** A recessed entrance would put a floor face at Z = 0 on top of the building's underside: two faces in the same place, which flickers in the viewport and is not a clean solid.
5. **The FBX is in local coordinates.** Add **X = 255645, Y = 473472** (RD New) to get real coordinates. The .blend keeps them in the scene properties `crs`/`crsx`/`crsy`, but the FBX does not. Z = 0 is ground level, about 30–31.5 m NAP, not NAP itself. To place it in the Exercise 1 model, move it by **X −439.278, Y −88.191, Z ≈ −6.0**.

## Interpreting the model (learning objectives A, C, E)
- **Geometry, topology, semantics.** The model has detailed geometry and clean topology (one closed, manifold shell). It has no semantics: Blender does not know which face is a wall, a roof or a window. The materials stand in for semantics. To turn it into CityGML, each material group would map to a thematic surface: Roof → RoofSurface, Plinth/Brick/Cladding → WallSurface, Concrete underside → GroundSurface, Glass + Frame → Window openings (LOD3).
- **Level of detail.** With modelled windows and an entrance, this is about **LOD3** for the exterior. It has no interior, so it is not BIM. An LOD2 block of the same building (one roof face and one wall per facade segment) needs only a few dozen faces, so the 10 899 faces here are more than 100 times as many. That matters for storing and streaming a whole city in a 3D database.
- **Design choices that are not in the data.** The 4 m floor height, the extra floors, the windows and the entrance location are choices, not measurements. The water passage follows from the Exercise 2 decision to run the connector under the south wing; in reality it would be a culvert or a bridge.
