import bpy
from mathutils import Vector
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out/hand_test'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/hand_test.blend')
# canonical: palm faces -Y, fingers +Z, knuckle line z=0.90
for hname in ('Hand_relaxed', 'Hand_grip'):
    h = bpy.data.objects.get(hname)
    if not h: print('MISSING', hname); continue
    vs = h.data.vertices
    print(hname, 'verts', len(vs))
    # per-finger column: find the LOWEST-z vertex in each x-column (the fingertip region)
    for fname, fx in (('index', -0.315), ('middle', -0.105), ('ring', 0.105), ('pinky', 0.315)):
        col = [v.co for v in vs if abs(v.co.x - fx) < 0.075 and v.co.z > 0.85]
        if col:
            tip = min(col, key=lambda c: c.z)
            top = max(col, key=lambda c: c.z)
            print(f'  {fname}: tip(z-min) ({tip.x:.2f},{tip.y:.2f},{tip.z:.2f}) | col z-range {top.z:.2f}..{tip.z:.2f}')
    # thumb region: x > 0.35
    thumb = [v.co for v in vs if v.co.x > 0.33 and v.co.z > 0.3]
    if thumb:
        ttip = min(thumb, key=lambda c: c.z)
        print(f'  thumb: lowest ({ttip.x:.2f},{ttip.y:.2f},{ttip.z:.2f}) y-range {min(c.y for c in thumb):.2f}..{max(c.y for c in thumb):.2f}')
