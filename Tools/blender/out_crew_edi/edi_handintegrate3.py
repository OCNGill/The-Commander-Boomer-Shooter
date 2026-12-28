#!/usr/bin/env python3
"""
edi_handintegrate3.py — stage420p surgical hand replacement (v2).
Fixes integrate2 defects: (1) saddle fallback (world-space dorsal filter found
0 verts — curled fist ridge lives at local y<=0); (2) old hand blob still in
mesh (double-hand artifact risk).
Plan: delete old hand verts (finger-weighted + hand-region), place new hand
root AT wrist (no gap), ridge-based saddle (tangent contact), rings re-seated,
full 8-view render, save.
"""
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

REPO = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender'
OUT = REPO + r'/out_crew_edi'
sys.path.insert(0, REPO)
import hand_builder as hb

bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
arm = bpy.data.objects['deform']
body = bpy.data.objects['crw_edi_blackice_v02Mesh']

# ---------------- 1) DELETE old right-hand verts ----------------
# criteria: (a) max weight group is a finger bone with weight > 0.4, OR
#           (b) within 0.95 world units of old hand center (-2.93,-3.83,14.02) and z > 13.4
old_center = Vector((-2.93, -3.83, 14.02))
finger_prefixes = tuple(f'finger{i}-{j}.R' for i in range(1, 6) for j in (1, 2, 3))
vgroups = {g.index: g.name for g in body.vertex_groups}
bm = bmesh.new()
bm.from_mesh(body.data)
bm.verts.ensure_lookup_table()
deform_layer = bm.verts.layers.deform.active
to_del = []
for v in bm.verts:
    w = body.matrix_world @ v.co
    near = (w - old_center).length < 0.95 and w.z > 13.4
    fw = False
    if deform_layer is not None:
        for gi, wt in v[deform_layer].items():
            nm = vgroups.get(gi, '')
            if nm.startswith(finger_prefixes) and wt > 0.4:
                fw = True
                break
    if near or fw:
        to_del.append(v)
print('OLD_HAND_VERTSToDelete', len(to_del), 'of', len(bm.verts))
bmesh.ops.delete(bm, geom=to_del, context='VERTS')
bm.to_mesh(body.data)
bm.free()
body.data.update()
print('OLD_HAND_DELETED, body verts now', len(body.data.vertices))

# ---------------- 2) posed frame + place new hand AT wrist ----------------
wb = arm.pose.bones['wrist.R']
wrist_w = arm.matrix_world @ wb.matrix.translation
f1 = arm.pose.bones['finger1-1.R']
knb_w = arm.matrix_world @ (f1.matrix @ Vector((0, f1.length, 0)))
hand_dir = (knb_w - wrist_w).normalized()
ref = Vector((0, -1, 0))
palm = (ref - hand_dir * ref.dot(hand_dir)).normalized()
Zc, Yc = hand_dir, -palm
Xc = Yc.cross(Zc).normalized()
Yc = Zc.cross(Xc).normalized()
rot = Matrix(((Xc.x, Yc.x, Zc.x), (Xc.y, Yc.y, Zc.y), (Xc.z, Yc.z, Zc.z))).to_4x4()
pos = wrist_w + hand_dir * 0.02   # root embedded slightly into forearm end
old = bpy.data.objects.get('EDI_Hand_R_New')
if old: bpy.data.objects.remove(old, do_unlink=True)
hand, tips_local = hb.build_hand('EDI_Hand_R_New', side=1, curl_mode='grip')
hand.matrix_world = Matrix.Translation(pos) @ rot
bpy.ops.object.select_all(action='DESELECT')
hand.select_set(True); bpy.context.view_layer.objects.active = hand
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')
skinmat = body.material_slots[0].material
hand.data.materials.clear()
hand.data.materials.append(skinmat)
for p in hand.data.polygons: p.use_smooth = True
mw = hand.matrix_world
print('HAND_PLACED', tuple(round(v, 2) for v in mw.translation))

# ---------------- 3) SADDLE v2: knuckle ridge, tangent contact ----------------
# ridge = per z-slice, the dorsal-most (max local y) finger-zone verts
ridge = []
for zslice in (0.95, 1.00, 1.05, 1.10, 1.15):
    col = [v.co for v in hand.data.vertices if abs(v.co.z - zslice) < 0.045 and abs(v.co.x) < 0.45]
    if col:
        ridge.append(max(col, key=lambda c: c.y))
if len(ridge) >= 3:
    cen_local = sum(ridge, Vector()) / len(ridge)
    rod_c_local = cen_local + Vector((0, 0.040, 0))   # rod radius 0.045 -> 0.005 tangent penetration
    rod_dir_local = Vector((1, 0, 0.10)).normalized()  # across the hand width, slight tilt
    print('SADDLE_V2 ridge', len(ridge), 'cen_local', tuple(round(v, 3) for v in cen_local))
