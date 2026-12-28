import bpy
from collections import Counter
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
body = bpy.data.objects['crw_edi_blackice_v02Mesh']
print('SLOTS', [(i, s.material.name if s.material else None) for i, s in enumerate(body.material_slots)])
cnt = Counter(p.material_index for p in body.data.polygons)
print('FACE_COUNTS', dict(cnt))
# METALLIC corruption fix: FBX import chain left skin/brows/lashes at Metallic 1.0 (mirror-shading = waxy skin + brow smudges)
for name in ('crw_edi_blackice_v02', 'eyebrow003', 'eyelashes03', 'long01'):
    mat = bpy.data.materials.get(name)
    if not mat or not mat.use_nodes: print('SKIP', name); continue
    b = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b and 'Metallic' in b.inputs:
        old = b.inputs['Metallic'].default_value
        if old > 0:
            b.inputs['Metallic'].default_value = 0.0
            print('FIX_METALLIC', name, old, '-> 0.0')
# SUIT roughness: 0.12 -> 0.18 (kill blown specular streaks, keep latex sheen)
mat = bpy.data.materials.get('EDI_Suit')
if mat and mat.use_nodes:
    b = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b:
        print('SUIT_ROUGH', round(b.inputs['Roughness'].default_value,3), '-> 0.18')
        b.inputs['Roughness'].default_value = 0.18
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
print('MATFIX_DONE')
