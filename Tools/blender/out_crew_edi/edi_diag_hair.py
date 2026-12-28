import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
mat = bpy.data.materials['long01']
nt = mat.node_tree
print('=== ALL MATERIALS named long* ===')
for m in bpy.data.materials:
    if 'long' in m.name.lower(): print('MAT', m.name, 'users', m.users)
print('=== NODES ===')
for n in nt.nodes:
    extra = ''
    if n.type == 'OUTPUT_MATERIAL': extra = f'is_active={getattr(n, "is_active_output", "?")} target={getattr(n, "target", "?")}'
    if n.type == 'BSDF_PRINCIPLED': extra = f'metal={round(n.inputs["Metallic"].default_value,2)} rough={round(n.inputs["Roughness"].default_value,2)}'
    print('NODE', n.name, n.type, extra)
print('=== LINKS ===')
for l in nt.links:
    print('LINK', l.from_node.name + '.' + l.from_socket.name, '->', l.to_node.name + '.' + l.to_socket.name)
print('=== MESH ATTRIBUTES ===')
hair = bpy.data.objects['long01Mesh']
print('ATTRS', [(a.name, a.domain, a.data_type) for a in hair.data.attributes])
print('MAT_SLOTS_ON_OBJ', [(s.name, s.link) for s in hair.material_slots])
