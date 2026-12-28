import bpy
from mathutils import Vector
import math
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

print('=== HAND BONES (all .R) ===')
hand_bones = [b.name for b in arm.pose.bones if ('finger' in b.name or 'thumb' in b.name.lower() or 'wrist' in b.name or 'hand' in b.name) and b.name.endswith('.R')]
for n in sorted(hand_bones): print('HB', n)

def tip(bn):
    b = arm.pose.bones.get(bn)
    if not b: return Vector((0,0,0))
    return arm.matrix_world @ (b.matrix @ Vector((0, b.length, 0)))

FCH = ['finger1','finger2','finger3','finger4','finger5']
saved = {}
print('=== POSED (current) ===')
print('idx-mid tip dist:', round((tip('finger1-3.R')-tip('finger2-3.R')).length, 4))
# zero all finger rotations -> rest
for bn in arm.pose.bones:
    if bn.name.startswith(tuple(FCH)):
        saved[bn.name] = tuple(bn.rotation_euler)
        bn.rotation_euler = (0,0,0)
bpy.context.view_layer.update()
print('=== REST (fingers zeroed) ===')
print('idx-mid tip dist:', round((tip('finger1-3.R')-tip('finger2-3.R')).length, 4))
print('mid-pinky tip dist:', round((tip('finger2-3.R')-tip('finger4-3.R')).length, 4))
# what is finger5? compare tip positions relative to hand
w = tip('wrist.R')
for f in FCH:
    t = tip(f+'-3.R')
    print('F5CHECK', f, 'tip', tuple(round(v,2) for v in t), 'dist-from-wrist', round((t-w).length,3))

print('=== ADDUCTION SIGN FIND (moderate flexion x=-30 all chains) ===')
for f in FCH:
    for j in (1,2,3):
        arm.pose.bones[f+'-'+str(j)+'.R'].rotation_euler = (math.radians(-30),0,0)
bpy.context.view_layer.update()
base = (tip('finger1-3.R')-tip('finger2-3.R')).length
print('flex-only idx-mid:', round(base,4))
for iz, mz in ((+15,-15),(+15,+15),(-15,-15),(-15,+15)):
    arm.pose.bones['finger1-2.R'].rotation_euler.z = math.radians(iz)
    arm.pose.bones['finger1-3.R'].rotation_euler.z = math.radians(iz)
    arm.pose.bones['finger2-2.R'].rotation_euler.z = math.radians(mz)
    arm.pose.bones['finger2-3.R'].rotation_euler.z = math.radians(mz)
    bpy.context.view_layer.update()
    d = (tip('finger1-3.R')-tip('finger2-3.R')).length
    print(f'SIGN idx_z={iz:+d} mid_z={mz:+d} -> idx-mid {round(d,4)}')
    arm.pose.bones['finger1-2.R'].rotation_euler.z = 0
    arm.pose.bones['finger1-3.R'].rotation_euler.z = 0
    arm.pose.bones['finger2-2.R'].rotation_euler.z = 0
    arm.pose.bones['finger2-3.R'].rotation_euler.z = 0
bpy.context.view_layer.update()

print('=== SHAPE KEYS (body) ===')
body = bpy.data.objects.get('crw_edi_blackice_v02Mesh')
if body and body.data.shape_keys:
    print('SHAPEKEYS', len(body.data.shape_keys.key_blocks), [k.name for k in body.data.shape_keys.key_blocks][:40])
else:
    print('SHAPEKEYS none')

print('=== HAIR MATERIALS ===')
hair = bpy.data.objects.get('long01Mesh')
if hair:
    for s in hair.material_slots:
        mat = s.material
        if mat and mat.use_nodes:
            nodes = [(n.type, n.name) for n in mat.node_tree.nodes]
            print('HAIRMAT', s.name or mat.name, nodes[:8])
