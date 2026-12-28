import bpy, os, sys

for label, path in [
    ("V02_ORIGINAL", r"Tools/blender/out_crew_edi/CRW_EDI_BLACKICE_v02.fbx"),
    ("HAIRPASS2", os.path.join(os.environ["LOCALAPPDATA"], "hermes", "cache", "scratch", "EDI_v02_hairpass2.fbx")),
]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.abspath(path))
    tot, hair = 0, None
    for o in bpy.data.objects:
        if o.type == 'MESH':
            t = len(o.data.polygons)
            tot += t
            if "long01" in o.name.lower():
                hair = (o.name, t)
    print("[FBXCOUNT] %s total_tris=%d objects=%d hair=%s" % (label, tot, len(bpy.data.objects), hair))
