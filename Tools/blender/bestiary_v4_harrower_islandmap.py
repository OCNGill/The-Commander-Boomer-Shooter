"""bestiary_v4_harrower_islandmap.py — color-keyed island map (parameterized enemy).

Harrower is fully segmented (50+ islands) — cutting fragments on bbox guesses is
how you destroy a design. This renders an enemy with EVERY connected component
assigned a unique saturated color, from the same camera as the hero render.
Vision then names the target features BY COLOR, and the follow-up surgery
deletes/moves exactly those islands.

Usage: blender -b -P Tools/blender/bestiary_v4_harrower_islandmap.py -- BESTIARY_Harrower
       (default enemy: BESTIARY_Harrower)
Output: Tools/blender/out_bestiary_v4_fix/<ENEMY>_islandmap.png
        + <ENEMY>_islandmap_key.json (component -> color -> bbox -> vert count)
"""
import bpy
import os
import sys
import json
import math
import mathutils

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4')
FIX = os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4_fix')
RIGP = os.path.join(REPO, 'Tools', 'blender', 'out_lighting_v4', 'rig_params.json')
NAME = 'BESTIARY_Harrower'
if '--' in sys.argv:
    arg = sys.argv[sys.argv.index('--') + 1]
    if arg.startswith('BESTIARY_'):
        NAME = arg
os.makedirs(FIX, exist_ok=True)


def L(m):
    print('[ISLANDMAP] ' + str(m), flush=True)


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
    return list(groups.values())


bpy.ops.wm.read_factory_settings(use_empty=True)
fbx = os.path.join(SRC, NAME + '.fbx')
bpy.ops.import_scene.fbx(filepath=fbx)
obj = next(o for o in bpy.data.objects if o.type == 'MESH')
me = obj.data
comps = components(me)
L('%s: %d components' % (NAME, len(comps)))

# unique color per component (golden-ratio hue walk, full saturation/value)
key = []
mats = []
phi = 0.6180339887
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
    mats.append(m)
    xs = [me.vertices[v].co.x for v in verts]
    ys = [me.vertices[v].co.y for v in verts]
    zs = [me.vertices[v].co.z for v in verts]
    key.append({'comp': i, 'hsv': [round(hue, 4), 1.0, 1.0],
                'rgb': [round(c.r, 3), round(c.g, 3), round(c.b, 3)],
                'verts': len(verts),
                'bbox': [round(min(xs), 3), round(min(ys), 3), round(min(zs), 3),
                         round(max(xs), 3), round(max(ys), 3), round(max(zs), 3)]})

# assign: clear slots, add all island mats, set per-face material by component
me.materials.clear()
for m in mats:
    me.materials.append(m)
comp_of_vert = {}
for i, verts in enumerate(comps):
    for v in verts:
        comp_of_vert[v] = i
for poly in me.polygons:
    poly.material_index = comp_of_vert.get(poly.vertices[0], 0)

# studio: white-ish world so colors read true, flat ground, even light
scene = bpy.context.scene
world = bpy.data.worlds.new('map_world')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.35, 0.35, 0.38, 1.0)
bg.inputs['Strength'].default_value = 1.0
M_G = bpy.data.materials.new('map_ground')
M_G.use_nodes = True
M_G.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (0.25, 0.25, 0.25, 1.0)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
g = bpy.context.active_object
g.data.materials.append(M_G)
bpy.ops.object.light_add(type='SUN', location=(5, -5, 8))
s = bpy.context.active_object
s.data.energy = 3.0
s.rotation_euler = (math.radians(50), 0, math.radians(30))
bpy.ops.object.light_add(type='AREA', location=(-5, -4, 5))
a = bpy.context.active_object
a.data.energy = 300.0
a.data.size = 6.0

# camera: same az/dist/z/lens/target as the hero render params
with open(RIGP) as f:
    rig = json.load(f)
cam_p = rig.get('per_enemy', {}).get(NAME, {}).get('camera', {})
az = math.radians(cam_p.get('az', 305.0))
dist = cam_p.get('dist', 3.0)
cam_z = cam_p.get('z', 1.0)
target = cam_p.get('target', [0.0, 0.0, 0.6])
cd = bpy.data.cameras.new('cam_map')
cd.lens = cam_p.get('lens', 50.0)
cam = bpy.data.objects.new('cam_map', cd)
bpy.context.collection.objects.link(cam)
cam.location = (target[0] + dist * math.cos(az), target[1] + dist * math.sin(az), cam_z)
d = mathutils.Vector(target) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 16
scene.render.resolution_x, scene.render.resolution_y = 720, 900
scene.view_settings.view_transform = 'Standard'  # true colors, no AgX shift
out_png = os.path.join(FIX, NAME + '_islandmap.png')
scene.render.filepath = out_png
bpy.ops.render.render(write_still=True)
L('rendered %s' % out_png)

with open(os.path.join(FIX, NAME + '_islandmap_key.json'), 'w') as f:
    json.dump({'enemy': NAME, 'components': key}, f, indent=1)
L('RESULT islandmap complete enemy=%s components=%d' % (NAME, len(key)))
