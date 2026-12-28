import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
bpy.ops.object.select_all(action='DESELECT')
n = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.select_set(True); n += 1
bpy.ops.export_scene.fbx(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.fbx',
                         use_selection=True, use_mesh_modifiers=True,
                         path_mode='COPY', embed_textures=True)
print('FBX_EXPORTED', n, 'meshes')
