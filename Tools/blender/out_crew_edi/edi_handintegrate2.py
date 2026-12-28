#!/usr/bin/env python3
"""
edi_handintegrate2.py — stage420p: integrate the clean parametric right hand
(hand_builder.py grip variant) into the CRW_EDI blend + reseat props + full render.

Replaces the malformed FBX-chain hand (fused lobes, absent thumb) with the
tested parametric hand. Props (cigarette saddle rod, ash, ember, glow, rings)
recomputed against the NEW hand geometry. Left hand = old mesh, disclosed.
Glare compositor (stage420p) already saved in the blend.

Run: blender -b -P edi_handintegrate2.py
"""
import bpy, sys, math, os
from mathutils import Vector, Matrix

REPO = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender'
OUT = REPO + r'/out_crew_edi'
sys.path.insert(0, REPO)
import hand_builder as hb

bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
arm = bpy.data.objects['deform']
body = bpy.data.objects['crw_edi_blackice_v02Mesh']

# ---------------- 1) posed hand frame (same math as validated probe) ----------------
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
pos = wrist_w + hand_dir * 0.15

# remove any prior integration attempt
old = bpy.data.objects.get('EDI_Hand_R_New')
if old:
    bpy.data.objects.remove(old, do_unlink=True)

# ---------------- 2) build + place grip hand ----------------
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
palm_c = mw @ Vector((0, 0, 0.45))
dorsal = -palm
print('HAND_PLACED', tuple(round(v, 2) for v in mw.translation), 'palm_c', tuple(round(v, 2) for v in palm_c), 'dorsal', tuple(round(v, 2) for v in dorsal))

# ---------------- 3) cigarette saddle rod on NEW hand ----------------
cand = [mw @ v.co for v in hand.data.vertices if v.co.z > 0.95]
sad = [v for v in cand if (v - palm_c).dot(dorsal) > 0.05]
if len(sad) >= 6:
    cen = sum(sad, Vector()) / len(sad)
    rod_c = cen + dorsal * 0.045
    print('SADDLE verts', len(sad), 'cen', tuple(round(v, 3) for v in cen))
else:
    # fallback: midpoint of index+middle finger mid-region, pushed dorsal
    idx_col = [mw @ v.co for v in hand.data.vertices if abs((mw.inverted() @ v.co).x + 0.315) < 0.09 and v.co.z > 0.95] if False else []
    rod_c = palm_c + dorsal * 0.35 + hand_dir * 0.25
    print('SADDLE fallback (verts', len(sad), ')')
cig_dir = hand_dir
rod = bpy.data.objects['Cigarette']
rod.rotation_euler = cig_dir.to_track_quat('Z', 'Y').to_euler()
rod.location = rod_c + cig_dir * 0.125
ash = bpy.data.objects['Ash']
ash.rotation_euler = cig_dir.to_track_quat('Z', 'Y').to_euler()
ash.location = rod_c + cig_dir * 0.48
emb = bpy.data.objects['Ember']
emb.location = rod_c + cig_dir * 0.62
emb.scale = (1.8, 1.8, 1.8)
gl = bpy.data.objects.get('EmberGlow')
if gl: gl.location = rod_c + cig_dir * 0.62
print('ROD_AT', tuple(round(v, 3) for v in rod.location), 'EMBER_AT', tuple(round(v, 3) for v in emb.location))

# ---------------- 4) rings: fresh tori sized to NEW finger radii ----------------
gun = bpy.data.materials.get('RingGunmetal')
for rn in ('Ring_finger1-2.R', 'Ring_finger3-2.R'):
    o = bpy.data.objects.get(rn)
    if o: bpy.data.objects.remove(o, do_unlink=True)
# index + ring finger knuckle/tip world positions (local x -0.315 / +0.105)
def finger_pts(lx):
    kn = mw @ Vector((lx, 0.0, 0.90))
    col = [ (mw @ v.co) for v in hand.data.vertices if abs(v.co.x - lx) < 0.075 and v.co.z > 0.95 ]
    tip = min(col, key=lambda c: (hand.matrix_world.inverted() @ c).z) if col else kn + Vector((0,0,-0.5))
    return kn, tip
ring_data = [('Ring_new_index', -0.315, 0.056), ('Ring_new_ring', 0.105, 0.054)]
for rname, lx, major in ring_data:
    kn, tip = finger_pts(lx)
    p = kn + (tip - kn) * 0.45
    d = (tip - kn).normalized()
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=0.013,
                                     location=p, major_segments=24, minor_segments=10)
    r = bpy.context.active_object
    r.name = rname
    r.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    if gun:
        r.data.materials.clear()
        r.data.materials.append(gun)
    for poly in r.data.polygons: poly.use_smooth = True
    print('RING_PLACED', rname, tuple(round(v, 3) for v in p))

# ---------------- 5) full render (8 views, rig logic) ----------------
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
print('STAGE420P_DONE')