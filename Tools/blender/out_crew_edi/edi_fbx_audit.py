import bpy
from mathutils import Vector, kdtree
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=OUT + '/CRW_EDI_BLACKICE_v02.fbx')
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
print('IMPORT armatures', len(arms), 'meshes', len(meshes))
arm = arms[0] if arms else None
hand = bpy.data.objects.get('EDI_Hand_R_New')
print('HAND exists', hand is not None)
# 1) rest wrist world pos vs hand origin
if arm and hand:
    wb = arm.data.bones.get('wrist.R')
    if wb:
        wrist_w = arm.matrix_world @ wb.matrix_local.translation
        d = (hand.matrix_world.translation - wrist_w).length
        print('REST_WRIST', tuple(round(v,2) for v in wrist_w), 'HAND_ORIGIN', tuple(round(v,2) for v in hand.matrix_world.translation), 'DIST', round(d,4))
# 2) nearest body vert to hand (KD-tree, world space)
body = [m for m in meshes if m != hand]
if hand:
    hw = hand.matrix_world
    best = 1e9
    for v in hand.data.vertices:
        w = hw @ v.co
        for m in body:
            loc = m.matrix_world.inverted() @ w
            ok, loc2, nidx, dist = m.closest_point_on_mesh(loc)
            if ok:
                best = min(best, dist)
    print('HAND_TO_NEAREST_BODY_VERT', round(best, 4), '(gate5 found 2.75 detached)')
# 3) ring materials
for rn in ('Ring_new_index', 'Ring_new_ring'):
    r = bpy.data.objects.get(rn)
    if r:
        print('RING_MAT', rn, 'slots', len(r.data.materials), [m.name for m in r.data.materials])
# 4) tri counts per mesh + total
tot = 0
for m in sorted(meshes, key=lambda x: -sum(len(p.vertices)-2 for p in x.data.polygons))[:8]:
    t = sum(len(p.vertices)-2 for p in m.data.polygons)
    tot += t
    print('MESH_TRIS', m.name, t, 'verts', len(m.data.vertices))
allt = sum(sum(len(p.vertices)-2 for p in m.data.polygons) for m in meshes)
print('TOTAL_TRIS', allt, '(gate5 found 239,166; spec 25-35k)')
if hand:
    print('HAND_TRIS', sum(len(p.vertices)-2 for p in hand.data.polygons), 'verts', len(hand.data.vertices), '(gate5 found 130,688/65,356)')
print('AUDIT_DONE')
