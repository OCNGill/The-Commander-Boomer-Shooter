#!/usr/bin/env python3
"""
wraith07_weather.py — WRAITH-07 Phase 4: weathering + greebles (the "skin" pass).

Loads WRAITH07_detail.blend and:
  1. Replaces flat materials with procedural weathered PBR:
     pointiness edge-wear (bare metal on edges), noise grime in cavities,
     vertical rust streaks, roughness variation. Fabric coat gets noise bump.
  2. Adds greeble clusters: backpack vent slats, chest greeble box, cable runs
     (beveled curves) chest->backpack, pauldron hydraulic piston.
  3. Renders 2 Cycles beauties (front 3/4 + profile).

Headless: blender -b -P wraith07_weather.py
"""
import bpy
import math
import os
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND = os.environ.get("WRAITH07_BLEND", os.path.join(SCRIPT_DIR, "WRAITH07_detail.blend"))
OUT = os.environ.get("WRAITH07_OUT", SCRIPT_DIR)

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene


# ---------------------------------------------------------------- weathered PBR
def weather_mat(name, base_rgb, rust=0.0, grime=0.5, edge=0.6, rough_lo=0.35, rough_hi=0.8):
    m = bpy.data.materials.get(name)
    if m is None:
        print(f"  !! material {name} not found", flush=True)
        return None
    m.use_nodes = True
    nt = m.node_tree
    # wipe old links into Principled
    bsdf = nt.nodes.get("Principled BSDF")
    for l in list(nt.links):
        if l.to_node == bsdf:
            nt.links.remove(l)

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    # edge wear: pointiness band around mid-gray
    ramp_e = nt.nodes.new("ShaderNodeValToRGB")
    ramp_e.color_ramp.elements[0].position = 0.42
    ramp_e.color_ramp.elements[1].position = 0.58
    nt.links.new(geo.outputs["Pointiness"], ramp_e.inputs["Fac"])
    inv_e = nt.nodes.new("ShaderNodeInvert")
    nt.links.new(ramp_e.outputs["Color"], inv_e.inputs["Color"])
    scale_e = nt.nodes.new("ShaderNodeMath")
    scale_e.operation = 'MULTIPLY'
    scale_e.inputs[1].default_value = edge
    nt.links.new(inv_e.outputs["Color"], scale_e.inputs[0])

    # grime: noise mask
    noise_g = nt.nodes.new("ShaderNodeTexNoise")
    noise_g.inputs["Scale"].default_value = 9.0
    noise_g.inputs["Detail"].default_value = 6.0
    ramp_g = nt.nodes.new("ShaderNodeValToRGB")
    ramp_g.color_ramp.elements[0].position = 0.35
    ramp_g.color_ramp.elements[1].position = 0.75
    nt.links.new(noise_g.outputs["Fac"], ramp_g.inputs["Fac"])
    scale_g = nt.nodes.new("ShaderNodeMath")
    scale_g.operation = 'MULTIPLY'
    scale_g.inputs[1].default_value = grime
    nt.links.new(ramp_g.outputs["Color"], scale_g.inputs[0])

    # rust streaks: vertically stretched noise, stronger low on the part
    texco = nt.nodes.new("ShaderNodeTexCoord")
    map_s = nt.nodes.new("ShaderNodeMapping")
    map_s.inputs["Scale"].default_value = (6.0, 6.0, 0.7)   # stretch vertically
    nt.links.new(texco.outputs["Object"], map_s.inputs["Vector"])
    noise_r = nt.nodes.new("ShaderNodeTexNoise")
    noise_r.inputs["Scale"].default_value = 3.0
    noise_r.inputs["Detail"].default_value = 8.0
    nt.links.new(map_s.outputs["Vector"], noise_r.inputs["Vector"])
    ramp_r = nt.nodes.new("ShaderNodeValToRGB")
    ramp_r.color_ramp.elements[0].position = 0.45
    ramp_r.color_ramp.elements[1].position = 0.8
    nt.links.new(noise_r.outputs["Fac"], ramp_r.inputs["Fac"])
    scale_r = nt.nodes.new("ShaderNodeMath")
    scale_r.operation = 'MULTIPLY'
    scale_r.inputs[1].default_value = rust
    nt.links.new(ramp_r.outputs["Color"], scale_r.inputs[0])

    # color chain: base -> grime(dark brown) -> rust(orange) -> edge(bare metal)
    mix_g = nt.nodes.new("ShaderNodeMixRGB")
    mix_g.blend_type = 'MIX'
    mix_g.inputs["Color1"].default_value = (*base_rgb, 1)
    mix_g.inputs["Color2"].default_value = (0.05, 0.04, 0.03, 1)
    nt.links.new(scale_g.outputs["Value"], mix_g.inputs["Fac"])

    mix_r = nt.nodes.new("ShaderNodeMixRGB")
    mix_r.inputs["Color2"].default_value = (0.35, 0.14, 0.05, 1)
    nt.links.new(mix_g.outputs["Color"], mix_r.inputs["Color1"])
    nt.links.new(scale_r.outputs["Value"], mix_r.inputs["Fac"])

    mix_e = nt.nodes.new("ShaderNodeMixRGB")
    mix_e.inputs["Color2"].default_value = (0.55, 0.56, 0.58, 1)
    nt.links.new(mix_r.outputs["Color"], mix_e.inputs["Color1"])
    nt.links.new(scale_e.outputs["Value"], mix_e.inputs["Fac"])
    nt.links.new(mix_e.outputs["Color"], bsdf.inputs["Base Color"])

    # roughness: noise variation + edges shinier
    noise_ro = nt.nodes.new("ShaderNodeTexNoise")
    noise_ro.inputs["Scale"].default_value = 14.0
    map_ro = nt.nodes.new("ShaderNodeMapRange")
    map_ro.inputs["To Min"].default_value = rough_lo
    map_ro.inputs["To Max"].default_value = rough_hi
    nt.links.new(noise_ro.outputs["Fac"], map_ro.inputs["Value"])
    sub_e = nt.nodes.new("ShaderNodeMath")
    sub_e.operation = 'MULTIPLY'
    sub_e.inputs[1].default_value = 0.25
    nt.links.new(scale_e.outputs["Value"], sub_e.inputs[0])
    add_ro = nt.nodes.new("ShaderNodeMath")
    add_ro.operation = 'SUBTRACT'
    nt.links.new(map_ro.outputs["Result"], add_ro.inputs[0])
    nt.links.new(sub_e.outputs["Value"], add_ro.inputs[1])
    nt.links.new(add_ro.outputs["Value"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = 0.85 if name != "MAT_coat" else 0.0
    return m


print("weathering materials ...", flush=True)
weather_mat("MAT_armor_dark", (0.16, 0.17, 0.19), rust=0.15, grime=0.55, edge=0.7)
weather_mat("MAT_armor_rust", (0.42, 0.22, 0.10), rust=0.85, grime=0.6, edge=0.5, rough_lo=0.6, rough_hi=0.95)
weather_mat("MAT_metal", (0.45, 0.46, 0.48), rust=0.3, grime=0.4, edge=0.8, rough_lo=0.25, rough_hi=0.6)
weather_mat("MAT_backpack_yellow", (0.65, 0.48, 0.05), rust=0.45, grime=0.5, edge=0.75)
weather_mat("MAT_coat", (0.10, 0.10, 0.12), rust=0.0, grime=0.35, edge=0.15, rough_lo=0.85, rough_hi=1.0)
# coat fabric bump
mc = bpy.data.materials.get("MAT_coat")
if mc:
    nt = mc.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    nb = nt.nodes.new("ShaderNodeTexNoise")
    nb.inputs["Scale"].default_value = 120.0
    nb.inputs["Detail"].default_value = 4.0
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.25
    nt.links.new(nb.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

# ---------------------------------------------------------------- greebles
COLL = bpy.data.collections.get("WRAITH07")


def greeble_mat():
    return bpy.data.materials.get("MAT_metal")


def box_g(name, size, loc, rot=(0, 0, 0), mat_name="MAT_metal"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    m = bpy.data.materials.get(mat_name)
    if m:
        o.data.materials.append(m)
    if COLL:
        for c in o.users_collection:
            c.objects.unlink(o)
        COLL.objects.link(o)
    return o


def cyl_g(name, r, depth, loc, rot=(0, 0, 0), mat_name="MAT_metal", verts=12):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc,
                                        rotation=rot, vertices=verts)
    o = bpy.context.active_object
    o.name = name
    m = bpy.data.materials.get(mat_name)
    if m:
        o.data.materials.append(m)
    if COLL:
        for c in o.users_collection:
            c.objects.unlink(o)
        COLL.objects.link(o)
    return o


def cable_g(name, points, r=0.009, mat_name="MAT_hose"):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(points) - 1)
    for i, p in enumerate(points):
        bp = sp.bezier_points[i]
        bp.co = Vector(p)
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(o)
    m = bpy.data.materials.get(mat_name)
    if m:
        cu.materials.append(m)
    return o


n_g = 0
# backpack vent slats (both sides of the main box)
Z_BP = 1.45
for sx in (1, -1):
    for i in range(3):
        box_g(f"GREEBLE_VENT_{'LR'[sx>0]}_{i}", (0.012, 0.07, 0.012),
              (sx * 0.115, 0.155, Z_BP - 0.06 + i * 0.03), mat_name="MAT_armor_dark")
        n_g += 1
# chest greeble cluster (right of hose port)
box_g("GREEBLE_CHEST_BOX", (0.05, 0.025, 0.035), (0.02, -0.16, 1.42), mat_name="MAT_armor_dark")
cyl_g("GREEBLE_CHEST_KNOB", 0.012, 0.02, (0.02, -0.175, 1.42), rot=(math.radians(90), 0, 0))
n_g += 2
# cable runs: chest hose port -> backpack (both sides)
cable_g("CABLE_CHEST_BP_L", [(0.10, -0.15, 1.51), (0.16, -0.02, 1.56), (0.12, 0.10, 1.50)])
cable_g("CABLE_CHEST_BP_R", [(-0.10, -0.15, 1.51), (-0.16, -0.02, 1.55), (-0.12, 0.10, 1.49)])
# pauldron hydraulic piston (left heavy stack)
cyl_g("GREEBLE_PISTON_BODY", 0.014, 0.10, (0.30, 0.06, 1.44), rot=(math.radians(20), math.radians(-15), 0))
cyl_g("GREEBLE_PISTON_ROD", 0.007, 0.08, (0.315, 0.045, 1.38), rot=(math.radians(20), math.radians(-15), 0))
n_g += 2
# shin hydraulic tendons
for sx in (1, -1):
    cyl_g(f"GREEBLE_SHIN_TENDON_{'LR'[sx>0]}", 0.006, 0.22, (sx * 0.115, 0.075, 0.32),
          rot=(math.radians(4), 0, 0), mat_name="MAT_hose")
    n_g += 1
print(f"greebles placed: {n_g} + 2 cables", flush=True)

# ---------------------------------------------------------------- renders
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = 720
scene.render.resolution_y = 1200
cam = scene.camera
cam_data = cam.data

# front 3/4
cam_data.lens = 50
cam.location = (1.9, -2.6, 1.5)
d = Vector((0, 0, 1.05)) - Vector(cam.location)
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = os.path.join(OUT, "beauty_weather_34.png")
bpy.ops.render.render(write_still=True)
print("BEAUTY 3/4 done", flush=True)

# profile
cam.location = (-3.0, -0.4, 1.3)
d = Vector((0, 0, 1.0)) - Vector(cam.location)
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = os.path.join(OUT, "beauty_weather_side.png")
bpy.ops.render.render(write_still=True)
print("BEAUTY SIDE done", flush=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "WRAITH07_weather.blend"))
print(f"WRAITH07 WEATHER PASS COMPLETE: {n_g} greebles -> {OUT}", flush=True)
