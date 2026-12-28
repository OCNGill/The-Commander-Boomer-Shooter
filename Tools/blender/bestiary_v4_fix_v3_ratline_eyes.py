"""bestiary_v4_fix_v3_ratline_eyes.py — Ratline eye fix, vision-prescription-driven.

Close-up evidence (Ratline_head_normal.png + islandmap, 2026-12-28):
  - NO distinct eye pieces exist; the eye region is occupied by two small
    CHITIN_BONE knobs on the snout-base side planes (open, below the brow).
  - The only emissive "eye" (crown ACCENT_EMISSIVE lenses) is a pale-on-pale
    smear shoved under the brow overhang — reads as a light leak, not an eye.
  - Prescription: high-contrast eyes at the open side-plane eye position.

v3 surgery (from the ORIGINAL FBX):
  1. ASSIGN ACCENT_EMISSIVE material to the two snout-base knob components
     (bboxes measured from the census/islandmap keys) -> glowing eye-shine at
     the eye position on the open side plane, not under the brow.
  2. SCALE the knobs 1.3x about centroid (presence at gameplay distance).
  3. Crown lenses (comp68/70) LEFT AT ORIGINAL — crest decor, not eyes.
     (v2's move of them is superseded; v2 outputs remain as history.)

Renders: head close-up (same cam as the evidence pass) + hero (retuned rig).
Run: blender -b -P Tools/blender/bestiary_v4_fix_v3_ratline_eyes.py
"""
import bpy
import os
import json
import math
import mathutils

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4')
FIX = os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4_fix')
RIGP = os.path.join(REPO, 'Tools', 'blender', 'out_lighting_v4', 'rig_params.json')
NAME = 'BESTIARY_Ratline'

# snout-base eye-position knobs (CHITIN_BONE, 14 verts each) — census-measured
KNOB_BBOXES = [
    [-0.016, -0.165, 1.888, 0.009, -0.139, 1.916],   # left knob
    [0.032, -0.158, 1.888, 0.057, -0.133, 1.916],    # right knob
]
TOL = 0.006
SCALE = 1.3


def L(m):
    print('[FIX3] ' + str(m), flush=True)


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


def comp_bbox(me, verts):
    xs = [me.vertices[v].co.x for v in verts]
    ys = [me.vertices[v].co.y for v in verts]
    zs = [me.vertices[v].co.z for v in verts]
    return [min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)]


def find_verts(me, comps, bbox):
    for verts in comps:
        mb = comp_bbox(me, verts)
        if all(abs(a - b) <= TOL for a, b in zip(mb, bbox)):
            return verts
    return None


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, NAME + '.fbx'))
obj = next(o for o in bpy.data.objects if o.type == 'MESH')
me = obj.data
comps = components(me)
L('%s loaded: %d components' % (NAME, len(comps)))

# find the ACCENT_EMISSIVE material slot
emi_slot = None
for i, m in enumerate(me.materials):
    if m and 'ACCENT_EMISSIVE' in m.name:
        emi_slot = i
        break
if emi_slot is None:
    L('FATAL: no ACCENT_EMISSIVE slot found in %s' % [m.name if m else None for m in me.materials])
    raise SystemExit(1)
L('ACCENT_EMISSIVE slot index = %d' % emi_slot)

actions = []
for bbox in KNOB_BBOXES:
    verts = find_verts(me, comps, bbox)
    if verts is None:
        L('NO MATCH for knob bbox %s' % bbox)
        actions.append({'matched': False, 'bbox': bbox})
        continue
    vset = set(verts)
    # 1. material reassign: faces of this component -> emissive slot
    n_faces = 0
    for poly in me.polygons:
        if poly.vertices[0] in vset:
            poly.material_index = emi_slot
            n_faces += 1
    # 2. scale 1.3x about centroid
    c = mathutils.Vector((0, 0, 0))
    for v in verts:
        c += me.vertices[v].co
    c /= len(verts)
    for v in verts:
        co = me.vertices[v].co
        me.vertices[v].co = c + (co - c) * SCALE
    me.update()
    L('EYE FIX knob bbox=%s verts=%d faces=%d scale=%.1f -> ACCENT_EMISSIVE' %
      (bbox, len(verts), n_faces, SCALE))
    actions.append({'matched': True, 'bbox': bbox, 'verts': len(verts),
                    'faces': n_faces, 'scale': SCALE})
    comps = components(me)

# export
out_fbx = os.path.join(FIX, NAME + '_v3.fbx')
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.fbx(filepath=out_fbx, use_selection=True,
                         apply_scale_options='FBX_SCALE_ALL',
                         path_mode='COPY', embed_textures=False)
