#!/usr/bin/env python3
"""
wraith07_detail.py — WRAITH-07 Phase 3: hard-surface detail pass.

Loads WRAITH07_blockout.blend, applies scripted panel-line grooves (boolean
difference) + corner bolts to major plates, re-renders turntable + Cycles beauty.

Headless: blender -b -P wraith07_detail.py
"""
import bpy
import math
import os
import sys
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND = os.environ.get("WRAITH07_BLEND", os.path.join(SCRIPT_DIR, "WRAITH07_blockout.blend"))
OUT = os.environ.get("WRAITH07_OUT", SCRIPT_DIR)

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene

# ---------------------------------------------------------------- helpers
def plate_matrix(name):
    obj = bpy.data.objects.get(name)
    if obj is None:
        print(f"  !! {name} not found", flush=True)
        return None, None
    return obj, obj.matrix_world.copy()


def add_groove(obj, mw, lx, lz, gw=0.85, gh=0.010):
    """Shallow rectangular groove on the plate's FRONT face (local -Y).

    lx/lz: groove center in plate-local units (-0.5..0.5 of the unit cube).
    Cutter is a thin world-space box aligned to the plate rotation, sunk 60%
    into the front face so the boolean cuts a visible line without passing
    through the plate.
    """
    # world axes of the plate (rotation only; scale baked into mw columns)
    ax_x = (mw.to_3x3() @ Vector((1, 0, 0))).normalized()
    ax_y = (mw.to_3x3() @ Vector((0, 1, 0))).normalized()
    ax_z = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
    # front face center in world (unit cube local -Y face)
    front_c = mw @ Vector((0, -0.5, 0))
    # groove center offset along plate local X and Z (in world units via mw scale)
    sx = mw.to_scale().x
    sz = mw.to_scale().z
    center = front_c + ax_x * (lx * sx) + ax_z * (lz * sz)
    # cutter: thin slab, 0.03 deep, sunk so 0.018 protrudes -> cuts ~0.012 deep
    depth = 0.03
    c_loc = center + ax_y * (depth / 2 - 0.012)
    bpy.ops.mesh.primitive_cube_add(size=1, location=c_loc)
    cut = bpy.context.active_object
    cut.scale = (gw * abs(sx), depth, gh * abs(sz))
    # orient cutter to plate rotation (euler XYZ of the object)
    cut.rotation_euler = obj.rotation_euler
    mod = obj.modifiers.new("groove", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cut
    mod.solver = 'EXACT'
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cut, do_unlink=True)


def add_bolt(obj, mw, lx, lz, r=0.009, depth=0.014):
    """Small hex-ish bolt head sitting proud of the front face."""
    ax_y = (mw.to_3x3() @ Vector((0, 1, 0))).normalized()
    ax_x = (mw.to_3x3() @ Vector((1, 0, 0))).normalized()
    ax_z = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
    sx, sz = mw.to_scale().x, mw.to_scale().z
    front_c = mw @ Vector((0, -0.5, 0))
    loc = front_c + ax_x * (lx * sx) + ax_z * (lz * sz) - ax_y * (depth / 2 - 0.004)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=6, location=loc)
    bolt = bpy.context.active_object
    # cylinder Z axis -> plate front normal (local -Y)
    rot_q = (-ax_y).to_track_quat('Z', 'Y')
    bolt.rotation_euler = rot_q.to_euler()
    bm_mat = bpy.data.materials.get("MAT_metal")
    if bm_mat:
        bolt.data.materials.append(bm_mat)
    for c in bolt.users_collection:
        c.objects.unlink(bolt)
    coll = bpy.data.collections.get("WRAITH07")
    if coll:
        coll.objects.link(bolt)
    else:
        scene.collection.objects.link(bolt)


# ---------------------------------------------------------------- groove plan
# (plate name, [(lx, lz), ...]) — local unit coords on the front face
GROOVES = {
    "CHEST_PLATE":      [(0, 0.28), (0, -0.28)],
    "CHEST_PLATE_UPPER": [(0, 0.0)],
    "THIGH_PLATE_L":    [(0.0, 0.0)],
    "THIGH_PLATE_R":    [(0.0, 0.0)],
    "SHIN_PLATE_L":     [(0, 0.3), (0, -0.3)],
    "SHIN_PLATE_R":     [(0, 0.3), (0, -0.3)],
    "FOREARM_PLATE_L":  [(0.0, 0.0)],
    "FOREARM_PLATE_R":  [(0.0, 0.0)],
    "PAULDRON_L_1":     [(0, 0.0)],
    "PAULDRON_L_2":     [(0, 0.0)],
    "PAULDRON_L_3":     [(0, 0.0)],
    "PAULDRON_R_1":     [(0, 0.0)],
    "HELM_JAW":         [(0, 0.0)],
    "BACKPACK_MAIN":    [(0, 0.25), (0, -0.25)],
}
n_g = 0
for name, grooves in GROOVES.items():
    obj, mw = plate_matrix(name)
    if obj is None:
        continue
    for (lx, lz) in grooves:
        add_groove(obj, mw, lx, lz)
        n_g += 1
print(f"grooves cut: {n_g}", flush=True)

# ---------------------------------------------------------------- bolt plan
BOLTS = {
    "CHEST_PLATE":      [(-0.38, 0.38), (0.38, 0.38), (-0.38, -0.38), (0.38, -0.38)],
    "PAULDRON_L_1":     [(-0.35, 0.35), (0.35, 0.35)],
    "THIGH_PLATE_L":    [(-0.35, 0.4), (0.35, 0.4)],
    "THIGH_PLATE_R":    [(-0.35, 0.4), (0.35, 0.4)],
    "BACKPACK_MAIN":    [(-0.38, 0.4), (0.38, 0.4)],
}
n_b = 0
for name, spots in BOLTS.items():
    obj, mw = plate_matrix(name)
    if obj is None:
        continue
    for (lx, lz) in spots:
        add_bolt(obj, mw, lx, lz)
        n_b += 1
print(f"bolts placed: {n_b}", flush=True)

# ---------------------------------------------------------------- renders
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = 810
scene.render.resolution_y = 1350
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = 'BOTH'
cam = scene.camera
TARGET = Vector((0, 0, 1.0))
DIST = 3.4
os.makedirs(os.path.join(OUT, "turn"), exist_ok=True)
for i in range(8):
    ang = math.radians(i * 45)
    cam.location = (TARGET.x + DIST * math.sin(ang), TARGET.y - DIST * math.cos(ang), 1.35)
    direction = TARGET - Vector(cam.location)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(OUT, "turn", f"turn_{i:02d}.png")
    bpy.ops.render.render(write_still=True)
print("TURNAROUND done", flush=True)

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = 720
scene.render.resolution_y = 1200
cam.location = (1.9, -2.6, 1.5)
direction = Vector((0, 0, 1.05)) - Vector(cam.location)
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = os.path.join(OUT, "beauty_detail.png")
bpy.ops.render.render(write_still=True)
print("BEAUTY done", flush=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "WRAITH07_detail.blend"))
print(f"WRAITH07 DETAIL PASS COMPLETE: {n_g} grooves, {n_b} bolts -> {OUT}", flush=True)
