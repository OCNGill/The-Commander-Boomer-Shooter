import bpy
from mathutils import Vector
import math, itertools
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
FCH = ['finger1','finger2','finger3','finger4','finger5']
def zero():
    for bn in arm.pose.bones:
        if bn.name.startswith(tuple(FCH)): bn.rotation_euler = (0,0,0)
    bpy.context.view_layer.update()
def tip(bn):
    b = arm.pose.bones[bn]
    return arm.matrix_world @ (b.matrix @ Vector((0, b.length, 0)))
def setchain(f, x, z, joints=(1,2,3)):
    for j in joints:
        b = arm.pose.bones[f+'-'+str(j)+'.R']
        b.rotation_euler = (math.radians(x), 0, math.radians(z))
def measure(tag):
    bpy.context.view_layer.update()
    i, m = tip('finger1-3.R'), tip('finger2-3.R')
    t = tip('finger5-3.R')
    d_im = (i-m).length; d_ti = (t-i).length; d_tm = (t-m).length
    print(f'GRIP {tag} | idx-mid {d_im:.3f} | thumb-idx {d_ti:.3f} | thumb-mid {d_tm:.3f}')
    return d_im, d_ti, d_tm

zero()
best = None
# flexion x depth, adduction z (idx +, mid -), thumb opposition
for x, iz, mz in itertools.product((-40,-50), (+30,+45), (-30,-45)):
    zero()
    setchain('finger1', x, iz); setchain('finger2', x, mz)
    d = measure(f'x{x} iz{iz:+d} mz{mz:+d} fullchain')
    if best is None or d[0] < best[0]: best = (d[0], f'x{x} iz{iz:+d} mz{mz:+d}')
print('BEST fullchain:', best)
# MCP-only adduction (swing whole finger) vs full chain
for x, iz, mz in itertools.product((-45,), (+40,), (-40,)):
    zero()
    setchain('finger1', x, 0, joints=(1,)); setchain('finger1', x, iz, joints=(2,3))
    # redo properly: MCP adduction only on joint1, flexion on all
    zero()
    for j in (1,2,3): arm.pose.bones['finger1-'+str(j)+'.R'].rotation_euler = (math.radians(x),0,0)
    arm.pose.bones['finger1-1.R'].rotation_euler.z = math.radians(iz)
    for j in (1,2,3): arm.pose.bones['finger2-'+str(j)+'.R'].rotation_euler = (math.radians(x),0,0)
    arm.pose.bones['finger2-1.R'].rotation_euler.z = math.radians(mz)
    d = measure('MCP-only adduct x-45 iz+40 mz-40')
# thumb opposition search (on top of best-ish base x-45 iz+40 mz-40)
zero()
for j in (1,2,3): arm.pose.bones['finger1-'+str(j)+'.R'].rotation_euler = (math.radians(-45),0,0)
arm.pose.bones['finger1-1.R'].rotation_euler.z = math.radians(40)
for j in (1,2,3): arm.pose.bones['finger2-'+str(j)+'.R'].rotation_euler = (math.radians(-45),0,0)
arm.pose.bones['finger2-1.R'].rotation_euler.z = math.radians(-40)
for f in ('finger3','finger4'):
    for j in (1,2,3): arm.pose.bones[f+'-'+str(j)+'.R'].rotation_euler = (math.radians(-18),0,0)
for tz, tx in itertools.product((-25,+25), (-20,-35)):
    zero()
    for j in (1,2,3): arm.pose.bones['finger1-'+str(j)+'.R'].rotation_euler = (math.radians(-45),0,0)
    arm.pose.bones['finger1-1.R'].rotation_euler.z = math.radians(40)
    for j in (1,2,3): arm.pose.bones['finger2-'+str(j)+'.R'].rotation_euler = (math.radians(-45),0,0)
    arm.pose.bones['finger2-1.R'].rotation_euler.z = math.radians(-40)
    for f in ('finger3','finger4'):
        for j in (1,2,3): arm.pose.bones[f+'-'+str(j)+'.R'].rotation_euler = (math.radians(-18),0,0)
    setchain('finger5', tx, tz)
    measure(f'thumb x{tx} z{tz:+d}')
