# Exercise 3, Section 5 "Creating a building using basic modelling tools in Blender".
# Each block mirrors a tutorial step. Made with Blender 5.3 (bpy), runs headless:
#   python section5_create_building.py <Exercise-2 .blend> <output folder>
# Input: New_building_plot_Horst.blend from Exercise 2 (Building = 2D ring of 8 faces, Water, reference image).
import bpy, bmesh, math, os, sys
from mathutils import Vector

SRC, OUT = sys.argv[-2], sys.argv[-1]
os.makedirs(OUT, exist_ok=True)
FH = 4.0              # floor height (tutorial: Move Z = 4 m per floor)
FLOORS = 4            # main ring: ground floor + 3
TOWER_EXTRA = 2       # Step 2: one part goes 2 floors higher
TOWER_LEN = 24.0      # length of that part along the north wing (m)
BAY = 3.0             # target window bay width (m)
log = []
def L(s): log.append(s); print(s)

bpy.ops.wm.open_mainfile(filepath=SRC)
scn = bpy.context.scene
b = bpy.data.objects["Building"]
water = bpy.data.objects["Water"]
L(f"Opened {os.path.basename(SRC)}: Building {len(b.data.vertices)} vertices / {len(b.data.polygons)} faces (flat, Z = 0)")

# ---------------- materials (Section 4 / Step 5: one colour per material) ----------------
MATS = [  # name, base colour, roughness, metallic
    ("Plinth",          (0.16, 0.16, 0.17), 0.8, 0.0),
    ("Facade_Brick",    (0.50, 0.24, 0.15), 0.9, 0.0),
    ("Tower_Cladding",  (0.78, 0.78, 0.75), 0.5, 0.0),
    ("Window_Frame",    (0.05, 0.05, 0.06), 0.4, 0.6),
    ("Glass",           (0.20, 0.33, 0.42), 0.05, 0.4),
    ("Roof",            (0.22, 0.23, 0.24), 0.95, 0.0),
    ("Coping",          (0.60, 0.61, 0.62), 0.4, 0.8),
    ("Concrete",        (0.52, 0.51, 0.48), 0.85, 0.0),
]
M = {n: i for i, (n, *_ ) in enumerate(MATS)}
b.data.materials.clear()
for name, col, rough, metal in MATS:
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*col, 1)            # colour in Solid view and in the FBX
    b.data.materials.append(m)
wm = bpy.data.materials.get("Water") or bpy.data.materials.new("Water")
wm.use_nodes = True
wm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.18, 0.28, 1)
wm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.05
wm.diffuse_color = (0.05, 0.18, 0.28, 1)
water.data.materials.clear(); water.data.materials.append(wm)

bm = bmesh.new(); bm.from_mesh(b.data)
bm.verts.ensure_lookup_table()
def zr(f): zs = [v.co.z for v in f.verts]; return min(zs), max(zs)
def horiz(f, z=None, tol=1e-4):
    lo, hi = zr(f)
    return hi - lo < tol and (z is None or abs(lo - z) < tol)
def vertical(f):
    lo, hi = zr(f)
    return hi - lo > 1e-3

# ---------------- Step 2 (prep): two loop cuts across the north wing ----------------
# The north wing is the largest face. Two cuts perpendicular to its axis make a 24 m part for the higher block.
north = max(bm.faces, key=lambda f: f.calc_area())
es = sorted(north.edges, key=lambda e: -e.calc_length())[:2]          # the two long edges (outer + courtyard)
cen = north.calc_center_median()
outer = max(es, key=lambda e: ((e.verts[0].co + e.verts[1].co) / 2 - Vector((0, 0, 0))).length)
axis = (outer.verts[1].co - outer.verts[0].co).normalized()
n_out = Vector((axis.y, -axis.x, 0))
if n_out.dot((outer.verts[0].co + outer.verts[1].co) / 2 - cen) < 0: n_out = -n_out   # points away from the courtyard
tower_c = cen.copy()
def split_edge_at(e, s):
    """Split edge e where the line through tower_c + axis*s, perpendicular to the axis, crosses it."""
    a, c = e.verts[0].co, e.verts[1].co
    p = tower_c + axis * s
    # point on e with the same axis coordinate as p
    t = (p - a).dot(axis) / (c - a).dot(axis)
    ne, v = bmesh.utils.edge_split(e, e.verts[0], t)
    return v
cut_verts = []
for s in (-TOWER_LEN / 2, TOWER_LEN / 2):
    pair = []
    for long_e in sorted([e for e in north.edges], key=lambda e: -e.calc_length())[:2]:
        pair.append(split_edge_at(long_e, s))
    cut_verts.append(pair)
    # north may have been replaced: find the face that holds both new verts and split it
    f = [f for f in pair[0].link_faces if f in pair[1].link_faces][0]
    res = bmesh.utils.face_split(f, pair[0], pair[1])
    north = [g for g in (res[0], f) if bmesh.geometry.intersect_face_point(g, tower_c)][0]   # the part over the centre
