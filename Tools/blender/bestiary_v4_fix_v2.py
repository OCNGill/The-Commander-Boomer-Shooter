"""bestiary_v4_fix_v2.py — surgery v2, EXPLICIT bbox-keyed operations.

v1 lesson: hue/position filter guessing picked wrong islands. v2 selects by the
exact bboxes measured in the island-map keys (cross-checked against the census
material semantics): Ratline lenses = ACCENT_EMISSIVE census comps 3/4 = islandmap
comp68/70 (identical bboxes); Drifter tab = comp16 (magenta, 8v, front leading
edge); filaments = comp10/11 (the only two 12v rear strips).

Operations (from the ORIGINAL out_bestiary_v4 FBX -> out_bestiary_v4_fix/):
  BESTIARY_Drifter:
    - DELETE comp16 magenta leading-edge tab (vision-named, matches v4 defect).
    - MOVE comp11 (inner rear filament) +0.2155 x -> mirrors comp10's position
      => symmetric trailing pair (one per side; design intent per build report).
    - comp12 (green leading-edge plate) LEFT ALONE — v1 deleted it; island-map
      vision did not flag it; it is leading-edge structure, keep the design.
  BESTIARY_Ratline:
    - EYES comp68/comp70 (ACCENT_EMISSIVE lenses, islandmap-confirmed on the
      crown strip): scale 2.0x about centroid, then delta outward/forward/down
      so they sit at the snout-crest junction proud of the thin snout shell
      (comp64 is a 20-vert shell; head mass comp63 starts at y=-0.124, lenses
      move to y~-0.19 => forward of the head mass, protruding laterally).
  BESTIARY_Harrower: DEFERRED — 80-island mesh, FBX-vs-render spatial mapping
    unreliable (ground-plane occlusion); fragment removal rides generator
    recovery. Documented in the re-score verdict.

DRY_RUN env (default '1') prints matches only; DRY_RUN=0 applies+exports+renders.
Run: DRY_RUN=0 blender -b -P Tools/blender/bestiary_v4_fix_v2.py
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
DRY = os.environ.get('DRY_RUN', '1') != '0'
os.makedirs(FIX, exist_ok=True)

TOL = 0.006  # bbox match tolerance (islandmap keys rounded to 3dp)

# ops: list of (bbox, op_dict). bbox = [xmin,ymin,zmin,xmax,ymax,zmax]
PLANS = {
    'BESTIARY_Drifter': [
        ([-0.043, -0.624, 1.086, 0.074, -0.592, 1.11],
         {'type': 'delete', 'why': 'magenta leading-edge tab (comp16, vision-named)'}),
        ([-0.026, 0.472, 1.065, -0.003, 0.764, 1.116],
         {'type': 'move', 'delta': (0.2155, 0, 0),
          'why': 'inner filament comp11 -> mirror of comp10 (symmetric pair)'}),
    ],
    'BESTIARY_Ratline': [
        ([-0.04, -0.146, 1.952, 0.005, -0.124, 1.992],
         {'type': 'move_scale', 'scale': 2.0, 'delta': (-0.02, -0.05, -0.03),
          'why': 'left eye lens comp68: 2.0x, outward/forward/down to snout-crest junction'}),
        ([0.033, -0.138, 1.952, 0.075, -0.111, 1.992],
         {'type': 'move_scale', 'scale': 2.0, 'delta': (0.02, -0.05, -0.03),
          'why': 'right eye lens comp70: 2.0x, outward/forward/down to snout-crest junction'}),
    ],
}


def L(m):
    print('[FIX2] ' + str(m), flush=True)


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


def centroid(me, verts):
    c = mathutils.Vector((0, 0, 0))
    for v in verts:
        c += me.vertices[v].co
    return c / len(verts)


def find_verts(me, comps, bbox):
    for verts in comps:
        mb = comp_bbox(me, verts)
        if all(abs(a - b) <= TOL for a, b in zip(mb, bbox)):
            return verts
    return None


def apply_op(me, comps, verts, op):
    import bmesh
    if op['type'] == 'delete':
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[v] for v in verts], context='VERTS')
        bm.to_mesh(me)
        bm.free()
        me.update()
    elif op['type'] == 'move':
        d = mathutils.Vector(op['delta'])
        for v in verts:
            me.vertices[v].co += d
        me.update()
    elif op['type'] == 'move_scale':
        c = centroid(me, verts)
        f = op.get('scale', 1.0)
        d = mathutils.Vector(op['delta'])
        for v in verts:
            co = me.vertices[v].co
            me.vertices[v].co = c + (co - c) * f + d
        me.update()


def render_hero(name):
    with open(RIGP) as f:
        rig = json.load(f)
    p = rig.get('per_enemy', {}).get(name, {})
    cam_p = p.get('camera', {})
    scene = bpy.context.scene
    world = bpy.data.worlds.new('w2')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.05, 0.065, 0.085, 1.0)
    bg.inputs['Strength'].default_value = 1.0
    MG = bpy.data.materials.new('g2')
    MG.use_nodes = True
    MG.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (0.08, 0.095, 0.085, 1.0)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(MG)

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
    cd = bpy.data.cameras.new('c2')
    cd.lens = cam_p.get('lens', 50.0)
    cam = bpy.data.objects.new('c2', cd)
    bpy.context.collection.objects.link(cam)
    cam.location = (target[0] + dist * math.cos(az), target[1] + dist * math.sin(az), cam_p.get('z', 1.0))
    aim(cam, target)
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 32
    scene.render.resolution_x, scene.render.resolution_y = 720, 900
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = p.get('exposure', 1.0)
    out_png = os.path.join(FIX, name + '_v2_hero.png')
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    L('RENDERED %s' % out_png)


ACTIONS = []
for name, ops in PLANS.items():
    fbx = os.path.join(SRC, name + '.fbx')
    if not os.path.exists(fbx):
        L('MISSING %s' % fbx)
        continue
    if DRY:
        L('DRY %s: %d op(s) queued (bbox-match at apply time)' % (name, len(ops)))
        for bbox, op in ops:
            L('   %s bbox=%s' % (op['type'], bbox))
        continue

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx)
    obj = next(o for o in bpy.data.objects if o.type == 'MESH')
    me = obj.data
    comps = components(me)
    L('%s: %d components' % (name, len(comps)))

    for bbox, op in ops:
        verts = find_verts(me, comps, bbox)
        if verts is None:
            L('NO BBOX MATCH %s %s' % (name, op['why']))
            ACTIONS.append({'enemy': name, 'matched': False, 'why': op['why'], 'bbox': bbox})
            continue
        apply_op(me, comps, verts, op)
        comps = components(me)
        nb = comp_bbox(me, verts) if op['type'] != 'delete' else None
        L('APPLIED %s %s on bbox=%s verts=%d' % (name, op['type'], bbox, len(verts)))
        ACTIONS.append({'enemy': name, 'matched': True, 'op': op['type'],
                        'why': op['why'], 'bbox': bbox, 'verts': len(verts),
                        'new_bbox': nb})

    out_fbx = os.path.join(FIX, name + '_v2.fbx')
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(filepath=out_fbx, use_selection=True,
                             apply_scale_options='FBX_SCALE_ALL',
                             path_mode='COPY', embed_textures=False)
    L('EXPORTED %s (%.1f KB)' % (out_fbx, os.path.getsize(out_fbx) / 1024))
    render_hero(name)

with open(os.path.join(FIX, 'fix_v2_actions.json'), 'w') as f:
    json.dump({'dry_run': DRY, 'actions': ACTIONS}, f, indent=2)
L('RESULT fix_v2 dry=%s actions=%d matched=%d' %
  (DRY, len(ACTIONS), len([a for a in ACTIONS if a.get('matched')])))
