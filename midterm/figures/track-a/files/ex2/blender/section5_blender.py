# Section 5 "Importing and adjusting a shapefile in Blender" -- each block mirrors a tutorial step.
# Made with Blender 5.3 (bpy). Runs headless:  python section5_blender.py <folder of Exercise 2>
# The shapefile import reproduces what BlenderGIS does (outer + inner ring become two overlapping faces,
# scene georeference stored in scene["crs"], ["crsx"], ["crsy"], which BlenderGIS reads back).
import bpy, bmesh, sys, os, json, shapefile
from mathutils import Vector
from mathutils.geometry import intersect_line_line_2d
BASE = sys.argv[-1] if len(sys.argv) > 1 and os.path.isdir(sys.argv[-1]) else "."
SHP = os.path.join(BASE, "2 QGIS"); OUT = os.path.join(BASE, "3 Blender")
REF = json.load(open(os.path.join(OUT, "ref_extent.json")))
log = []
# Section 4 Step 3/6: General file, delete Camera, Cube and Light
bpy.ops.wm.read_homefile(use_empty=False)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
log.append(f"Objects after deleting the defaults: {len(bpy.data.objects)}")
scn = bpy.context.scene
scn.unit_settings.system = 'METRIC'

# Step 1: GIS > Import > Shapefile, Building and Water, one at a time
bld = shapefile.Reader(os.path.join(SHP, "Building"))
xmin, ymin, xmax, ymax = bld.bbox
ox, oy = round((xmin + xmax) / 2), round((ymin + ymax) / 2)     # BlenderGIS puts the first layer's centre at the origin
scn["crs"] = "EPSG:28992"; scn["crsx"] = float(ox); scn["crsy"] = float(oy)
log.append(f"Georeference origin (RD New): X={ox} Y={oy}; add these to Blender X/Y to get RD coordinates")
def import_shp(name, objname):
    r = shapefile.Reader(os.path.join(SHP, name))
    me = bpy.data.meshes.new(objname); bm = bmesh.new()
    for shp in r.shapes():
        parts = list(shp.parts) + [len(shp.points)]
        for i in range(len(parts) - 1):
            ring = shp.points[parts[i]:parts[i + 1]][:-1]          # drop the closing point
            vs = [bm.verts.new((x - ox, y - oy, 0.0)) for x, y in ring]
            bm.faces.new(vs)                                          # every ring becomes its own face
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(objname, me); scn.collection.objects.link(ob)
    return ob
building = import_shp("Building", "Building"); water = import_shp("Water", "Water")
for ob in (building, water):
    log.append(f"Imported {ob.name}: {len(ob.data.vertices)} vertices, {len(ob.data.edges)} edges, {len(ob.data.polygons)} faces")

# Steps 2-3: Water, edit mode, select all (A), M > By Distance (snapped in QGIS, so the vertices coincide)
bm = bmesh.new(); bm.from_mesh(water.data)
n0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
bm.to_mesh(water.data); bm.free()
log.append(f"Water: M > By Distance removed {n0 - len(water.data.vertices)} vertices -> {len(water.data.vertices)} vertices, {len(water.data.polygons)} faces")
# (Steps 4-5, M > At Last, are not needed because the vertices were snapped)