tower_foot = [f for f in bm.faces if (f.calc_center_median() - tower_c).length < 1.0][0]
L(f"Step 2 prep - loop cuts: north wing cut twice, middle part {TOWER_LEN:.0f} m x 14 m; footprint now {len(bm.faces)} faces")

# ---------------- Step 1 + Step 3: extrude the floors; ground floor open where the water passes ----------------
# The Knife Project face (8 m x 14 m) across the south wing is the water passage (Exercise 2).
strip = min(bm.faces, key=lambda f: f.calc_area())
strip_xy = [v.co.copy() for v in strip.verts]
L(f"Water passage face: {strip.calc_area():.0f} m2")
foot = [f for f in bm.faces if f is not strip]
bmesh.ops.delete(bm, geom=[strip], context='FACES_ONLY')
for f in foot: f.material_index = M["Concrete"]                       # building underside
ret = bmesh.ops.extrude_face_region(bm, geom=foot)
newv = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
bmesh.ops.translate(bm, vec=(0, 0, FH), verts=newv)
bm.normal_update()
for f in bm.faces:
    if vertical(f): f.material_index = M["Plinth"]
# walls of the ground floor along the passage (Knife Project edges)
passage_walls = [f for f in bm.faces if vertical(f) and all(any((v.co.to_2d() - p.to_2d()).length < 1e-3 for p in strip_xy) for v in f.verts if v.co.z < 1e-4)
                 and sum(1 for v in f.verts if v.co.z < 1e-4) == 2
                 and all(any((v.co.to_2d() - p.to_2d()).length < 1e-3 for p in strip_xy) for v in f.verts)]
for f in passage_walls: f.material_index = M["Concrete"]
# the first floor closes over the passage (soffit)
top_strip_v = [min((v for v in bm.verts if abs(v.co.z - FH) < 1e-4), key=lambda v: (v.co.to_2d() - p.to_2d()).length) for p in strip_xy]
soffit = bm.faces.new(top_strip_v); soffit.material_index = M["Concrete"]
L(f"Step 3: ground floor extruded {FH:.0f} m without the passage face -> 8 m wide opening under the south wing for the water, "
  f"{len(passage_walls)} side walls + soffit closed")
bottom_count = sum(1 for f in bm.faces if horiz(f, 0.0))
L(f"  ground floor: {bottom_count} bottom faces kept at Z = 0")

def extrude_up(faces, h, keep=()):
    r = bmesh.ops.extrude_face_region(bm, geom=faces)
    bmesh.ops.translate(bm, vec=(0, 0, h), verts=[g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)])
    # the old top faces would stay inside as floor slabs: delete them so the building stays one closed shell
    bmesh.ops.delete(bm, geom=[f for f in faces if f.is_valid and f not in keep], context='FACES_ONLY')
    bm.normal_update()
    return [g for g in r["geom"] if isinstance(g, bmesh.types.BMFace)]

top = FH
for k in range(1, FLOORS):
    tops = [f for f in bm.faces if horiz(f, top)]
    new = extrude_up(tops, FH, keep=(soffit,)); top += FH
    for f in new:
        if vertical(f): f.material_index = M["Facade_Brick"]
L(f"Step 1: {FLOORS} floors of {FH:.0f} m (Extrude, Move Z {FH:.0f}) -> main height {top:.0f} m")

# Step 2: only the middle part of the north wing goes higher
tt = [f for f in bm.faces if horiz(f, top) and (f.calc_center_median().to_2d() - tower_c.to_2d()).length < 1.0]
assert len(tt) == 1
ttop = top
for k in range(TOWER_EXTRA):
    new = extrude_up(tt, FH); ttop += FH
    for f in new:
        if vertical(f): f.material_index = M["Tower_Cladding"]
    tt = [f for f in bm.faces if horiz(f, ttop)]
L(f"Step 2: middle of the north wing extruded {TOWER_EXTRA} more floors -> {ttop:.0f} m")
# Step 5: first materials, by height (walls inherit the underside's material when extruded, so set them here)
for f in bm.faces:
    lo, hi = zr(f)
    if hi - lo < 1e-4: f.material_index = M["Roof"] if lo > 1 else M["Concrete"]
    elif f in passage_walls: f.material_index = M["Concrete"]
    elif hi <= FH + 1e-3: f.material_index = M["Plinth"]
    elif lo >= top - 1e-3: f.material_index = M["Tower_Cladding"]
    else: f.material_index = M["Facade_Brick"]
