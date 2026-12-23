import bpy, math
from mathutils import Vector

SRC = r"C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter\Tools\blender\out_crew_edi\CRW_EDI_BLACKICE_v03_hairpass.blend"
OUT_BLEND = r"C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter\Tools\blender\out_crew_edi\CRW_EDI_BLACKICE_v04_handbind.blend"
OUT_FBX = r"C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter\Tools\blender\out_crew_edi\CRW_EDI_BLACKICE_v04_handbind.fbx"

bpy.ops.wm.open_mainfile(filepath=SRC)

hand = bpy.data.objects["EDI_Hand_R_New"]
arm = bpy.data.objects["deform"]
print("HAND parent:", hand.parent.name if hand.parent else None)
print("HAND modifiers:", [(m.type, getattr(m, "object", None).name if m.type == "ARMATURE" else "") for m in hand.modifiers])
print("HAND groups before:", len(hand.vertex_groups))

CANDIDATES = ["wrist.R", "lowerarm02.R"]
for f in range(1, 6):
    CANDIDATES.append("metacarpal%d.R" % f)
    for s in range(1, 4):
        CANDIDATES.append("finger%d-%d.R" % (f, s))

segs = []
for name in CANDIDATES:
    pb = arm.pose.bones.get(name)
    if not pb:
        print("MISSING BONE", name); continue
    segs.append((name,
                 pb.matrix @ Vector((0.0, 0.0, 0.0)),
                 pb.matrix @ Vector((0.0, 0.0, pb.length))))

def point_seg_dist(p, a, b):
    ab = b - a
    denom = ab.length_squared
    t = 0.0 if denom == 0 else max(0.0, min(1.0, (p - a).dot(ab) / denom))
    return (p - (a + ab * t)).length

# (re)build groups for candidates only
for name, _, _ in segs:
    if name not in hand.vertex_groups:
        hand.vertex_groups.new(name=name)

EPS = 0.004  # m^2 softening
arm_inv = arm.matrix_world.inverted()
assigned = 0
for vi, v in enumerate(hand.data.vertices):
    p = arm_inv @ (hand.matrix_world @ v.co)
    scored = sorted(((1.0 / (point_seg_dist(p, a, b) ** 2 + EPS), name) for name, a, b in segs),
                    reverse=True)[:4]
    total = sum(w for w, _ in scored)
    for w, name in scored:
        hand.vertex_groups[name].add([vi], w / total, "REPLACE")
    assigned += 1
print("BOUND verts:", assigned)

if not any(m.type == "ARMATURE" for m in hand.modifiers):
    mod = hand.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm
    print("Armature modifier added")

# Deformation smoke test: curl finger2, verify evaluated mesh moves sanely.
bpy.ops.object.select_all(action="DESELECT")
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
pb = arm.pose.bones["finger2-1.R"]
rest = pb.rotation_euler.copy()
pb.rotation_euler = (math.radians(80.0), 0.0, 0.0)
dg = bpy.context.evaluated_depsgraph_get()
ev = hand.evaluated_get(dg)
evm = ev.to_mesh()
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9)); bad = 0
for v in evm.vertices:
    if any(not math.isfinite(c) for c in v.co):
        bad += 1
    mn = Vector((min(mn.x, v.co.x), min(mn.y, v.co.y), min(mn.z, v.co.z)))
    mx = Vector((max(mx.x, v.co.x), max(mx.y, v.co.y), max(mx.z, v.co.z)))
nverts = len(evm.vertices)
ev.to_mesh_clear()
pb.rotation_euler = rest
print("CURL_TEST verts=%d bad=%d dims=(%.4f, %.4f, %.4f)" % (nverts, bad, mx.x - mn.x, mx.y - mn.y, mx.z - mn.z))
bpy.ops.object.mode_set(mode="OBJECT")

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.fbx(filepath=OUT_FBX, use_selection=False, add_leaf_bones=False)
print("SAVED", OUT_BLEND)
print("EXPORTED", OUT_FBX)
print("HAND_BIND_DONE")
