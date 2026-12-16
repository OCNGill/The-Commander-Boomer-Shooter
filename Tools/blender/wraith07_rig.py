#!/usr/bin/env python3
"""
wraith07_rig.py — WRAITH-07 Phase 5: armature + rigid hard-surface binding.

Loads WRAITH07_weather.blend (most complete geometry: 99 parts + greebles + cables),
builds a humanoid armature matched to the blockout layout, binds every part
RIGIDLY to its nearest bone via per-bone vertex groups (weight 1.0 — the correct
binding for hard-surface armor; auto-weights would smear plates across joints),
joins into one skeletal mesh, exports game-ready FBX + Workbench turntable proof.

Headless: blender -b -P wraith07_rig.py
"""
import bpy
import math
import os
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("WRAITH07_SRC", os.path.join(SCRIPT_DIR, "WRAITH07_weather.blend"))
OUT = os.environ.get("WRAITH07_OUT", SCRIPT_DIR)

bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene

# ---------------------------------------------------------------- bone table
# (name, head, tail, parent) — layout from the blockout constants
BONES = [
    ("root",        (0, 0, 0),        (0, 0.25, 0),      None),
    ("hips",        (0, 0, 0.98),     (0, 0, 1.10),      "root"),
    ("spine",       (0, 0, 1.12),     (0, 0, 1.28),      "hips"),
    ("chest",       (0, 0, 1.30),     (0, 0, 1.52),      "spine"),
    ("neck",        (0, 0, 1.56),     (0, 0, 1.66),      "chest"),
    ("head",        (0, 0, 1.68),     (0, 0, 1.90),      "neck"),
    ("clavicle.L",  (0.06, 0, 1.50),  (0.20, 0, 1.50),   "chest"),
    ("upper_arm.L", (0.26, 0, 1.49),  (0.275, 0, 1.20),  "clavicle.L"),
    ("forearm.L",   (0.29, 0, 1.19),  (0.295, 0, 0.95),  "upper_arm.L"),
    ("hand.L",      (0.295, 0, 0.93), (0.30, 0, 0.82),   "forearm.L"),
    ("clavicle.R",  (-0.06, 0, 1.50), (-0.20, 0, 1.50),  "chest"),
    ("upper_arm.R", (-0.26, 0, 1.49), (-0.275, 0, 1.20), "clavicle.R"),
    ("forearm.R",   (-0.29, 0, 1.19), (-0.295, 0, 0.95), "upper_arm.R"),
    ("hand.R",      (-0.295, 0, 0.93), (-0.30, 0, 0.82), "forearm.R"),
    ("thigh.L",     (0.115, 0, 0.92), (0.115, 0, 0.55),  "hips"),
    ("shin.L",      (0.115, 0, 0.52), (0.115, 0, 0.15),  "thigh.L"),
    ("foot.L",      (0.115, 0, 0.12), (0.115, -0.16, 0.05), "shin.L"),
    ("thigh.R",     (-0.115, 0, 0.92), (-0.115, 0, 0.55), "hips"),
    ("shin.R",      (-0.115, 0, 0.52), (-0.115, 0, 0.15), "thigh.R"),
    ("foot.R",      (-0.115, 0, 0.12), (-0.115, -0.16, 0.05), "shin.R"),
    ("weapon",      (-0.30, -0.12, 0.92), (-0.30, -0.45, 0.78), "hand.R"),
]

COLL = bpy.data.collections.get("WRAITH07")
parts = [o for o in (COLL.objects if COLL else bpy.data.objects)
         if o.type == 'MESH' and o.name != 'GROUND']
print(f"parts to bind: {len(parts)}", flush=True)

# ---------------------------------------------------------------- armature
bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
arm_obj = bpy.context.active_object
arm_obj.name = "WRAITH07_ARMATURE"
arm_data = arm_obj.data
arm_data.name = "WRAITH07_Skeleton"
# remove the default bone
eb = arm_data.edit_bones
for b in list(eb):
    eb.remove(b)
made = {}
for (name, head, tail, parent) in BONES:
    b = eb.new(name)
    b.head = Vector(head)
    b.tail = Vector(tail)
    if parent and parent in made:
        b.parent = made[parent]
    made[name] = b
bpy.ops.object.mode_set(mode='OBJECT')
print(f"armature: {len(arm_data.bones)} bones", flush=True)

# ---------------------------------------------------------------- rigid bind
# bone head positions for nearest-bone lookup
bone_heads = {n: Vector(h) for (n, h, t, p) in BONES}


def nearest_bone(world_center):
    best, best_d = None, 1e9
    for n, h in bone_heads.items():
        d = (world_center - h).length
        if d < best_d:
            best, best_d = n, d
    return best


bind_log = {}
for o in parts:
    # world-space center of the part
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    center = sum(bb, Vector()) / 8.0
    bone = nearest_bone(center)
    # vertex group = bone name; all verts weight 1.0 (rigid)
    vg = o.vertex_groups.new(name=bone)
    vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    bind_log[bone] = bind_log.get(bone, 0) + 1
    o.parent = arm_obj
    o.parent_type = 'OBJECT'
print("bind counts:", {k: v for k, v in sorted(bind_log.items())}, flush=True)

# ---------------------------------------------------------------- join to one mesh
bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
arm_obj.select_set(True)
bpy.context.view_layer.objects.active = parts[0] if parts else arm_obj
bpy.ops.object.join()
joined = bpy.context.active_object
joined.name = "WRAITH07_SKELETAL"
print(f"joined skeletal mesh: {len(joined.data.vertices)} verts, "
      f"{len(joined.data.polygons)} polys, {len(joined.vertex_groups)} groups", flush=True)

# armature modifier (join keeps it if parts were parented; ensure)
has_arm = any(m.type == 'ARMATURE' for m in joined.modifiers)
if not has_arm:
    am = joined.modifiers.new("Armature", 'ARMATURE')
    am.object = arm_obj
joined.parent = arm_obj

# ---------------------------------------------------------------- FBX export (game-ready skeletal)
bpy.ops.object.select_all(action='DESELECT')
joined.select_set(True)
arm_obj.select_set(True)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.export_scene.fbx(
    filepath=os.path.join(OUT, "WRAITH07_skeletal.fbx"),
    use_selection=True, apply_scale_options='FBX_SCALE_ALL',
    add_leaf_bones=False, use_armature_deform_only=False,
    bake_anim=False, path_mode='AUTO', embed_textures=False)
print("FBX exported: WRAITH07_skeletal.fbx", flush=True)

# ---------------------------------------------------------------- proof renders
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = 810
scene.render.resolution_y = 1350
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_cavity = True
cam = scene.camera
if cam is None:
    cam_data = bpy.data.cameras.new("CAM")
    cam = bpy.data.objects.new("CAM", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
cam.data.lens = 50
TARGET = Vector((0, 0, 1.0))
DIST = 3.4
os.makedirs(os.path.join(OUT, "rig_turn"), exist_ok=True)
for i in range(4):
    ang = math.radians(i * 90)
    cam.location = (TARGET.x + DIST * math.sin(ang), TARGET.y - DIST * math.cos(ang), 1.35)
    d = TARGET - Vector(cam.location)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(OUT, "rig_turn", f"rig_{i:02d}.png")
    bpy.ops.render.render(write_still=True)
print("RIG TURNAROUND done", flush=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "WRAITH07_rigged.blend"))
print(f"WRAITH07 RIG COMPLETE: {len(bind_log)} bone groups, "
      f"{len(joined.data.vertices)} verts -> {OUT}", flush=True)
