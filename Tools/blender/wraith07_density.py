#!/usr/bin/env python3
"""
wraith07_density.py — WRAITH-07 Phase 4: hard-surface DENSITY pass.

Mandate (Ebert batch 2 + Theo batch 2, 2026-12-16):
  "Character 2.4/7 FAIL — geometry 2/7 = hard ceiling. All cubes/prisms,
   no bevels/panel lines, flat slab chest, toy/LEGO CONFIRMED."
  Scoped: helmet/chest/pauldrons/weapon hero treatment, bevel/chamfer
  EVERY edge (the blockout's 0.006-0.012 bevels are invisible at game
  scale), layered chest plates, asymmetric silhouette, battle-damage
  greebles. Budget: <30k tris. NOT a full sculpt (Theo: multi-night
  artisanal; this is the density bridge).

Input:  WRAITH07_weather.blend (blockout v3 + detail grooves/bolts + weathering)
Output: WRAITH07_density.fbx + WRAITH07_density.blend + beauty/turn renders
        + tri-count report (density_report.json)

Headless: blender -b -P wraith07_density.py
  env WRAITH07_BLEND / WRAITH07_OUT override paths (HTPC: ~/wraith07/)
"""
import bpy
import bmesh
import json
import math
import os
import sys
import traceback
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND = os.environ.get("WRAITH07_BLEND", os.path.join(SCRIPT_DIR, "WRAITH07_weather.blend"))
OUT = os.environ.get("WRAITH07_OUT", SCRIPT_DIR)

report = {"input_blend": BLEND, "status": "FAIL"}

