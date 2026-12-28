#!/usr/bin/env python3
"""
edi_packfix2.py — defensive packaging-correctness pass (gate-5 top defects), v2.
Handles both prior-run states (saved/unsaved). Fixes: ring mats, hand tris (bake+decimate
to ~8k), bone-parent hand to wrist.R + props to hand, re-render 8, save (POSE), export (REST).
Export mechanism: arm.data.pose_position='REST' (NOT the operator kwarg — unrecognized in 4.2).
"""
import bpy, sys, math
from mathutils import Vector

REPO = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender'
OUT = REPO + r'/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
arm = bpy.data.objects['deform']
hand = bpy.data.objects['EDI_Hand_R_New']

def tri_count(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)

# ---------------- 1) ring materials (idempotent) ----------------
gun = bpy.data.materials.get('RingGunmetal') or bpy.data.materials.get('Gunmetal.002')
if gun is None:
    for m in bpy.data.materials:
        if 'gun' in m.name.lower() or 'metal' in m.name.lower():
            gun = m; break
if gun is None:
    gun = bpy.data.materials.new('RingGunmetal')
    gun.use_nodes = True
    b = next(n for n in gun.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (0.08, 0.08, 0.09, 1.0)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.35
for rn in ('Ring_new_index', 'Ring_new_ring'):
    r = bpy.data.objects.get(rn)
    if r:
        r.data.materials.clear(); r.data.materials.append(gun)
        print('RING_MAT', rn, '->', gun.name, 'slots', len(r.data.materials))

# ---------------- 2) hand tris: bake remaining subsurf, then decimate to ~8k ----------------
for m in list(hand.modifiers):
    if m.type == 'SUBSURF':
        m.levels = 1; m.render_levels = 1
        bpy.ops.object.select_all(action='DESELECT')
        hand.select_set(True); bpy.context.view_layer.objects.active = hand
        bpy.ops.object.modifier_apply(modifier=m.name)
        print('SUBSURF_BAKED', m.name)
tc = tri_count(hand)
print('HAND_TRIS_BEFORE_DECIMATE', tc, 'verts', len(hand.data.vertices))
if tc > 10000:
    ratio = 8000.0 / tc
    bpy.ops.object.select_all(action='DESELECT')
    hand.select_set(True); bpy.context.view_layer.objects.active = hand
    dm = hand.modifiers.new('Decimate', 'DECIMATE')
    dm.decimate_type = 'COLLAPSE'
    dm.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=dm.name)
    tc = tri_count(hand)
    print('HAND_DECIMATED ratio', round(ratio, 3), '-> tris', tc, 'verts', len(hand.data.vertices))

# ---------------- 3) bone-parent hand + props (idempotent) ----------------
if hand.parent is None or hand.parent_type != 'BONE':
    bpy.context.view_layer.objects.active = arm
    arm.data.bones.active = arm.data.bones['wrist.R']
    bpy.ops.object.select_all(action='DESELECT')
    hand.select_set(True); arm.select_set(True)
    bpy.ops.object.parent_set(type='BONE', keep_transform=True)
print('HAND_PARENT', hand.parent.name if hand.parent else None, hand.parent_type, hand.parent_bone,
      'world', tuple(round(v, 2) for v in hand.matrix_world.translation))
prop_names = ['Cigarette', 'Ash', 'Ember', 'EmberGlow', 'Ring_new_index', 'Ring_new_ring']
unparented = [pn for pn in prop_names if (o := bpy.data.objects.get(pn)) and o.parent is None]
if unparented:
    bpy.context.view_layer.objects.active = hand
    bpy.ops.object.select_all(action='DESELECT')
    for pn in unparented:
        bpy.data.objects[pn].select_set(True)
    hand.select_set(True)
    bpy.ops.object.parent_set(type='OBJECT', keep_transform=True)
for pn in prop_names:
    o = bpy.data.objects.get(pn)
    if o: print('PROP_PARENT', pn, '->', o.parent.name if o.parent else None)

# ---------------- 4) re-render 8 ----------------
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
print('BLEND_SAVED_POSE')

# ---------------- 5) FBX export at REST (armature attribute mechanism) ----------------
arm.data.pose_position = 'REST'
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
export_obs = []
for o in bpy.data.objects:
    if o.type in ('MESH', 'ARMATURE') and not o.name.startswith(('Floor', 'Plane', 'Cam')):
        o.select_set(True); export_obs.append(o.name)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(
    filepath=OUT + r'/CRW_EDI_BLACKICE_v02.fbx',
    use_selection=True, mesh_smooth_type='FACE', add_leaf_bones=False,
    bake_anim=False, path_mode='COPY', embed_textures=True)
arm.data.pose_position = 'POSE'
print('FBX_EXPORTED', len(export_obs), 'objects (rest pose)')
print('PACKFIX2_DONE')