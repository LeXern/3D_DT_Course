# Correction to Section 7 step 7: Blender's median is summed in 32-bit floats, so at RD New
# coordinates (~256 000 m) it lands hundreds of metres off. Re-centre using a double-precision mean.
import bpy, os
from mathutils import Matrix
OUT = r"D:\3D Modelling for City Digital Twins\Exercises\1 - Visualizing existing data from AHN and 3DBAG\3 Buildings (Blender)"
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
sx = sy = sz = 0.0; n = 0
for o in meshes:
    co = [0.0] * (len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    sx += sum(co[0::3]); sy += sum(co[1::3]); sz += sum(co[2::3]); n += len(o.data.vertices)
res = (sx / n, sy / n, sz / n)
T = Matrix.Translation((-res[0], -res[1], -res[2]))
for o in meshes:
    o.data.transform(T); o.data.update()
sx = sy = sz = 0.0
for o in meshes:
    co = [0.0] * (len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    sx += sum(co[0::3]); sy += sum(co[1::3]); sz += sum(co[2::3])
msg = f"Residual removed: {tuple(round(c,4) for c in res)}; median now: {(round(sx/n,4), round(sy/n,4), round(sz/n,4))}"
bpy.ops.object.select_all(action='SELECT')
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        region = next(r for r in area.regions if r.type == 'WINDOW')
        with bpy.context.temp_override(area=area, region=region):
            bpy.ops.view3d.view_selected()
bpy.ops.wm.obj_export(filepath=os.path.join(OUT, "UT_campus_3DBAG_LoD22_combined.obj"), export_selected_objects=False)
bpy.ops.wm.save_mainfile()
with open(os.path.join(OUT, "section7_log.txt"), "a") as f:
    f.write(msg + "\n")
print(msg)
