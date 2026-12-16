"""Exercise 4, Section 6 (Blender part) as a script: import the road shapefiles, give them 0.3 m
thickness, Smart UV Project, Recalculate Outside, export FBX (Forward X, Up Z).
Coordinates are shifted by the Exercise 1 origin so roads line up with the 3DBAG campus model."""
import sys, json, math
from pathlib import Path
import bpy, bmesh
import shapefile  # pyshp

SHP_DIR = Path(sys.argv[sys.argv.index("--") + 1])
OUT_DIR = Path(sys.argv[sys.argv.index("--") + 2])
OX, OY = 256084.278, 473560.191        # Exercise 1 origin (RD New)
TOP_Z = 31.0 - 36.667                  # ground ~31 m NAP, Exercise 1 Z origin 36.667 m NAP
THICK = 0.3
COLORS = {"main": (0.25, 0.25, 0.27, 1), "local": (0.33, 0.33, 0.35, 1), "service": (0.45, 0.45, 0.47, 1),
          "cycle": (0.62, 0.27, 0.22, 1), "foot": (0.78, 0.74, 0.66, 1), "parking": (0.55, 0.55, 0.58, 1)}

bpy.ops.wm.read_factory_settings(use_empty=True)
log = {}
for shp in sorted(SHP_DIR.glob("*.shp")):
    name = shp.stem
    r = shapefile.Reader(str(shp))
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
    cu.extrude = THICK / 2
    nrings = 0
    for s in r.shapes():
        parts = list(s.parts) + [len(s.points)]
        for a, b in zip(parts[:-1], parts[1:]):
            pts = s.points[a:b]
            if len(pts) > 1 and pts[0] == pts[-1]:
                pts = pts[:-1]
            if len(pts) < 3:
                continue
            sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
            for i, (x, y) in enumerate(pts):
                sp.points[i].co = (x - OX, y - OY, 0, 1)
            sp.use_cyclic_u = True
            nrings += 1
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    ob.location.z = TOP_Z - THICK / 2
    # Step 2-4: make it a mesh with thickness 0.3 m (curve fill + extrude = closed slab)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)          # Step 6: Recalculate Outside
    bm.to_mesh(me); bm.free()
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66))       # Step 5: Smart UV Project
    bpy.ops.object.mode_set(mode="OBJECT")
    grp = name.replace("roads_", "")
    mat = bpy.data.materials.new(f"M_{grp}"); mat.diffuse_color = COLORS.get(grp, (0.5, 0.5, 0.5, 1))
    me.materials.append(mat)
    ob.select_set(False)
    log[name] = {"rings": nrings, "vertices": len(me.vertices), "faces": len(me.polygons),
                 "area_top_m2": round(sum(p.area for p in me.polygons if p.normal.z > 0.9), 1)}
    print(name, log[name])

bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "UT_campus_road_network.blend"))
# Step 7: FBX, Forward X, Up Z
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=str(OUT_DIR / "UT_campus_road_network.fbx"), use_selection=True,
                         axis_forward="X", axis_up="Z")
(OUT_DIR / "ex4_blender_log.json").write_text(json.dumps(log, indent=2))
