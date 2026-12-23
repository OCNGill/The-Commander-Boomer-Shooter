import bpy, json, os, shutil

SRC = os.path.join(os.environ["LOCALAPPDATA"], "hermes", "cache", "scratch", "EDI_v02_probe_copy.blend")
FBX = r"Tools/blender/out_crew_edi/CRW_EDI_BLACKICE_v03_hairpass.fbx"

bpy.ops.wm.open_mainfile(filepath=SRC)
ob = bpy.data.objects["long01Mesh"]
sub = ob.modifiers.get("HairSmooth")
print("[HAIRPASS2] subsurf viewport_levels=%s render_levels=%s" % (
    getattr(sub, "levels", None), getattr(sub, "render_levels", None)))

# Insert Decimate BELOW Subsurf (decimate first, subdivide second).
dec = ob.modifiers.new(name="HairDecimate", type='DECIMATE')
dec.ratio = 0.5
ob.modifiers.move(len(ob.modifiers) - 1, 0)  # move to front (applied first)
print("[HAIRPASS2] modifier_order=%s" % [m.name for m in ob.modifiers])

# Save candidate blend (v02 original untouched - source was a scratch copy).
CAND_BLEND = r"Tools/blender/out_crew_edi/CRW_EDI_BLACKICE_v03_hairpass.blend"
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(CAND_BLEND))
print("[HAIRPASS2] CANDIDATE_BLEND_SAVED %s" % CAND_BLEND)

# Rest-pose export (mechanism proven in edi_export420.py).
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        o.data.pose_position = 'REST'

FBX_ABS = os.path.abspath(FBX)
os.makedirs(os.path.dirname(FBX_ABS), exist_ok=True)
bpy.ops.export_scene.fbx(
    filepath=FBX_ABS, use_selection=False,
    use_visible=False, apply_scale_options='FBX_SCALE_ALL',
    bake_space_transform=False, object_types={'MESH', 'ARMATURE'},
    use_mesh_modifiers=True, mesh_smooth_type='FACE',
)
print("[HAIRPASS2] EXPORTED %s bytes=%d" % (FBX, os.path.getsize(FBX)))

# Fresh re-import verification (packaging-audit rule).
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX)
tot = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        t = len(o.data.polygons)
        tot += t
        if "long01" in o.name.lower():
            print("[HAIRPASS2] REIMPORT long01Mesh tris=%d verts=%d" % (t, len(o.data.vertices)))
print("[HAIRPASS2] REIMPORT_TOTAL_TRIS=%d OBJECTS=%d" % (tot, len(bpy.data.objects)))
