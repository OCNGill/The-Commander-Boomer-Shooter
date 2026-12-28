"""ratline_head_closeup.py — close-up renders of the Ratline head region.

Two passes on the ORIGINAL FBX: (1) normal materials, (2) island-map colors.
Camera framed tight on the head (z~1.95, y~-0.25) so vision can name exactly
which islands are the eyes / what reads wrong at eye scale.

Run: blender -b -P Tools/blender/ratline_head_closeup.py
Outputs: out_bestiary_v4_fix/Ratline_head_normal.png
         out_bestiary_v4_fix/Ratline_head_islandmap.png
"""
import bpy
import os
import json
import math
import colorsys
import mathutils

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4')
FIX = os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4_fix')
NAME = 'BESTIARY_Ratline'


def L(m):
    print('[CLOSEUP] ' + str(m), flush=True)


def components(me):
    n = len(me.vertices)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for e in me.edges:
        ra, rb = find(e.vertices[0]), find(e.vertices[1])
        if ra != rb:
            parent[rb] = ra
    groups = {}
    for v in range(n):
        groups.setdefault(find(v), []).append(v)
    return sorted(groups.values(), key=lambda vs: min(vs))


def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, NAME + '.fbx'))
    obj = next(o for o in bpy.data.objects if o.type == 'MESH')
    scene = bpy.context.scene
    world = bpy.data.worlds.new('w')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.3, 0.3, 0.32, 1.0)
    bg.inputs['Strength'].default_value = 1.0
    bpy.ops.object.light_add(type='SUN', location=(3, -4, 6))
    s = bpy.context.active_object
    s.data.energy = 3.0
    s.rotation_euler = (math.radians(55), 0, math.radians(25))
    bpy.ops.object.light_add(type='AREA', location=(-3, -3, 3))
    a = bpy.context.active_object
    a.data.energy = 200.0
    a.data.size = 4.0
    a.rotation_euler = (math.radians(60), 0, math.radians(-40))
    return obj, scene


def add_cam(scene, target, dist, z, lens=85.0, az=305.0):
    azr = math.radians(az)
    cd = bpy.data.cameras.new('c')
    cd.lens = lens
    cam = bpy.data.objects.new('c', cd)
    bpy.context.collection.objects.link(cam)
    cam.location = (target[0] + dist * math.cos(azr), target[1] + dist * math.sin(azr), z)
    d = mathutils.Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 24
    scene.render.resolution_x, scene.render.resolution_y = 900, 900
    scene.view_settings.view_transform = 'Standard'


# ── pass 1: normal materials, head close-up ─────────────────────────────
obj, scene = setup_scene()
add_cam(scene, target=(0.0, -0.25, 1.95), dist=0.9, z=2.0)
scene.view_settings.view_transform = 'AgX'
scene.view_settings.exposure = 1.0
out1 = os.path.join(FIX, 'Ratline_head_normal.png')
scene.render.filepath = out1
bpy.ops.render.render(write_still=True)
L('rendered %s' % out1)

# ── pass 2: island colors on the same close-up ──────────────────────────
me = obj.data
comps = components(me)
phi = 0.6180339887
me.materials.clear()
comp_of_vert = {}
key = []
for i, verts in enumerate(comps):
    hue = (i * phi) % 1.0
    c = mathutils.Color()
    c.hsv = (hue, 1.0, 1.0)
    m = bpy.data.materials.new('isl_%02d' % i)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (c.r, c.g, c.b, 1.0)
    b.inputs['Roughness'].default_value = 0.6
    b.inputs['Emission Color'].default_value = (c.r, c.g, c.b, 1.0)
    b.inputs['Emission Strength'].default_value = 0.35
    me.materials.append(m)
    for v in verts:
        comp_of_vert[v] = i
    xs = [me.vertices[v].co.x for v in verts]
    ys = [me.vertices[v].co.y for v in verts]
    zs = [me.vertices[v].co.z for v in verts]
    bbb = [round(min(xs), 3), round(min(ys), 3), round(min(zs), 3),
           round(max(xs), 3), round(max(ys), 3), round(max(zs), 3)]
    # head-region components only in the key (z > 1.8)
    if bbb[2] > 1.8:
        key.append({'comp': i, 'rgb': [round(c.r, 3), round(c.g, 3), round(c.b, 3)],
                    'verts': len(verts), 'bbox': bbb})
for poly in me.polygons:
    poly.material_index = comp_of_vert.get(poly.vertices[0], 0)
out2 = os.path.join(FIX, 'Ratline_head_islandmap.png')
scene.render.filepath = out2
bpy.ops.render.render(write_still=True)
L('rendered %s' % out2)

with open(os.path.join(FIX, 'Ratline_head_islandmap_key.json'), 'w') as f:
    json.dump({'enemy': NAME, 'head_region_components': key}, f, indent=1)
L('RESULT closeups done head_comps=%d' % len(key))
