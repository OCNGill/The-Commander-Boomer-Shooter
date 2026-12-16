#!/usr/bin/env python3
"""
plymouth_layout_textured.py — REAL Plymouth MA district, TEXTURED, Cycles.

Builds the OSM massing (same geometry as plymouth_layout.py) with Poly Haven CC0
PBR textures via box projection: asphalt roads, grass ground, brick/plaster/wood
walls + roof-tile tops (hash per building), procedural water, urban HDRI world.
Renders 3 views: aerial 45deg, harbor approach, street canyon.

Headless: blender -b -P plymouth_layout_textured.py
Env: OSM_JSON, TEX_DIR (default ~/plymouth/textures), HDRI (urban_street_02 hdr)
"""
import bpy
import bmesh
import json
import math
import os
import random
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("PLYMOUTH_OUT", SCRIPT_DIR)
DATA = os.environ.get("OSM_JSON", os.path.join(SCRIPT_DIR, "data", "plymouth_district.json"))
TEX = os.environ.get("TEX_DIR", os.path.expanduser("~/plymouth/textures"))
HDRI = os.environ.get("HDRI", os.path.join(TEX, "urban_street_02", "urban_street_02_2k.hdr"))

ROAD_WIDTH = {
    "motorway": 14.0, "trunk": 12.0, "primary": 10.0, "secondary": 8.5,
    "tertiary": 7.0, "residential": 6.0, "unclassified": 5.0, "pedestrian": 4.0,
}
LEVEL_H = 3.2
DEFAULT_LEVELS = 2
WALL_SLUGS = ("patterned_brick_wall_03", "plastered_wall_05", "wood_planks")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

with open(DATA, "r", encoding="utf-8") as f:
    osm = json.load(f)
roads = osm.get("roads", [])
buildings = osm.get("buildings", [])
water = osm.get("water", [])
parks = osm.get("parks", [])
print(f"OSM in: roads={len(roads)} buildings={len(buildings)} water={len(water)} parks={len(parks)}", flush=True)

COLL = bpy.data.collections.new("PLYMOUTH")
scene.collection.children.link(COLL)


def find_img(slug, kind):
    for res in ("2k", "1k"):
        p = os.path.join(TEX, slug, f"{slug}_{kind}_{res}.jpg")
        if os.path.exists(p):
            return p
    return None


