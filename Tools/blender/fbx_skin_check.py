import bpy, sys

path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=path)
meshes = [(o.name, len(o.data.vertices), len(o.vertex_groups), [m.type for m in o.modifiers])
          for o in bpy.data.objects if o.type == 'MESH']
for m in meshes:
    print("MESH", m)
arms = [(o.name, len(o.data.bones)) for o in bpy.data.objects if o.type == 'ARMATURE']
print("ARMATURES", arms)
print("TOTAL_OBJECTS", len(bpy.data.objects))
print("FBX_CHECK_DONE")
