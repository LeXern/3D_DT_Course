# Renders check images of the finished building (Cycles, CPU). Nothing is saved back to the .blend.
#   python render_views.py <New_building_Horst_3D.blend> <output folder>
import bpy, sys, os, math
from mathutils import Vector
SRC, OUT = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
scn = bpy.context.scene
scn.render.engine = 'CYCLES'; scn.cycles.device = 'CPU'
scn.cycles.samples = 48; scn.cycles.use_denoising = True
scn.render.resolution_x, scn.render.resolution_y = 1600, 1000
scn.view_settings.view_transform = 'AgX'
for o in bpy.data.objects:
    if o.type == 'EMPTY': o.hide_render = True
# sky + sun
w = bpy.data.worlds.new("Sky"); scn.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.68, 0.85, 1); bg.inputs[1].default_value = 0.8
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); scn.collection.objects.link(sun)
sun.data.energy = 3.5; sun.data.angle = math.radians(2)
sun.rotation_euler = (math.radians(50), 0, math.radians(150))
# grass ground just under the water/building
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, -20, -0.05))
g = bpy.context.active_object
gm = bpy.data.materials.new("Grass"); gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.13, 0.22, 0.08, 1)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
g.data.materials.append(gm)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam); scn.camera = cam
def shoot(name, loc, target, lens=35):
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    scn.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True); print("rendered", name)
views = [
    ("render_aerial_southeast.png", (125, -135, 85), (0, 0, 6), 35),
    ("render_north_entrance.png", (-25, 95, 14), (8, 28, 7), 30),
    ("render_water_passage.png", (22, -78, 9), (4, -28, 4), 32),
]
only = sys.argv[-3] if len(sys.argv) > 3 and sys.argv[-3].startswith("only=") else None
for v in views:
    if only and only[5:] not in v[0]: continue
    shoot(*v)
# Face orientation check (Section 4 Step 6): front = blue, back = red, flat emission
if not only or "face" in only:
    fo = bpy.data.materials.new("FaceOrientation"); fo.use_nodes = True
    nt = fo.node_tree; nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry"); mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value = (0.1, 0.25, 0.9, 1); mix.inputs[2].default_value = (0.9, 0.1, 0.1, 1)
    em = nt.nodes.new("ShaderNodeEmission"); outn = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs[0]); nt.links.new(mix.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], outn.inputs[0])
    b = bpy.data.objects["Building"]
    for i in range(len(b.data.materials)): b.data.materials[i] = fo
    for o in bpy.data.objects:
        if o.type == 'MESH' and o is not b: o.hide_render = True
    scn.cycles.samples = 8
    shoot("check_face_orientation.png", (125, -135, 85), (0, 0, 6), 35)
