#!/usr/bin/env python3
"""
wraith07_blockout.py — WRAITH-07 // ARC-XCOM Phase 2: parametric blockout. V2.

V2 fixes (Ebert blockout v1: front 4/10, side 5/10):
  - neck thickened + trapezius mass (kills head-float gap)
  - helmet seated lower, dome larger, segments/antenna/comms attached to dome surface
  - pauldrons deeper + seated on shoulder caps, right-side bracket added (volume + contact)
  - legs thickened (thigh/shin), boots given toe mass
  - weapon re-seated into right hand (grip contact, no float)
  - coat panels wider/deeper/lower + shoulder yoke (reads from FRONT now)
  - backpack narrowed + strap geometry (integration)
  - elbow overlap + joint cylinders (kills stair-step abutment)
  - chest plate depth steps reduced

Runs headless:  blender -b -P wraith07_blockout.py [-- beauty]
Outputs: WRAITH07_blockout.blend/.fbx, turn/turn_NN.png (8-angle Workbench), beauty.png
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("WRAITH07_OUT", SCRIPT_DIR)
BEAUTY = "--beauty" in sys.argv or ("--" in sys.argv and sys.argv[sys.argv.index("--") + 1:] == ["beauty"])
os.makedirs(os.path.join(OUT, "turn"), exist_ok=True)

HEAD_U = 0.235
HERO_H = 1.85

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

COLL = bpy.data.collections.new("WRAITH07")
scene.collection.children.link(COLL)


def link(obj):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    COLL.objects.link(obj)
    return obj


def mat(name, color, rough=0.5, metal=0.0, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


MATS = {
    "armor_dark":  mat("MAT_armor_dark",  (0.16, 0.17, 0.19), rough=0.42, metal=0.85),
    "armor_rust":  mat("MAT_armor_rust",  (0.42, 0.22, 0.10), rough=0.78, metal=0.55),
    "coat":        mat("MAT_coat",        (0.10, 0.10, 0.12), rough=0.92, metal=0.0),
    "stripe_red":  mat("MAT_stripe_red",  (0.55, 0.05, 0.07), rough=0.70, metal=0.0),
    "visor_red":   mat("MAT_visor_red",   (0.05, 0.0, 0.0),  rough=0.25, metal=0.0,
                       emit=(1.0, 0.08, 0.05), emit_str=6.0),
    "backpack":    mat("MAT_backpack_yellow", (0.65, 0.48, 0.05), rough=0.55, metal=0.35),
    "metal":       mat("MAT_metal",       (0.45, 0.46, 0.48), rough=0.35, metal=1.0),
    "hose":        mat("MAT_hose",        (0.08, 0.08, 0.09), rough=0.85, metal=0.0),
    "undersuit":   mat("MAT_undersuit",   (0.07, 0.075, 0.085), rough=0.9, metal=0.0),
    "cyan_led":    mat("MAT_cyan_led",    (0.0, 0.05, 0.06), rough=0.3, metal=0.0,
                       emit=(0.05, 0.8, 1.0), emit_str=4.0),
}


def _finish(obj, name, material, bevel=0.008, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    obj.name = name
    obj.data.name = name + "_mesh"
    obj.location = loc
    obj.rotation_euler = rot
    if scale is not None:
        obj.scale = scale
    if material:
        obj.data.materials.clear()
        obj.data.materials.append(MATS[material])
    if bevel:
        b = obj.modifiers.new("Bevel", 'BEVEL')
        b.width = bevel
        b.segments = 2
        b.limit_method = 'ANGLE'
    return link(obj)


def box(name, size, loc, material="armor_dark", rot=(0, 0, 0), bevel=0.008, scale=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    final = tuple(scale) if scale else tuple(size)
    o.scale = final
    return _finish(o, name, material, bevel, loc=loc, rot=rot, scale=final)


def plate(name, w, h, d, loc, material="armor_dark", rot=(0, 0, 0), bevel=0.006):
    return box(name, (w, d, h), loc, material, rot=rot, bevel=bevel)


def cyl(name, r, depth, loc, material="metal", rot=(0, 0, 0), verts=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc,
                                        rotation=rot, vertices=verts)
    return _finish(bpy.context.active_object, name, material, 0.004, loc=loc, rot=rot)


def sphere(name, r, loc, material="armor_dark", scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=20,
                                         ring_count=12, rotation=rot)
    o = bpy.context.active_object
    o.scale = scale
    return _finish(o, name, material, 0, loc=loc, rot=rot, scale=None)


def tapered_box(name, w_bot, w_top, h, d, loc, material="undersuit", rot=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    verts = []
    for (zw, z) in ((w_bot, -h / 2), (w_top, h / 2)):
        hw, hd = zw / 2.0, d / 2.0
        for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            verts.append(bm.verts.new((sx * hw, sy * hd, z)))
    bm.verts.ensure_lookup_table()
    faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    for f in faces:
        bm.faces.new([verts[i] for i in f])
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(MATS[material])
    b = obj.modifiers.new("Bevel", 'BEVEL')
    b.width = 0.01
    b.segments = 2
    b.limit_method = 'ANGLE'
    return link(obj)


# ---------------------------------------------------------------- body
Z_SHOULDER = 1.50
Z_CHEST = 1.35
Z_WAIST = 1.12
Z_PELVIS = 0.98
X_SHOULDER = 0.24
X_LEG = 0.115

tapered_box("BODY_TORSO", 0.32, 0.42, 0.42, 0.24, (0, 0, Z_CHEST + 0.02))
tapered_box("BODY_WAIST", 0.27, 0.27, 0.16, 0.22, (0, 0, Z_WAIST))
tapered_box("BODY_PELVIS", 0.34, 0.30, 0.14, 0.23, (0, 0, Z_PELVIS))
# V2: thick neck + trapezius mass bridging chest top to helmet (no float gap)
cyl("BODY_NECK", 0.075, 0.12, (0, 0, 1.60), "undersuit")
tapered_box("BODY_TRAP", 0.30, 0.16, 0.10, 0.20, (0, 0.01, 1.565), "undersuit")

for side, sx in (("L", 1), ("R", -1)):
    # V2: thicker legs
    tapered_box(f"BODY_THIGH_{side}", 0.16, 0.19, 0.41, 0.18, (sx * X_LEG, 0, 0.725))
    tapered_box(f"BODY_SHIN_{side}", 0.13, 0.15, 0.40, 0.15, (sx * X_LEG, 0, 0.32))
    tapered_box(f"BODY_UPPERARM_{side}", 0.10, 0.125, 0.30, 0.13,
                (sx * (X_SHOULDER + 0.02), 0, 1.34), rot=(0, sx * math.radians(6), 0))
    # V3: deltoid mass rounding the shoulder joint (kills slab-arm read)
    sphere(f"DELTOID_{side}", 0.075, (sx * (X_SHOULDER + 0.01), 0, Z_SHOULDER - 0.015),
           "undersuit", scale=(1.0, 1.1, 0.9))
    # V2: elbow joint cylinder (overlap, no stair-step abutment)
    cyl(f"ELBOW_{side}", 0.055, 0.10, (sx * (X_SHOULDER + 0.035), 0, 1.185),
        "undersuit", rot=(math.radians(90), 0, 0), verts=12)
    tapered_box(f"BODY_FOREARM_{side}", 0.085, 0.10, 0.28, 0.115,
                (sx * (X_SHOULDER + 0.05), -0.01, 1.05), rot=(0, sx * math.radians(4), 0))
    box(f"BODY_HAND_{side}", (0.08, 0.11, 0.10), (sx * (X_SHOULDER + 0.055), -0.02, 0.875), "undersuit")
    # V2: boots with toe mass
    box(f"BOOT_{side}", (0.14, 0.28, 0.13), (sx * X_LEG, -0.03, 0.065), "armor_dark", bevel=0.012)
    box(f"BOOT_TOE_{side}", (0.13, 0.10, 0.09), (sx * X_LEG, -0.185, 0.045), "armor_dark", bevel=0.010)
    box(f"BOOT_SOLE_{side}", (0.15, 0.38, 0.035), (sx * X_LEG, -0.06, 0.017), "hose", bevel=0.004)
    # V3: ankle definition between shin and boot
    cyl(f"ANKLE_{side}", 0.062, 0.09, (sx * X_LEG, -0.01, 0.145), "undersuit", verts=12)

# ---------------------------------------------------------------- helmet (V2: seated, larger, attached)
Z_HEAD = 1.735
sphere("HELM_DOME", 0.12, (0, 0.005, Z_HEAD + 0.03), "armor_dark", scale=(1.0, 1.08, 0.88))
# V3: collar blending helmet base into neck (kills hard two-block junction)
cyl("HELM_COLLAR", 0.092, 0.045, (0, 0.005, Z_HEAD - 0.095), "armor_dark", verts=16)
plate("HELM_BROW", 0.21, 0.05, 0.055, (0, -0.09, Z_HEAD + 0.055), "armor_dark",
      rot=(math.radians(-12), 0, 0))
box("HELM_VISOR", (0.195, 0.02, 0.05), (0, -0.105, Z_HEAD + 0.005), "visor_red", bevel=0.004)
plate("HELM_JAW", 0.17, 0.08, 0.065, (0, -0.08, Z_HEAD - 0.08), "armor_dark",
      rot=(math.radians(10), 0, 0))
for side, sx in (("L", 1), ("R", -1)):
    plate(f"HELM_CHEEK_{side}", 0.032, 0.11, 0.095, (sx * 0.10, -0.02, Z_HEAD - 0.025),
          "armor_dark", rot=(0, 0, sx * math.radians(-8)))
    # V2: segments SEATED on dome surface (were floating above)
    box(f"HELM_SEG_{side}", (0.03, 0.15, 0.035), (sx * 0.05, 0.02, Z_HEAD + 0.115),
        "armor_dark", rot=(0, sx * math.radians(-14), 0))
# V2: antenna rooted INTO dome (base inside sphere surface)
cyl("HELM_ANTENNA", 0.006, 0.16, (0.085, 0.045, Z_HEAD + 0.115), "metal",
    rot=(math.radians(8), math.radians(-12), 0), verts=8)
sphere("HELM_ANTENNA_TIP", 0.012, (0.105, 0.06, Z_HEAD + 0.19), "cyan_led")
box("HELM_COMMS", (0.035, 0.055, 0.065), (-0.105, 0.01, Z_HEAD + 0.015), "armor_dark")
sphere("HELM_COMMS_LED", 0.008, (-0.125, -0.012, Z_HEAD + 0.04), "cyan_led")

# ---------------------------------------------------------------- chest + abdomen (V2: shallower steps)
plate("CHEST_PLATE", 0.36, 0.26, 0.06, (0, -0.125, Z_CHEST + 0.06), "armor_dark",
      rot=(math.radians(-6), 0, 0))
plate("CHEST_PLATE_UPPER", 0.32, 0.10, 0.045, (0, -0.115, Z_CHEST + 0.20), "armor_dark",
      rot=(math.radians(-14), 0, 0))
for i in range(4):
    z = Z_WAIST + 0.10 - i * 0.062
    plate(f"ABDOMEN_{i+1:02d}", 0.28 - i * 0.012, 0.055, 0.045, (0, -0.115, z),
          "armor_dark", rot=(math.radians(-4 + i * 2), 0, 0), bevel=0.005)
box("CHEST_HOSE_PORT", (0.06, 0.03, 0.06), (0.10, -0.155, Z_CHEST + 0.16), "metal")
box("CHEST_LED", (0.05, 0.012, 0.012), (-0.09, -0.165, Z_CHEST + 0.22), "cyan_led", bevel=0.002)

# ---------------------------------------------------------------- backpack (V2: narrower + straps)
Z_BP = Z_CHEST + 0.10
box("BACKPACK_MAIN", (0.22, 0.115, 0.30), (0, 0.155, Z_BP), "backpack", bevel=0.012)
box("BACKPACK_FRAME", (0.24, 0.03, 0.32), (0, 0.09, Z_BP), "armor_dark", bevel=0.006)
cyl("CANISTER_L", 0.042, 0.24, (-0.075, 0.205, Z_BP - 0.02), "metal", verts=14)
cyl("CANISTER_R", 0.042, 0.24, (0.075, 0.205, Z_BP - 0.02), "metal", verts=14)
cyl("CANISTER_CAP_L", 0.047, 0.03, (-0.075, 0.205, Z_BP + 0.11), "armor_rust", verts=14)
cyl("CANISTER_CAP_R", 0.047, 0.03, (0.075, 0.205, Z_BP + 0.11), "armor_rust", verts=14)
cyl("ANTENNA_BP", 0.005, 0.30, (0.09, 0.17, Z_BP + 0.27), "metal",
    rot=(math.radians(-6), math.radians(6), 0), verts=8)
sphere("ANTENNA_BP_TIP", 0.010, (0.105, 0.16, Z_BP + 0.42), "cyan_led")
box("BACKPACK_POUCH", (0.13, 0.07, 0.09), (0, 0.235, Z_BP - 0.15), "coat", bevel=0.01)
# V2: straps over shoulders (integration: backpack -> chest)
for side, sx in (("L", 1), ("R", -1)):
    box(f"STRAP_{side}", (0.045, 0.03, 0.34), (sx * 0.10, 0.02, Z_CHEST + 0.10),
        "coat", rot=(math.radians(-8), 0, 0), bevel=0.004)
    box(f"STRAP_CLIP_{side}", (0.05, 0.02, 0.04), (sx * 0.10, -0.145, Z_CHEST + 0.02), "metal", bevel=0.003)

cyl("HOSE_01", 0.016, 0.22, (0.13, 0.02, Z_CHEST + 0.14), "hose",
    rot=(math.radians(70), 0, math.radians(-30)), verts=10)
cyl("HOSE_02", 0.016, 0.20, (-0.12, 0.03, Z_CHEST + 0.10), "hose",
    rot=(math.radians(75), 0, math.radians(25)), verts=10)

# ---------------------------------------------------------------- pauldrons (V2: volume + seated + brackets)
# LEFT heavy rusted scavenger stack (3 plates, deeper, seated on shoulder cap)
plate("PAULDRON_L_1", 0.18, 0.11, 0.24, (X_SHOULDER + 0.06, 0, Z_SHOULDER + 0.03),
      "armor_rust", rot=(0, math.radians(-16), 0), bevel=0.010)
plate("PAULDRON_L_2", 0.16, 0.10, 0.22, (X_SHOULDER + 0.085, 0, Z_SHOULDER - 0.045),
      "armor_rust", rot=(0, math.radians(-24), 0), bevel=0.010)
plate("PAULDRON_L_3", 0.14, 0.09, 0.19, (X_SHOULDER + 0.095, 0, Z_SHOULDER - 0.115),
      "armor_dark", rot=(0, math.radians(-30), 0), bevel=0.008)
box("PAULDRON_L_BRACKET", (0.035, 0.06, 0.16), (X_SHOULDER + 0.02, 0.05, Z_SHOULDER - 0.02), "metal")
box("PAULDRON_L_CLAVICLE", (0.10, 0.05, 0.04), (X_SHOULDER - 0.03, -0.02, Z_SHOULDER + 0.055), "armor_dark", bevel=0.004)
# RIGHT single lighter plate, seated + bracket
plate("PAULDRON_R_1", 0.17, 0.10, 0.23, (-(X_SHOULDER + 0.055), 0, Z_SHOULDER + 0.025),
      "armor_dark", rot=(0, math.radians(14), 0), bevel=0.010)
box("PAULDRON_R_BRACKET", (0.035, 0.06, 0.14), (-(X_SHOULDER + 0.015), 0.05, Z_SHOULDER - 0.03), "metal")
box("PAULDRON_R_CLAVICLE", (0.10, 0.05, 0.04), (-(X_SHOULDER - 0.03), -0.02, Z_SHOULDER + 0.05), "armor_dark", bevel=0.004)

# ---------------------------------------------------------------- trench coat (V2: front-readable)
tapered_box("COAT_BACK", 0.38, 0.32, 0.66, 0.06, (0, 0.145, 0.84), "coat",
            rot=(math.radians(-4), 0, 0))
# yoke: shoulder-level coat mass connecting back + fronts
tapered_box("COAT_YOKE", 0.40, 0.34, 0.14, 0.30, (0, 0.02, 1.44), "coat")
plate("COAT_FRONT_L", 0.16, 0.62, 0.05, (0.125, -0.145, 0.85), "coat",
      rot=(math.radians(3), 0, math.radians(-3)))
plate("COAT_FRONT_R", 0.16, 0.62, 0.05, (-0.125, -0.145, 0.85), "coat",
      rot=(math.radians(3), 0, math.radians(3)))
box("COAT_STRIPE_L", (0.024, 0.014, 0.60), (0.185, -0.16, 0.85), "stripe_red", bevel=0.002)
box("COAT_STRIPE_R", (0.024, 0.014, 0.60), (-0.185, -0.16, 0.85), "stripe_red", bevel=0.002)
for side, sx in (("L", 1), ("R", -1)):
    tapered_box(f"COAT_SLEEVE_{side}", 0.125, 0.11, 0.30, 0.125,
                (sx * (X_SHOULDER + 0.025), 0, 1.33), "coat", rot=(0, sx * math.radians(6), 0))

# ---------------------------------------------------------------- arm + leg plates
for side, sx in (("L", 1), ("R", -1)):
    plate(f"FOREARM_PLATE_{side}", 0.105, 0.22, 0.11,
          (sx * (X_SHOULDER + 0.05), -0.06, 1.05), "armor_dark",
          rot=(0, sx * math.radians(4), 0))
    box(f"HAND_GUARD_{side}", (0.085, 0.055, 0.085),
        (sx * (X_SHOULDER + 0.055), -0.08, 0.895), "metal", bevel=0.005)
    plate(f"THIGH_PLATE_{side}", 0.16, 0.32, 0.065, (sx * X_LEG, -0.095, 0.74),
          "armor_dark", rot=(math.radians(4), 0, 0))
    plate(f"KNEE_PLATE_{side}", 0.13, 0.11, 0.065, (sx * X_LEG, -0.095, 0.53),
          "armor_dark", rot=(math.radians(-6), 0, 0))
    plate(f"SHIN_PLATE_{side}", 0.13, 0.30, 0.06, (sx * X_LEG, -0.085, 0.30),
          "armor_dark", rot=(math.radians(3), 0, 0))
    box(f"POUCH_{side}", (0.075, 0.055, 0.10), (sx * 0.17, 0.02, Z_PELVIS - 0.02), "coat", bevel=0.008)

# ---------------------------------------------------------------- weapon (V3: barrel matrix-aligned to receiver)
# right hand at (-0.295, -0.02, 0.875); receiver centered at the grip, muzzle forward-down
WLOC = Vector((-0.30, -0.12, 0.92))
WROT = (math.radians(-24), math.radians(10), math.radians(-6))
box("WEAPON_RECEIVER", (0.09, 0.44, 0.13), WLOC, "armor_dark", rot=WROT, bevel=0.006)
# V3: barrel offset computed in the RECEIVER'S rotated frame (was a manual offset with
# a wrong X angle -> the "floating cylinder" in side view). Cylinder Z-axis must align
# with the receiver's long Y axis: extra +90 deg X on top of WROT.
_wm = Euler(WROT, 'XYZ').to_matrix()
_barrel_off = _wm @ Vector((0.0, -0.30, 0.0))
cyl("WEAPON_BARREL", 0.028, 0.36, WLOC + _barrel_off, "metal",
    rot=(WROT[0] + math.radians(90), 0, WROT[2]), verts=12)
# muzzle brake at the barrel tip (same frame, further out)
_muzzle_off = _wm @ Vector((0.0, -0.47, 0.0))
cyl("WEAPON_MUZZLE", 0.036, 0.06, WLOC + _muzzle_off, "armor_dark",
    rot=(WROT[0] + math.radians(90), 0, WROT[2]), verts=12)
box("WEAPON_STOCK", (0.07, 0.16, 0.10),
    WLOC + _wm @ Vector((0.0, 0.27, 0.0)), "coat", rot=WROT, bevel=0.008)
box("WEAPON_MAG", (0.05, 0.09, 0.16),
    WLOC + _wm @ Vector((0.0, -0.02, -0.13)), "metal", rot=WROT, bevel=0.005)
# grip INTO the hand (contact, not float)
box("WEAPON_GRIP", (0.045, 0.055, 0.11),
    WLOC + _wm @ Vector((0.0, 0.10, -0.085)), "hose", rot=(WROT[0] + math.radians(26), 0, WROT[2]), bevel=0.004)
box("WEAPON_SCOPE", (0.05, 0.14, 0.05),
    WLOC + _wm @ Vector((0.0, -0.05, 0.095)), "armor_dark", rot=WROT, bevel=0.004)
box("WEAPON_LED", (0.02, 0.02, 0.02),
    WLOC + _wm @ Vector((0.045, -0.10, 0.05)), "cyan_led", bevel=0.002)

# ---------------------------------------------------------------- ground + neutral lighting
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
ground = bpy.context.active_object
ground.name = "GROUND"
gm = bpy.data.materials.new("MAT_ground")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.18, 0.18, 0.19, 1)
ground.data.materials.append(gm)
link(ground)

for name, loc, rot, energy, size in (
    ("LIGHT_KEY", (2.6, -2.6, 2.8), (math.radians(50), 0, math.radians(45)), 420, 2.2),
    ("LIGHT_FILL", (-2.8, -1.8, 1.8), (math.radians(65), 0, math.radians(-55)), 160, 3.0),
    ("LIGHT_RIM", (0.4, 3.0, 2.4), (math.radians(-55), 0, math.radians(170)), 260, 1.6),
):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.size = size
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = rot
    scene.collection.objects.link(lo)

scene.world = bpy.data.worlds.new("W")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.06, 1)

# ---------------------------------------------------------------- camera + turnaround
cam_data = bpy.data.cameras.new("CAM")
cam_data.lens = 50
cam = bpy.data.objects.new("CAM", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

TARGET = Vector((0, 0, 1.0))
DIST = 3.4
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = 810
scene.render.resolution_y = 1350
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = 'BOTH'

for i in range(8):
    ang = math.radians(i * 45)
    cam.location = (TARGET.x + DIST * math.sin(ang), TARGET.y - DIST * math.cos(ang), 1.35)
    direction = TARGET - Vector(cam.location)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(OUT, "turn", f"turn_{i:02d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"TURN {i:02d} done", flush=True)

if BEAUTY:
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 720
    scene.render.resolution_y = 1200
    cam.location = (1.9, -2.6, 1.5)
    direction = Vector((0, 0, 1.05)) - Vector(cam.location)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(OUT, "beauty.png")
    bpy.ops.render.render(write_still=True)
    print("BEAUTY done", flush=True)

# ---------------------------------------------------------------- save + FBX
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "WRAITH07_blockout.blend"))

bpy.ops.object.select_all(action='DESELECT')
count = 0
for obj in COLL.objects:
    if obj.type == 'MESH' and obj.name != "GROUND":
        obj.select_set(True)
        count += 1
bpy.context.view_layer.objects.active = COLL.objects[0]
bpy.ops.export_scene.fbx(
    filepath=os.path.join(OUT, "WRAITH07_blockout.fbx"),
    use_selection=True, apply_scale_options='FBX_SCALE_ALL',
    path_mode='AUTO', embed_textures=False)

print(f"WRAITH07 BLOCKOUT V2 COMPLETE: {count} parts -> {OUT}", flush=True)