L('EXPORTED %s (%.1f KB)' % (out_fbx, os.path.getsize(out_fbx) / 1024))

scene = bpy.context.scene


def add_lights_and_ground():
    world = bpy.data.worlds.new('w3')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.3, 0.3, 0.32, 1.0)
    bg.inputs['Strength'].default_value = 1.0
    MG = bpy.data.materials.new('g3')
    MG.use_nodes = True
    MG.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (0.25, 0.25, 0.25, 1.0)
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(MG)
    bpy.ops.object.light_add(type='SUN', location=(3, -4, 6))
    s = bpy.context.active_object
    s.data.energy = 3.0
    s.rotation_euler = (math.radians(55), 0, math.radians(25))
    bpy.ops.object.light_add(type='AREA', location=(-3, -3, 3))
    a = bpy.context.active_object
    a.data.energy = 200.0
    a.data.size = 4.0
    a.rotation_euler = (math.radians(60), 0, math.radians(-40))


def add_cam(target, dist, z, lens, az, res=900):
    azr = math.radians(az)
    cd = bpy.data.cameras.new('c3')
    cd.lens = lens
    cam = bpy.data.objects.new('c3', cd)
    bpy.context.collection.objects.link(cam)
    cam.location = (target[0] + dist * math.cos(azr), target[1] + dist * math.sin(azr), z)
    d = mathutils.Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 24
    scene.render.resolution_x = res
    scene.render.resolution_y = res


# ── head close-up (evidence cam, matches the prescription pass) ──
add_lights_and_ground()
add_cam(target=(0.0, -0.25, 1.95), dist=0.9, z=2.0, lens=85.0, az=305.0)
scene.view_settings.view_transform = 'Standard'
out_close = os.path.join(FIX, 'Ratline_head_v3_closeup.png')
scene.render.filepath = out_close
bpy.ops.render.render(write_still=True)
L('RENDERED %s' % out_close)

# ── hero (retuned rig, for the re-score) ──
with open(RIGP) as f:
    rig = json.load(f)
p = rig.get('per_enemy', {}).get(NAME, {})
cam_p = p.get('camera', {})
# rebuild scene lights for hero rig: remove sun/area/closeup lights, add rig lights
for o in list(bpy.data.objects):
    if o.type == 'LIGHT':
        bpy.data.objects.remove(o, do_unlink=True)
world = scene.world
world.node_tree.nodes.get('Background').inputs['Color'].default_value = (0.05, 0.065, 0.085, 1.0)
world.node_tree.nodes.get('Background').inputs['Strength'].default_value = 1.0


def aim(o, t):
    d = mathutils.Vector(t) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


anchor = p.get('anchor', cam_p.get('target', [0, 0, 0.6]))
bpy.ops.object.light_add(type='AREA', location=(-2.6, -3.0, 3.1))
k = bpy.context.active_object
k.data.energy, k.data.size = 900.0, 3.2
k.data.color = (0.62, 0.78, 1.0)
aim(k, anchor)
bpy.ops.object.light_add(type='AREA', location=(2.8, 2.4, 2.4))
fl = bpy.context.active_object
fl.data.energy, fl.data.size = 320.0, 1.8
fl.data.color = (0.35, 0.9, 0.55)
aim(fl, anchor)
bpy.ops.object.light_add(type='POINT', location=(0.0, -0.6, 0.06))
bpy.context.active_object.data.energy = 45.0
az = math.radians(cam_p.get('az', 305.0))
dist = cam_p.get('dist', 3.0)
target = cam_p.get('target', [0.0, 0.0, 0.6])
cd = bpy.data.cameras.new('c3h')
cd.lens = cam_p.get('lens', 50.0)
cam = bpy.data.objects.new('c3h', cd)
bpy.context.collection.objects.link(cam)
cam.location = (target[0] + dist * math.cos(az), target[1] + dist * math.sin(az), cam_p.get('z', 1.0))
aim(cam, target)
scene.camera = cam
scene.render.resolution_x, scene.render.resolution_y = 720, 900
scene.view_settings.view_transform = 'AgX'
scene.view_settings.exposure = p.get('exposure', 1.0)
out_hero = os.path.join(FIX, NAME + '_v3_hero.png')
scene.render.filepath = out_hero
bpy.ops.render.render(write_still=True)
L('RENDERED %s' % out_hero)

with open(os.path.join(FIX, 'fix_v3_actions.json'), 'w') as f:
    json.dump(actions, f, indent=2)
L('RESULT fix_v3 knobs=%d matched=%d' % (len(KNOB_BBOXES), len([a for a in actions if a['matched']])))
