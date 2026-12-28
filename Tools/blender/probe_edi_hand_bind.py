import bpy
from collections import Counter

path = r"C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter\Tools\blender\out_crew_edi\CRW_EDI_BLACKICE_v03_hairpass.blend"
bpy.ops.wm.open_mainfile(filepath=path)

for name in ('EDI_Hand_R_New', 'crw_edi_blackice_v02Mesh'):
    o = bpy.data.objects.get(name)
    if not o or o.type != 'MESH':
        print(name, "MISSING"); continue
    cnt = Counter()
    for v in o.data.vertices:
        best = None; best_w = 0.0
        for g in v.groups:
            if g.weight > best_w:
                best_w = g.weight; best = o.vertex_groups[g.group].name
        cnt[best] += 1
    print("==", name, "verts", len(o.data.vertices))
    for k, n in cnt.most_common():
        if k and ('finger' in k.lower() or 'metacarpal' in k.lower() or 'wrist' in k.lower() or 'hand' in k.lower()):
            print("  ", k, n)
    print("   groups_total:", len(o.vertex_groups))
print("PROBE_DONE")
