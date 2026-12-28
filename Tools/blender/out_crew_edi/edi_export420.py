import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
# reset to REST pose for game-asset export (grip pose is a presentation pose; engine re-poses at runtime)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for b in arm.pose.bones:
    b.rotation_euler = (0,0,0); b.rotation_quaternion = (1,0,0,0); b.location = (0,0,0)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
n = 0
for o in bpy.data.objects:
    if o.type in ('MESH','ARMATURE') and not o.name.startswith('Plane'):
        o.select_set(True); n += 1
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.fbx', use_selection=True,
    mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, path_mode='COPY', embed_textures=True)
print('FBX_EXPORTED', n, 'mesh+arm objects (rest pose)')