soffit.material_index = M["Concrete"]
L("Step 5: first materials - Plinth (ground floor), Facade_Brick (floors 1-3), Tower_Cladding (floors 4-5 of the higher block), "
  "Roof, Concrete (underside, passage)")
# loose edges left by removing the old top faces (Delete Loose)
loose = [e for e in bm.edges if not e.link_faces]
bmesh.ops.delete(bm, geom=loose, context='EDGES')
L(f"  removed {len(loose)} loose edges left inside the building by the extrusions")

# Step 4: merge by distance
n0 = len(bm.verts); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
L(f"Step 4: Merge by Distance (0.001 m) removed {n0 - len(bm.verts)} vertices")
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

# ---------------- roof: parapet (inset + extrude down), both roof levels ----------------
for z, name in ((top, "main roof"), (ttop, "higher block roof")):
    rf = [f for f in bm.faces if horiz(f, z)]
    rim = bmesh.ops.inset_region(bm, faces=rf, thickness=0.4, depth=0, use_even_offset=True)["faces"]
    for f in rim: f.material_index = M["Coping"]
    r = bmesh.ops.extrude_face_region(bm, geom=rf)
    bmesh.ops.translate(bm, vec=(0, 0, -0.6), verts=[g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.delete(bm, geom=[f for f in rf if f.is_valid], context='FACES_ONLY')
    bm.normal_update()
    for g in r["geom"]:
        if isinstance(g, bmesh.types.BMFace): g.material_index = M["Roof"] if horiz(g) else M["Coping"]
    L(f"Roof: {name} inset 0.4 m and lowered 0.6 m -> parapet")

# ---------------- Step 6: windows ----------------
def is_band(f):
    lo, hi = zr(f)
    return vertical(f) and abs(hi - lo - FH) < 1e-3 and f not in passage_walls
bands = [f for f in bm.faces if is_band(f)]
cuts_of = {}
for f in bands:
    hz = [e for e in f.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
    n = max(1, round(hz[0].calc_length() / BAY))
    for e in hz: cuts_of[e] = max(cuts_of.get(e, 0), n - 1)
groups = {}
for e, c in cuts_of.items():
    if c > 0: groups.setdefault(c, []).append(e)
for c, es_ in groups.items():
    bmesh.ops.subdivide_edges(bm, edges=es_, cuts=c, use_grid_fill=False)
bays = [f for f in bm.faces if is_band(f) and len(f.verts) == 4]
L(f"Step 6: horizontal edges of {len(bands)} facade panels subdivided -> {len(bays)} window bays of about {BAY:.0f} m")

# Step 7 (done here, before the windows): main entrance on the north facade under the higher block
def axial(f): return (f.calc_center_median() - tower_c).dot(axis)
ent = [f for f in bays if zr(f)[0] < 1e-4 and f.normal.dot(n_out) > 0.99 and abs(axial(f)) < 4.6
       and (f.calc_center_median() - tower_c).dot(n_out) > 0]          # outer side of the north wing only
window_bays = [f for f in bays if f not in ent]                   # windows go only in these bays (not in the entrance)
ent_w = sum(e.calc_length() for f in ent for e in f.edges if abs(e.verts[0].co.z) < 1e-4 and abs(e.verts[1].co.z) < 1e-4)
r = bmesh.ops.extrude_face_region(bm, geom=ent)
bmesh.ops.translate(bm, vec=n_out * 3.0, verts=[g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)])
bmesh.ops.delete(bm, geom=[f for f in ent if f.is_valid], context='FACES_ONLY')
bm.normal_update()
vest = [g for g in r["geom"] if isinstance(g, bmesh.types.BMFace)]
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
vest_glass = []
for f in vest:
    if horiz(f, FH): f.material_index = M["Coping"]          # vestibule roof
    elif horiz(f, 0.0): f.material_index = M["Concrete"]     # vestibule floor slab
    else: f.material_index = M["Window_Frame"]; vest_glass.append(f)
rim = bmesh.ops.inset_individual(bm, faces=vest_glass, thickness=0.12, use_even_offset=True)
for f in vest_glass: f.material_index = M["Glass"]
L(f"Step 7: entrance - {len(ent)} ground-floor bays of the north facade extruded 3 m outwards into a glass vestibule "
  f"({ent_w:.0f} m wide)")

bays = [f for f in window_bays if f.is_valid]
def inset_windows(faces, t):
    bmesh.ops.inset_individual(bm, faces=faces, thickness=t, use_even_offset=True)   # rims keep the wall material
    for f in faces: f.material_index = M["Window_Frame"]
    bmesh.ops.inset_individual(bm, faces=faces, thickness=0.08, use_even_offset=True)  # frame
    for f in faces: f.material_index = M["Glass"]
    # depth: set the glass 0.15 m back
    r = bmesh.ops.extrude_discrete_faces(bm, faces=faces)
    bmesh.ops.delete(bm, geom=[f for f in faces if f.is_valid], context='FACES_ONLY')
    bm.normal_update()
    for f in r["faces"]:
        nrm = f.normal.copy()
        bmesh.ops.translate(bm, vec=-nrm * 0.15, verts=list(f.verts))
    return r["faces"]
ground = [f for f in bays if zr(f)[0] < 1e-4]
upper = [f for f in bays if FH - 1e-3 < zr(f)[0] < top - 1e-3]
towerb = [f for f in bays if zr(f)[0] > top - 1e-3]
g1 = inset_windows(ground, 0.30); g2 = inset_windows(upper, 0.60); g3 = inset_windows(towerb, 0.40)
glass = g1 + g2 + g3
L(f"Step 6: windows - {len(ground)} ground floor (inset 0.30 m), {len(upper)} upper floor (0.60 m), {len(towerb)} higher block (0.40 m); "
  f"each with a 0.08 m frame and the glass set 0.15 m back")
# the reveals created by the setback get the frame material
gs = set(glass)
for f in glass:
    for e in f.edges:
        for g in e.link_faces:
            if g not in gs and g.material_index == M["Glass"]: g.material_index = M["Window_Frame"]

# ---------------- Step 8: checks ----------------
n0 = len(bm.verts); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
L(f"Step 8: Merge by Distance removed {n0 - len(bm.verts)} vertices")
loose_e = [e for e in bm.edges if not e.link_faces]
bmesh.ops.delete(bm, geom=loose_e, context='EDGES')
loose_v = [v for v in bm.verts if not v.link_edges]
bmesh.ops.delete(bm, geom=loose_v, context='VERTS')
L(f"Step 8: Delete Loose removed {len(loose_e)} edges and {len(loose_v)} vertices (left inside by the roof and entrance extrusions)")
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)              # Alt+N > Recalculate Outside
nonman = [e for e in bm.edges if len(e.link_faces) != 2]
flipped = 0
for e in bm.edges:
    if len(e.link_faces) == 2:
        f1, f2 = e.link_faces
        # consistent winding: the two faces use the shared edge in opposite directions
        def dirn(f):
            for l in f.loops:
                if l.edge is e: return l.vert
        if dirn(f1) is dirn(f2): flipped += 1
vol = bm.calc_volume(signed=True)
L(f"Step 8: normals recalculated outside; non-manifold edges {len(nonman)}, inconsistent edges {flipped}, signed volume {vol:,.0f} m3 "
  f"({'outward' if vol > 0 else 'INWARD'})")
bm.to_mesh(b.data); bm.free()
b.data.update()
me = b.data
area_by_mat = {}
for p in me.polygons: area_by_mat[MATS[p.material_index][0]] = area_by_mat.get(MATS[p.material_index][0], 0) + p.area
L(f"Final mesh: {len(me.vertices)} vertices, {len(me.edges)} edges, {len(me.polygons)} faces")
L("Area per material (m2): " + ", ".join(f"{k} {v:,.0f}" for k, v in sorted(area_by_mat.items(), key=lambda kv: -kv[1])))

# Smart UV Project (edit mode, all selected, UV > Smart UV Project)
for o in bpy.data.objects: o.select_set(False)
bpy.context.view_layer.objects.active = b; b.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002)
bpy.ops.object.mode_set(mode='OBJECT')
L(f"Step 8: Smart UV Project -> UV map '{me.uv_layers.active.name}' with {len(me.uv_layers.active.data)} loops")

b.color = (1, 1, 1, 1)
for s_ in bpy.data.screens:                       # open in Material Preview so the materials show (Section 4 Step 2)
    for a in s_.areas:
        for sp in a.spaces:
            if sp.type == 'VIEW_3D': sp.shading.type = 'MATERIAL'
scn["building_height_m"] = ttop
blend = os.path.join(OUT, "New_building_Horst_3D.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
L(f"Saved {os.path.basename(blend)}")

# Step 9: export the building as FBX (Selected Objects, Forward X, Up Z)
fbx = os.path.join(OUT, "New_building_Horst_3D.fbx")
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, axis_forward='X', axis_up='Z')
L(f"Step 9: exported {os.path.basename(fbx)} ({os.path.getsize(fbx)/1024:.0f} kB): Selected Objects, Forward X, Up Z")
open(os.path.join(OUT, "section5_log.txt"), "w").write("\n".join(log) + "\n")
