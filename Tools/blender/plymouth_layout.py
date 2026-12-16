#!/usr/bin/env python3
"""
plymouth_layout.py — REAL Plymouth MA district massing from OSM vectors.

Input:  Tools/assets/staging/osm_plymouth/plymouth_district.json (fetch_osm_plymouth.py)
Output: plymouth_layout.blend / .fbx + layout_top.png (ortho) + layout_harbor.png

Buildings: footprint polygons extruded by building:levels x 3.2m (default 2 levels).
Roads: centerline polylines -> flat ribbons, width by class.
Water/parks: filled polygons at slight z offsets. Ground plane underneath.
All units: meters, local equirectangular frame (origin = district center).

Headless: blender -b -P plymouth_layout.py
"""
import bpy
import bmesh
import json
import math
import os
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("PLYMOUTH_OUT", SCRIPT_DIR)
DATA = os.environ.get("OSM_JSON", os.path.join(
    os.path.dirname(SCRIPT_DIR), "assets", "staging", "osm_plymouth", "plymouth_district.json"))

ROAD_WIDTH = {
    "motorway": 14.0, "trunk": 12.0, "primary": 10.0, "secondary": 8.5,
    "tertiary": 7.0, "residential": 6.0, "unclassified": 5.0, "pedestrian": 4.0,
}
LEVEL_H = 3.2
DEFAULT_LEVELS = 2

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


def mat(name, color, rough=0.8, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


M_GROUND = mat("MAT_ground", (0.16, 0.17, 0.15))
M_BUILD = mat("MAT_building", (0.42, 0.38, 0.34), rough=0.85)
M_ROAD = mat("MAT_road", (0.10, 0.10, 0.11), rough=0.9)
M_WATER = mat("MAT_water", (0.05, 0.10, 0.16), rough=0.15, metal=0.0)
M_PARK = mat("MAT_park", (0.12, 0.22, 0.10), rough=0.95)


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
    """Flat polygon from [(x,y),...] at height z."""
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


def extruded_building(name, pts, levels):
    """Footprint polygon -> vertical extrusion (massing)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [bm.verts.new((p[0], p[1], 0.0)) for p in pts]
    try:
        face = bm.faces.new(verts)
    except ValueError:
        bm.free()
        mesh.free()
        return None
    # extrude up
    ret = bmesh.ops.extrude_face_region(bm, geom=[face])
    up_verts = [v for v in ret["geom"] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=up_verts, vec=(0, 0, levels * LEVEL_H))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(M_BUILD)
    COLL.objects.link(obj)
    return obj


def ribbon(name, pts, width, z=0.02):
    """Centerline polyline -> flat ribbon mesh (road surface)."""
    if len(pts) < 2:
        return None
    # per-point perpendicular offsets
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


# ---- build
n_b = 0
for i, b in enumerate(buildings):
    pts = b["pts"]
    if len(pts) < 4:
        continue
    try:
        levels = int(b.get("levels") or DEFAULT_LEVELS)
    except (ValueError, TypeError):
        levels = DEFAULT_LEVELS
    levels = max(1, min(levels, 12))
    if extruded_building(f"BLDG_{b['id']}", pts[:-1], levels):
        n_b += 1
print(f"buildings extruded: {n_b}", flush=True)

n_r = 0
for r in roads:
    w = ROAD_WIDTH.get(r["type"], 6.0)
    if ribbon(f"ROAD_{r['id']}", r["pts"], w):
        n_r += 1
print(f"road ribbons: {n_r}", flush=True)

n_w = 0
for i, wt in enumerate(water):
    if poly_face(f"WATER_{wt['id']}", wt["pts"][:-1], -0.05, M_WATER):
        n_w += 1
n_p = 0
for i, pk in enumerate(parks):
    if poly_face(f"PARK_{pk['id']}", pk["pts"][:-1], 0.01, M_PARK):
        n_p += 1
print(f"water polys: {n_w}  park polys: {n_p}", flush=True)

# ground
bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -0.12))
g = bpy.context.active_object
g.name = "GROUND"
g.data.materials.append(M_GROUND)
mesh_box_uv(g.data, 6.0)

# ---- bounds + cameras
xs = [p[0] for r in roads for p in r["pts"]] + [p[0] for b in buildings for p in b["pts"]]
ys = [p[1] for r in roads for p in r["pts"]] + [p[1] for b in buildings for p in b["pts"]]
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
span = max(max(xs) - min(xs), max(ys) - min(ys))
print(f"district span: {span:.0f} m, center ({cx:.0f}, {cy:.0f})", flush=True)

sun = bpy.data.lights.new("SUN", 'SUN')
sun.energy = 3.0
so = bpy.data.objects.new("SUN", sun)
so.rotation_euler = (math.radians(45), 0, math.radians(30))  # OBJECT, not light datablock
scene.collection.objects.link(so)
scene.world = bpy.data.worlds.new("W")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.40, 0.48, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

cam_data = bpy.data.cameras.new("CAM")
cam_data.clip_start = 1.0
cam_data.clip_end = span * 6.0   # district is km-scale; default 100 clips everything to black
cam = bpy.data.objects.new("CAM", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = 1200
scene.render.resolution_y = 1200
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_cavity = True

# top ortho
cam_data.type = 'ORTHO'
cam_data.ortho_scale = span * 1.05
cam.location = (cx, cy, span * 1.2)
cam.rotation_euler = (0, 0, 0)
scene.render.filepath = os.path.join(OUT, "layout_top.png")
bpy.ops.render.render(write_still=True)
print("TOP render done", flush=True)

# harbor perspective (from the south-west, looking across)
cam_data.type = 'PERSP'
cam_data.lens = 35
cam.location = (cx - span * 0.45, cy - span * 0.55, span * 0.28)
direction = Vector((cx, cy, 0)) - Vector(cam.location)
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = os.path.join(OUT, "layout_harbor.png")
bpy.ops.render.render(write_still=True)
print("HARBOR render done", flush=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "plymouth_layout.blend"))
bpy.ops.object.select_all(action='DESELECT')
for obj in COLL.objects:
    if obj.type == 'MESH':
        obj.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "plymouth_layout.fbx"),
                         use_selection=True, apply_scale_options='FBX_SCALE_ALL',
                         path_mode='AUTO', embed_textures=False)
print(f"PLYMOUTH LAYOUT COMPLETE: {n_b} buildings, {n_r} roads, {n_w} water, {n_p} parks -> {OUT}", flush=True)
