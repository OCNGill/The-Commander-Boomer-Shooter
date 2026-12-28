import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
for mat in bpy.data.materials:
    if not mat.use_nodes: continue
    bsdf = next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'), None)
    if not bsdf: continue
    vals = {}
    for k in ('Roughness','Coat Weight','Specular IOR Level','Metallic','Sheen Weight'):
        if k in bsdf.inputs: vals[k] = round(bsdf.inputs[k].default_value, 3)
    bc = bsdf.inputs['Base Color']
    col = tuple(round(c,3) for c in bc.default_value[:3]) if not bc.links else 'LINKED'
    print('MAT', mat.name, vals, 'base', col)
