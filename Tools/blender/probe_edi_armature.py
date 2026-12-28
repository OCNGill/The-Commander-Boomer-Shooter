import bpy, sys

path = r"C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter\Tools\blender\out_crew_edi\CRW_EDI_BLACKICE_v03_hairpass.blend"
bpy.ops.wm.open_mainfile(filepath=path)
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
print("ARMATURES:", [(o.name, len(o.data.bones)) for o in arms])
for o in arms:
    names = [b.name for b in o.data.bones]
    print("BONES(%d):" % len(names), names)
    hands = [n for n in names if 'hand' in n.lower() or 'finger' in n.lower() or 'thumb' in n.lower() or 'index' in n.lower() or 'middle' in n.lower() or 'ring' in n.lower() or 'pinky' in n.lower() or 'palm' in n.lower()]
    print("HAND-RELATED:", hands)
meshes = [(o.name, len(o.data.polygons)) for o in bpy.data.objects if o.type == 'MESH']
print("MESHES:", meshes)
print("PROBE_DONE")
