import bpy, json, sys

out = {"objects": []}
for ob in bpy.data.objects:
    if "long01" in ob.name.lower() or "hair" in ob.name.lower():
        info = {"name": ob.name, "type": ob.type}
        if ob.type == 'MESH':
            info["base_tris"] = len(ob.data.polygons)
            info["base_verts"] = len(ob.data.vertices)
            info["modifiers"] = [
                {"name": m.name, "type": m.type,
                 "levels": getattr(m, "levels", None),
                 "ratio": getattr(m, "ratio", None)}
                for m in ob.modifiers
            ]
            # evaluated (all modifiers) tri count
            try:
                dg = bpy.context.evaluated_depsgraph_get()
                ev = ob.evaluated_get(dg)
                me = ev.to_mesh()
                info["eval_tris"] = len(me.polygons)
                ev.to_mesh_clear()
            except Exception as e:
                info["eval_tris_error"] = str(e)
        out["objects"].append(info)

print("[HAIRPROBE] " + json.dumps(out))
print("[HAIRPROBE] TOTAL_OBJECTS=%d" % len(bpy.data.objects))