else:
    rod_c_local = Vector((0, 0.0, 1.02))
    rod_dir_local = Vector((1, 0, 0.1)).normalized()
    print('SADDLE_V2 fallback (ridge', len(ridge), ')')
rod_c = mw @ rod_c_local
cig_dir = (mw.to_3x3() @ rod_dir_local).normalized()
# contact verify: nearest finger-zone vert distance to rod axis
axis_p, axis_d = rod_c, cig_dir
best = 1e9
for v in hand.data.vertices:
    if v.co.z > 0.9:
        w = mw @ v.co
        t = (w - axis_p).dot(axis_d)
        perp = ((w - axis_p) - axis_d * t).length
        if -0.4 < t < 0.4:
            best = min(best, perp)
print('ROD_CONTACT nearest finger vert to axis:', round(best, 4), '(rod radius 0.045 -> contact if <=0.05)')
rod = bpy.data.objects['Cigarette']
rod.rotation_euler = cig_dir.to_track_quat('Z', 'Y').to_euler()
rod.location = rod_c
ash = bpy.data.objects['Ash']
ash.rotation_euler = cig_dir.to_track_quat('Z', 'Y').to_euler()
ash.location = rod_c + cig_dir * 0.36
emb = bpy.data.objects['Ember']
emb.location = rod_c + cig_dir * 0.47
emb.scale = (1.8, 1.8, 1.8)
gl = bpy.data.objects.get('EmberGlow')
if gl: gl.location = rod_c + cig_dir * 0.47
print('ROD_AT', tuple(round(v, 3) for v in rod.location), 'EMBER_AT', tuple(round(v, 3) for v in emb.location))

# ---------------- 4) rings re-seated on curled fingers ----------------
gun = bpy.data.materials.get('RingGunmetal')
for rn in ('Ring_new_index', 'Ring_new_ring'):
    o = bpy.data.objects.get(rn)
    if o: bpy.data.objects.remove(o, do_unlink=True)
def finger_pts(lx):
    kn = mw @ Vector((lx, 0.0, 0.90))
    col = [(mw @ v.co) for v in hand.data.vertices if abs(v.co.x - lx) < 0.075 and v.co.z > 0.95]
    tip = min(col, key=lambda c: (hand.matrix_world.inverted() @ c).z) if col else kn + Vector((0, 0, -0.5))
    return kn, tip
for rname, lx, major in (('Ring_new_index', -0.315, 0.056), ('Ring_new_ring', 0.105, 0.054)):
    kn, tip = finger_pts(lx)
    p = kn + (tip - kn) * 0.45
    d = (tip - kn).normalized()
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=0.013,
                                     location=p, major_segments=24, minor_segments=10)
    r = bpy.context.active_object
    r.name = rname
    r.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    if gun:
        r.data.materials.clear(); r.data.materials.append(gun)
    for poly in r.data.polygons: poly.use_smooth = True
    print('RING_PLACED', rname, tuple(round(v, 3) for v in p))

# ---------------- 5) full render ----------------
sc = bpy.context.scene
lights = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}
saved = {n: o.hide_render for n, o in lights.items()}
FACE_GROUP = ['FKey', 'FFill', 'CatchC', 'FRim', 'FEyeFill']
BODY_GROUP = ['Key', 'Fill', 'Rim', 'Rim2', 'HairRim', 'RimL']
def rig(which):
    for n, o in lights.items(): o.hide_render = saved[n]
    if which == 'face':
        for n in BODY_GROUP:
            if n in lights: lights[n].hide_render = True
        for n in FACE_GROUP:
            if n in lights: lights[n].hide_render = False
        if 'EmberGlow' in lights: lights['EmberGlow'].hide_render = False
cams = {o.name: o for o in bpy.data.objects if o.type == 'CAMERA'}
JOBS = [('front','CamFront','body',(810,1215)), ('face','CamFace','face',(1080,1080)),
        ('face34','CamFace34','face',(1080,1080)), ('hero34','CamHero','body',(810,1215)),
        ('suitdetail','CamSuit','body',(810,1215)), ('handdetail','CamHand','body',(810,1215)),
        ('side','CamSide','body',(810,1215)), ('back','CamBack','body',(810,1215))]
for tag, cname, which, res in JOBS:
    rig(which); sc.camera = cams[cname]
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = OUT + f'/stage420p_{tag}.png'
    bpy.ops.render.render(write_still=True)
    print('RENDERED', tag)
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
print('STAGE420P_V2_DONE')