def tex_mat(name, slug, tile_m, use_normal=True):
    """Box-projected PBR material: diff->base, rough->roughness, nor_gl->normal."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / tile_m,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img_node(kind, colorspace):
        p = find_img(slug, kind)
        if not p:
            return None
        im = bpy.data.images.load(p)
        im.colorspace_settings.name = colorspace
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = im
        n.projection = 'BOX'
        n.projection_blend = 0.3
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    d = img_node("diff", 'sRGB')
    if d:
        nt.links.new(d.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (0.4, 0.38, 0.35, 1)
    r = img_node("rough", 'Non-Color')
    if r:
        nt.links.new(r.outputs["Color"], bsdf.inputs["Roughness"])
    if use_normal:
        nrm = img_node("nor_gl", 'Non-Color')
        if nrm:
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nm.inputs["Strength"].default_value = 1.0
            nt.links.new(nrm.outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def flat_mat(name, color, rough=0.85, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


print("building materials ...", flush=True)
M_ROAD = tex_mat("MAT_road", "asphalt_03", 5.0)
M_GROUND = tex_mat("MAT_ground", "grass_ground", 6.0)
M_PARK = tex_mat("MAT_park", "grass_ground", 6.0)
M_WALLS = [tex_mat(f"MAT_wall_{i}", s, 2.5) for i, s in enumerate(WALL_SLUGS)]
M_ROOF = tex_mat("MAT_roof", "roof_tiles", 2.0)
M_WATER = flat_mat("MAT_water", (0.03, 0.08, 0.12), rough=0.08)
wn = M_WATER.node_tree
wb = wn.nodes.get("Principled BSDF")
noise = wn.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 40.0
bump = wn.nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.15
wn.links.new(noise.outputs["Fac"], bump.inputs["Height"])
wn.links.new(bump.outputs["Normal"], wb.inputs["Normal"])


def bm_box_uv(bm, tile):
    """Box-projected UVs: dominant-axis planar projection, tile meters per UV unit.
    REQUIRED so UE textures sample correctly (massing meshes ship without UVs)."""
    uv_layer = bm.loops.layers.uv.new("UVBox")
    for f in bm.faces:
        n = f.normal
        if abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z):
            ax = 0
        elif abs(n.y) >= abs(n.z):
            ax = 1
        else:
            ax = 2
        for l in f.loops:
            v = l.vert.co
            if ax == 2:
                u, w = v.x, v.y
            elif ax == 1:
                u, w = v.x, v.z
            else:
                u, w = v.y, v.z
            l[uv_layer].uv = (u / tile, w / tile)


def mesh_box_uv(mesh, tile):
    if mesh.uv_layers:
        for uv in list(mesh.uv_layers):
            mesh.uv_layers.remove(uv)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm_box_uv(bm, tile)
    bm.to_mesh(mesh)
    bm.free()


def poly_face(name, pts, z, material):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [bm.verts.new((p[0], p[1], z)) for p in pts]
    try:
        bm.faces.new(verts)
    except ValueError:
        bm.free()
        mesh.free()
        return None
    bm_box_uv(bm, 6.0)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(material)
    COLL.objects.link(obj)
    return obj


def extruded_building(name, pts, levels, wall_idx):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [bm.verts.new((p[0], p[1], 0.0)) for p in pts]
    try:
        face = bm.faces.new(verts)
    except ValueError:
        bm.free()
        mesh.free()
        return None
    ret = bmesh.ops.extrude_face_region(bm, geom=[face])
    up_verts = [v for v in ret["geom"] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=up_verts, vec=(0, 0, levels * LEVEL_H))
    bm.normal_update()
    # roof = faces with upward normal -> material slot 1
    for f in bm.faces:
        if f.normal.z > 0.9:
            f.material_index = 1
    bm_box_uv(bm, 2.5)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(M_WALLS[wall_idx])
    obj.data.materials.append(M_ROOF)
    COLL.objects.link(obj)
    return obj


def ribbon(name, pts, width, z=0.02):
    if len(pts) < 2:
        return None
    left, right = [], []
    n = len(pts)
    for i in range(n):
        if i == 0:
            d = Vector((pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], 0)).normalized()
        elif i == n - 1:
            d = Vector((pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1], 0)).normalized()
        else:
            d1 = Vector((pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], 0)).normalized()
            d2 = Vector((pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1], 0)).normalized()
            d = (d1 + d2).normalized()
        perp = Vector((-d.y, d.x, 0)) * (width / 2.0)
        left.append((pts[i][0] + perp.x, pts[i][1] + perp.y))
        right.append((pts[i][0] - perp.x, pts[i][1] - perp.y))
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    lv = [bm.verts.new((p[0], p[1], z)) for p in left]
    rv = [bm.verts.new((p[0], p[1], z)) for p in right]
    for i in range(n - 1):
        try:
            bm.faces.new((lv[i], lv[i + 1], rv[i + 1], rv[i]))
        except ValueError:
            pass
    bm_box_uv(bm, 5.0)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(M_ROAD)
    COLL.objects.link(obj)
    return obj


rng = random.Random(7)
n_b = 0
for b in buildings:
    pts = b["pts"]
    if len(pts) < 4:
        continue
    try:
        levels = int(b.get("levels") or DEFAULT_LEVELS)
    except (ValueError, TypeError):
        levels = DEFAULT_LEVELS
    levels = max(1, min(levels, 12))
    wall_idx = abs(int(b["id"])) % len(WALL_SLUGS)
    if extruded_building(f"BLDG_{b['id']}", pts[:-1], levels, wall_idx):
        n_b += 1
print(f"buildings: {n_b}", flush=True)

n_r = 0
road_polylines = []
for r in roads:
    w = ROAD_WIDTH.get(r["type"], 6.0)
    if ribbon(f"ROAD_{r['id']}", r["pts"], w):
        n_r += 1
        road_polylines.append((r, w))
print(f"roads: {n_r}", flush=True)

for wt in water:
    poly_face(f"WATER_{wt['id']}", wt["pts"][:-1], -0.05, M_WATER)
for pk in parks:
    poly_face(f"PARK_{pk['id']}", pk["pts"][:-1], 0.01, M_PARK)

bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -0.12))
g = bpy.context.active_object
g.name = "GROUND"
g.data.materials.append(M_GROUND)
mesh_box_uv(g.data, 6.0)

# ---------------------------------------------------------------- bounds
xs = [p[0] for r in roads for p in r["pts"]] + [p[0] for b in buildings for p in b["pts"]]
ys = [p[1] for r in roads for p in r["pts"]] + [p[1] for b in buildings for p in b["pts"]]
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
span = max(max(xs) - min(xs), max(ys) - min(ys))
print(f"span {span:.0f} m center ({cx:.0f},{cy:.0f})", flush=True)

# ---------------------------------------------------------------- world: HDRI + sun
scene.world = bpy.data.worlds.new("W")
scene.world.use_nodes = True
wnt = scene.world.node_tree
bg = wnt.nodes.get("Background")
if os.path.exists(HDRI):
    env = wnt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(HDRI)
    wnt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    print(f"HDRI world: {HDRI}", flush=True)
else:
    bg.inputs["Color"].default_value = (0.4, 0.5, 0.65, 1)
    bg.inputs["Strength"].default_value = 0.8
    print("!! HDRI missing - flat sky", flush=True)

sun = bpy.data.lights.new("SUN", 'SUN')
sun.energy = 3.5
sun.angle = math.radians(0.53)
so = bpy.data.objects.new("SUN", sun)
so.rotation_euler = (math.radians(50), 0, math.radians(140))
scene.collection.objects.link(so)

# ---------------------------------------------------------------- Cycles renders
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 960
scene.render.film_transparent = False

cam_data = bpy.data.cameras.new("CAM")
cam_data.clip_start = 0.5
cam_data.clip_end = span * 8
cam = bpy.data.objects.new("CAM", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam


def look_at(loc, target):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


# (a) aerial 45deg
cam_data.lens = 40
look_at((cx - span * 0.45, cy - span * 0.55, span * 0.42), (cx, cy, 0))
scene.render.filepath = os.path.join(OUT, "tex_aerial.png")
bpy.ops.render.render(write_still=True)
print("AERIAL done", flush=True)

# (b) harbor approach: low from the south-west, looking across toward town
cam_data.lens = 35
look_at((cx - span * 0.30, cy - span * 0.42, 55), (cx + span * 0.05, cy + span * 0.1, 8))
scene.render.filepath = os.path.join(OUT, "tex_harbor.png")
bpy.ops.render.render(write_still=True)
print("HARBOR done", flush=True)

# (c) street canyon: along the longest road near center
best = None
for r, w in road_polylines:
    mid = r["pts"][len(r["pts"]) // 2]
    d = math.hypot(mid[0] - cx, mid[1] - cy)
    length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(r["pts"], r["pts"][1:]))
    score = length / (1 + d / 100.0)
    if best is None or score > best[0]:
        best = (score, r, w)
if best:
    r = best[1]
    pts = r["pts"]
    i0 = len(pts) // 4
    i1 = min(len(pts) - 1, i0 + 12)
    p0 = Vector((pts[i0][0], pts[i0][1], 2.2))
    p1 = Vector((pts[i1][0], pts[i1][1], 2.2))
    cam_data.lens = 28
    look_at(p0, p1)
    scene.render.filepath = os.path.join(OUT, "tex_street.png")
    bpy.ops.render.render(write_still=True)
    print("STREET done", flush=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "plymouth_textured.blend"))

# ---- FBX export (UV'd + material names intact) for UE import
bpy.ops.object.select_all(action='DESELECT')
n_export = 0
for obj in COLL.objects:
    if obj.type == 'MESH':
        obj.select_set(True)
        n_export += 1
bpy.context.view_layer.objects.active = COLL.objects[0] if COLL.objects else None
if n_export:
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "plymouth_layout.fbx"),
                             use_selection=True, apply_scale_options='FBX_SCALE_ALL',
                             path_mode='AUTO', embed_textures=False)
    print(f"FBX exported: {n_export} objects -> plymouth_layout.fbx", flush=True)
print(f"PLYMOUTH TEXTURED COMPLETE: {n_b} buildings, {n_r} roads -> {OUT}", flush=True)