try:
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    scene = bpy.context.scene
    print(f"[DENSITY] opened {BLEND}", flush=True)

    # --------------------------------------------------------------- helpers
    def ensure_active(obj):
        for o in bpy.context.selected_objects:
            o.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj

    def tri_count(obj):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        n = sum(len(f.verts) - 2 for f in bm.faces)
        bm.free()
        return n

    def bevel_obj(obj, width, segments=2, angle_deg=40.0):
        """Angle-limited bevel; catches per-object failures (boolean-cut
        plates can produce non-manifold edges the bevel dislikes)."""
        try:
            ensure_active(obj)
            mod = obj.modifiers.new("density_bevel", 'BEVEL')
            mod.width = width
            mod.segments = segments
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(angle_deg)
            mod.miter_outer = 'MITER_ARC'
            mod.harden_normals = False
            bpy.ops.object.modifier_apply(modifier=mod.name)
            return True
        except Exception as e:
            print(f"  !! bevel failed {obj.name}: {e!r}", flush=True)
            return False

    def add_plate(name, w, h, d, loc, rot=(0, 0, 0), material="armor_dark",
                  bevel_width=0.012, segments=2):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = (w, d, h)
        obj.rotation_euler = Euler(rot)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        bm_mat = bpy.data.materials.get(material)
        if bm_mat and not obj.data.materials:
            obj.data.materials.append(bm_mat)
        coll = bpy.data.collections.get("WRAITH07")
        if coll:
            for c in obj.users_collection:
                c.objects.unlink(obj)
            coll.objects.link(obj)
        if bevel_width > 0:
            bevel_obj(obj, bevel_width, segments)
        return obj

    mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
    print(f"[DENSITY] mesh objects: {len(mesh_objs)}", flush=True)
    report["mesh_objects_in"] = len(mesh_objs)
    tris_in = sum(tri_count(o) for o in mesh_objs)
    report["tris_in"] = tris_in

    # --------------------------------------------------------------- 1. bevel pass
    # Hero parts get the wide chamfer (3 segments); everything else a tight
    # chamfer (2 segments). Widths are in meters; the figure is ~1.9m.
    HERO = ("HELM", "CHEST", "PAULDRON", "WEAPON", "BACKPACK_MAIN",
            "COAT_YOKE", "SHOULDER")
    n_beveled = 0
    for o in mesh_objs:
        up = o.name.upper()
        is_hero = any(h in up for h in HERO)
        ok = bevel_obj(o, 0.028 if is_hero else 0.014,
                       segments=3 if is_hero else 2)
        n_beveled += 1 if ok else 0
    report["beveled"] = n_beveled
    print(f"[DENSITY] beveled {n_beveled}/{len(mesh_objs)}", flush=True)

    # --------------------------------------------------------------- 2. layered chest
    # Flat slab chest -> three overlapping beveled plates (top/mid/lower),
    # slight yaw offsets so edges catch light differently (asymmetry cue).
    chest = bpy.data.objects.get("CHEST_PLATE")
    if chest:
        cz = chest.location.z
        cx = chest.location.x
        cy = chest.location.y
        add_plate("CHEST_LAYER_UPPER", 0.30, 0.16, 0.05,
                  (cx, cy - 0.055, cz + 0.14),
                  rot=(math.radians(-6), 0, math.radians(2)),
                  material="armor_rust")
        add_plate("CHEST_LAYER_MID", 0.34, 0.18, 0.055,
                  (cx + 0.01, cy - 0.06, cz - 0.04),
                  rot=(0, 0, math.radians(-3)),
                  material="armor_dark")
        add_plate("CHEST_LAYER_LOWER", 0.26, 0.12, 0.045,
                  (cx - 0.015, cy - 0.05, cz - 0.20),
                  rot=(math.radians(5), 0, math.radians(4)),
                  material="armor_rust")
        print("[DENSITY] chest layers added", flush=True)
    else:
        print("  !! CHEST_PLATE not found — layers skipped", flush=True)

    # --------------------------------------------------------------- 3. asymmetric pauldron
    # Right pauldron gets an extra battle-damage plate + scale bump so the
    # silhouette is not mirror-symmetric (Ebert: "asymmetric silhouette").
    pr = bpy.data.objects.get("PAULDRON_R_1")
    if pr:
        pr.scale = (pr.scale.x * 1.10, pr.scale.y, pr.scale.z * 1.06)
        ensure_active(pr)
        bpy.ops.object.transform_apply(scale=True)
        add_plate("PAULDRON_R_DAMAGE", 0.14, 0.09, 0.035,
                  (pr.location.x + 0.05, pr.location.y - 0.02, pr.location.z + 0.06),
                  rot=(math.radians(8), math.radians(-12), math.radians(15)),
                  material="armor_rust")
        print("[DENSITY] right pauldron asymmetric bump + damage plate", flush=True)
    pl = bpy.data.objects.get("PAULDRON_L_1")
    if pl:
        add_plate("PAULDRON_L_VENT", 0.10, 0.05, 0.03,
                  (pl.location.x - 0.03, pl.location.y - 0.03, pl.location.z + 0.02),
                  rot=(0, math.radians(10), math.radians(-8)),
                  material="metal")
        print("[DENSITY] left pauldron vent greeble", flush=True)

    # --------------------------------------------------------------- 4. helmet crest + brow
    helm = bpy.data.objects.get("HELM_DOME") or bpy.data.objects.get("HELM_JAW")
    if helm:
        add_plate("HELM_CREST", 0.05, 0.16, 0.035,
                  (helm.location.x, helm.location.y + 0.01, helm.location.z + 0.14),
                  rot=(math.radians(-10), 0, 0),
                  material="armor_rust")
        add_plate("HELM_BROW", 0.20, 0.045, 0.03,
                  (helm.location.x, helm.location.y - 0.10, helm.location.z + 0.05),
                  rot=(math.radians(14), 0, 0),
                  material="metal")
        print("[DENSITY] helmet crest + brow added", flush=True)

    # --------------------------------------------------------------- 5. shade + normals
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        ensure_active(o)
        try:
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        except Exception:
            try:
                bpy.ops.object.shade_smooth()
                o.data.use_auto_smooth = True
                o.data.auto_smooth_angle = math.radians(35)
            except Exception:
                pass
        try:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(o.data)
            bm.free()
        except Exception as e:
            print(f"  !! normals {o.name}: {e!r}", flush=True)

    # --------------------------------------------------------------- 6. counts + FBX
    mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
    tris_out = sum(tri_count(o) for o in mesh_objs)
    report["mesh_objects_out"] = len(mesh_objs)
    report["tris_out"] = tris_out
    report["tri_budget_ok"] = tris_out < 30000

    fbx_path = os.path.join(OUT, "WRAITH07_density.fbx")
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in mesh_objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=fbx_path,
        use_selection=True,
        apply_scale_options='FBX_SCALE_ALL',
        mesh_smooth_type='FACE',
        use_mesh_modifiers=True,
        path_mode='COPY', embed_textures=False,
    )
    report["fbx"] = fbx_path
    report["fbx_bytes"] = os.path.getsize(fbx_path) if os.path.exists(fbx_path) else 0
    print(f"[DENSITY] FBX exported: {fbx_path} ({report['fbx_bytes']} bytes)", flush=True)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "WRAITH07_density.blend"))

    # --------------------------------------------------------------- 7. renders
    # Workbench turntable (cheap) + Cycles beauty 48 samples (~12s, proven).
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
    os.makedirs(os.path.join(OUT, "turn_density"), exist_ok=True)
    for i in range(8):
        ang = math.radians(i * 45)
        cam.location = (TARGET.x + DIST * math.sin(ang),
                        TARGET.y - DIST * math.cos(ang), 1.35)
        direction = TARGET - Vector(cam.location)
        cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(OUT, "turn_density", f"turn_{i:02d}.png")
        bpy.ops.render.render(write_still=True)
    print("[DENSITY] turntable done", flush=True)

    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 720
    scene.render.resolution_y = 1200
    cam.location = (1.9, -2.6, 1.5)
    direction = Vector((0, 0, 1.05)) - Vector(cam.location)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(OUT, "beauty_density.png")
    bpy.ops.render.render(write_still=True)
    print("[DENSITY] beauty done", flush=True)

    report["status"] = "OK" if report["tri_budget_ok"] else "OK_OVER_BUDGET"
except Exception:
    report["error"] = traceback.format_exc()
    print(report["error"], flush=True)

with open(os.path.join(OUT, "density_report.json"), "w") as fh:
    json.dump(report, fh, indent=2)
print(f"[DENSITY] COMPLETE status={report['status']} tris {report.get('tris_in')} -> {report.get('tris_out')}", flush=True)