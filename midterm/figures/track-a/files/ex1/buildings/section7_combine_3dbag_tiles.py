# Section 7 "Combining wavefront OBJ data in Blender" -- each block mirrors a tutorial step.
# Run inside Blender 5.3 (Python console):  exec(open(r"<this file>").read())
import bpy, os
from mathutils import Vector

BASE = r"D:\3D Modelling for City Digital Twins\Exercises\1 - Visualizing existing data from AHN and 3DBAG"
TILES = ["8-960-664", "8-968-664"]
OUT = os.path.join(BASE, "3 Buildings (Blender)")
log = []

# Step 1-2: File > Import > Wavefront OBJ, LoD2.2, Up Axis = Z, Split By Object = off, both tiles
for t in TILES:
    p = os.path.join(BASE, "1 Data", "3DBAG", t, f"{t}-LoD22-3D.obj")
    bpy.ops.wm.obj_import(filepath=p, up_axis='Z', forward_axis='Y', use_split_objects=False)
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
log.append(f"Imported objects: {[o.name for o in objs]}")
log.append(f"Rotation after import: {[tuple(round(a,4) for a in o.rotation_euler) for o in objs]}")

# Step 3-4: select both, View > Frame Selected; clip End 1000 m -> 10000 m
bpy.ops.object.select_all(action='DESELECT')
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.clip_end = 10000.0

# Step 5: Ctrl+J join
bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active
obj.name = "3DBAG_UT_campus_LoD22"

# Step 6-7: Edit mode, select all (A), set Median X/Y/Z to 0
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.object.mode_set(mode='OBJECT')   # flush selection to mesh data
me = obj.data
median = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
median_world = obj.matrix_world @ median
log.append(f"Median before (real-world RD New + NAP height, m): X={median_world.x:.3f} Y={median_world.y:.3f} Z={median_world.z:.3f}")
me.transform(__import__('mathutils').Matrix.Translation(-median))
me.update()
after = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
log.append(f"Median after setting 0: {tuple(round(c,4) for c in after)}")

# Step 8: frame selected again
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        region = next(r for r in area.regions if r.type == 'WINDOW')
        with bpy.context.temp_override(area=area, region=region):
            bpy.ops.view3d.view_selected()

# Step 9: Object Properties -> Rotation Z = 0
obj.rotation_euler[2] = 0.0
log.append(f"Rotation after step 9: {tuple(round(a,4) for a in obj.rotation_euler)}")

# Step 10: Edit mode, A, P > By Loose Parts
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.separate(type='LOOSE')
bpy.ops.object.mode_set(mode='OBJECT')
n = len([o for o in bpy.context.scene.objects if o.type == 'MESH'])
log.append(f"Objects after Separate by Loose Parts: {n}")

# Step 11: File > Export > Wavefront OBJ, Selection Only = off
out_obj = os.path.join(OUT, "UT_campus_3DBAG_LoD22_combined.obj")
bpy.ops.wm.obj_export(filepath=out_obj, export_selected_objects=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "UT_campus_3DBAG_LoD22.blend"))

with open(os.path.join(OUT, "section7_log.txt"), "w") as f:
    f.write("\n".join(log) + "\n")
print("\n".join(log))