# Step 6-7: hide Water; Building: face select, X > Only Faces on the courtyard face, then on the face below it
water.hide_set(True)
bm = bmesh.new(); bm.from_mesh(building.data)
bm.faces.ensure_lookup_table()
faces = sorted(bm.faces, key=lambda f: f.calc_area())             # smaller face = courtyard
bmesh.ops.delete(bm, geom=[faces[0]], context='FACES_ONLY')
bmesh.ops.delete(bm, geom=[f for f in bm.faces], context='FACES_ONLY')
log.append(f"Building after deleting both faces: {len(bm.verts)} vertices, {len(bm.edges)} edges, {len(bm.faces)} faces (two outlines)")
# Step 8: edge select, pick an outer edge + the opposing inner edge, F -- for all 6 pairs
outer_r, inner_r = [], []
loops = {}
for e in bm.edges: loops.setdefault(e.verts[0].index, []).append(e)
verts = list(bm.verts); half = len(verts) // 2
outer_v, inner_v = verts[:half], verts[half:]                     # shapefile order: outer ring, then hole
def edges_of(vs): return [bm.edges.get((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
oe, ie = edges_of(outer_v), edges_of(inner_v)
def mid(e): return (e.verts[0].co + e.verts[1].co) / 2
made = 0
for e in oe:
    f = min(ie, key=lambda k: (mid(k) - mid(e)).length)            # the opposing (parallel) inner edge
    a, b = e.verts; c, d = f.verts
    if (a.co - d.co).length + (b.co - c.co).length > (a.co - c.co).length + (b.co - d.co).length: c, d = d, c
    bm.faces.new((a, b, c, d)); made += 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(building.data); bm.free()
log.append(f"Building after F on {made} edge pairs: {len(building.data.vertices)} vertices, {len(building.data.polygons)} faces, area {sum(p.area for p in building.data.polygons):.1f} m2")

# Step 9: Building (edit, all selected) + ctrl-click Water, top view (numpad 7), Mesh > Knife Project
# Knife Project needs an interactive 3D viewport, so the same cut is made directly: the water outline edges
# are projected straight down (top view) and cut into the building faces they cross.
water.hide_set(False)
wbm = bmesh.new(); wbm.from_mesh(water.data)
boundary = []
for e in wbm.edges:
    if not e.is_boundary: continue
    p, q = e.verts[0].co.to_2d(), e.verts[1].co.to_2d(); u = (q - p).normalized() * 0.01
    boundary.append((p - u, q + u))      # 1 cm longer, so an edge that ends exactly on a building edge still cuts it
wbm.free()
bm = bmesh.new(); bm.from_mesh(building.data)
ne0 = len(bm.edges)
for p, q in boundary:
    for f in list(bm.faces):
        hits = []
        for e in f.edges:
            h = intersect_line_line_2d(p, q, e.verts[0].co.to_2d(), e.verts[1].co.to_2d())
            if h is not None: hits.append((e, h))
        if len(hits) != 2: continue
        # the water edge must cross the whole face (enter and leave), as with a top-view knife project
        nv = []
        for e, h in hits:
            t = (Vector((h[0], h[1], 0)) - e.verts[0].co).length / e.calc_length()
            if t < 1e-6 or t > 1 - 1e-6: break
            ne, v = bmesh.utils.edge_split(e, e.verts[0], t); nv.append(v)
        if len(nv) == 2:
            bmesh.utils.face_split(f, nv[0], nv[1])
bm.to_mesh(building.data); bm.free()
log.append(f"Knife Project: building edges {ne0} -> {len(building.data.edges)}, faces -> {len(building.data.polygons)} (new edges where the water passes under the building)")

# Step 10: reference image dragged into the top view: an Image Empty, scaled/moved to match, rotation 0, Z = -1
img = bpy.data.images.load(os.path.join(OUT, REF["file"])); img.pack(); img.filepath = "//" + REF["file"]   # packed + relative path
ref = bpy.data.objects.new("Reference image", None)
ref.empty_display_type = 'IMAGE'; ref.data = img
ref.empty_display_size = max(REF["x1"] - REF["x0"], REF["y1"] - REF["y0"])   # size = longest side in metres
ref.empty_image_offset = (-0.5, -0.5)
ref.location = ((REF["x0"] + REF["x1"]) / 2 - ox, (REF["y0"] + REF["y1"]) / 2 - oy, -1.0)
ref.rotation_euler = (0, 0, 0)
ref.use_empty_image_alpha = False
scn.collection.objects.link(ref)
log.append(f"Reference image: {REF['file']}, {REF['x1']-REF['x0']} x {REF['y1']-REF['y0']} m, placed by its RD extent (no manual S/G needed), Z = -1")
# Steps 11-12: make the reference image unselectable
ref.hide_select = True
# cosmetic: viewport colours
building.color = (0.85, 0.85, 0.82, 1); water.color = (0.25, 0.55, 0.9, 1)
for ob in (building, water):
    ob.select_set(False)
# Step 13: save
fn = os.path.join(OUT, "New_building_plot_Horst.blend")
bpy.ops.wm.save_as_mainfile(filepath=fn, compress=True)
log.append(f"Saved {os.path.basename(fn)}")
open(os.path.join(OUT, "section5_log.txt"), "w").write("\n".join(log) + "\n")
print("\n".join(log))
