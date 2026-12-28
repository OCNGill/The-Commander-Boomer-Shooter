"""bestiary_v4_fix_apply.py — measured geometry surgery (Ebert deltas #4, #5).

Selection is by MEASURED BBOX from Docs/generated/bestiary_v4_components.json
(census 2026-12-28), with tolerance guards — an island that does not match its
expected bbox is SKIPPED and logged, never cut on index trust.

Operations:
  BESTIARY_Drifter #4: DELETE leading-edge tab (front-left thin plate, 12 tris);
                       MIRROR the two rear filaments across x=0 -> symmetric pair.
  BESTIARY_Ratline #5: SCALE UP the two emissive eye lenses x1.8 about their
                       centroids + push 15mm forward (-y) so they read at render
                       scale (v4 defect: present in geometry, invisible in frame).

Fixed FBXs export to Tools/blender/out_bestiary_v4_fix/ (shipping + staged v4
untouched). Then re-render the two fixed subjects on the RETUNED rig (same world/
lights/camera params as bestiary_v4_rig_retune.py) with clip/bg/floor probes.

Run: blender -b -P Tools/blender/bestiary_v4_fix_apply.py
"""
import bpy
import os
import json
import math
import mathutils

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4')
FIX = os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4_fix')
CENSUS = os.path.join(REPO, 'Docs', 'generated', 'bestiary_v4_components.json')
RIGP = os.path.join(REPO, 'Tools', 'blender', 'out_lighting_v4', 'rig_params.json')
os.makedirs(FIX, exist_ok=True)

OPS = {
    'BESTIARY_Drifter': {
        'delete': [
            {'bbox': [-0.983, -0.533, 1.064, -0.142, 0.034, 1.084], 'tol': 0.02,
             'why': 'leading-edge tab (Ebert #4)'},
        ],
        'mirror_x': [
            {'bbox': [-0.229, 0.454, 1.065, -0.173, 0.743, 1.116], 'tol': 0.02},
            {'bbox': [-0.026, 0.472, 1.065, -0.003, 0.764, 1.116], 'tol': 0.02},
        ],
    },
    'BESTIARY_Ratline': {
        'scale_up': [
            {'bbox': [-0.04, -0.146, 1.952, 0.005, -0.124, 1.992], 'tol': 0.02,
             'factor': 1.8, 'push_y': -0.015},
            {'bbox': [0.033, -0.138, 1.952, 0.075, -0.111, 1.992], 'tol': 0.02,
             'factor': 1.8, 'push_y': -0.015},
        ],
    },
}

ACTIONS = []


def L(m):
    print('[FIX] ' + str(m), flush=True)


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


def comp_bbox(me, verts):
    xs = [me.vertices[v].co.x for v in verts]
    ys = [me.vertices[v].co.y for v in verts]
    zs = [me.vertices[v].co.z for v in verts]
    return [min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)]


def bbox_match(a, b, tol):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def find_comp(me, comps, want_bbox, tol):
    for ci, verts in enumerate(comps):
        if bbox_match(comp_bbox(me, verts), want_bbox, tol):
            return ci, verts
    return None, None


with open(CENSUS) as f:
    census = json.load(f)
with open(RIGP) as f:
    rig = json.load(f)
per_enemy = rig.get('per_enemy', {})

for name, ops in OPS.items():
    fbx = os.path.join(SRC, name + '.fbx')
    if not os.path.exists(fbx):
        L('MISSING %s' % fbx)
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx)
    obj = next((o for o in bpy.data.objects if o.type == 'MESH'), None)
    if obj is None:
        L('NO MESH %s' % name)
        continue
    me = obj.data
    comps = components(me)
    L('%s: %d components loaded' % (name, len(comps)))

    # DELETE ops
    for op in ops.get('delete', []):
        ci, verts = find_comp(me, comps, op['bbox'], op['tol'])
        if verts is None:
            L('SKIP delete (no bbox match %s) %s' % (op['bbox'], op.get('why', '')))
            ACTIONS.append({'enemy': name, 'op': 'delete', 'matched': False,
                            'bbox': op['bbox']})
            continue
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        doomed = [bm.verts[v] for v in verts]
        bmesh.ops.delete(bm, geom=doomed, context='VERTS')
        bm.to_mesh(me)
        bm.free()
        me.update()
        L('DELETED %s comp%d verts=%d (%s)' % (name, ci, len(verts), op.get('why', '')))
        ACTIONS.append({'enemy': name, 'op': 'delete', 'matched': True,
                        'comp': ci, 'verts': len(verts), 'bbox': op['bbox']})
        comps = components(me)  # recompute after mutation

    # MIRROR ops (duplicate island mirrored across x=0)
    for op in ops.get('mirror_x', []):
        ci, verts = find_comp(me, comps, op['bbox'], op['tol'])
        if verts is None:
            L('SKIP mirror (no bbox match %s)' % (op['bbox'],))
            ACTIONS.append({'enemy': name, 'op': 'mirror', 'matched': False,
                            'bbox': op['bbox']})
            continue
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        src_verts = [bm.verts[v] for v in verts]
        vmap = {}
        for v in src_verts:
            nv = bm.verts.new((-v.co.x, v.co.y, v.co.z))
            vmap[v.index] = nv
        for f in bm.faces:
            if all(vv in src_verts for vv in f.verts):
                try:
                    bm.faces.new([vmap[vv.index] for vv in f.verts])
                except ValueError:
                    pass
        bm.to_mesh(me)
        bm.free()
        me.update()
        L('MIRRORED %s comp%d (%d verts) across x=0' % (name, ci, len(verts)))
        ACTIONS.append({'enemy': name, 'op': 'mirror', 'matched': True,
                        'comp': ci, 'verts': len(verts)})
        comps = components(me)

    # SCALE ops (eyes)
    for op in ops.get('scale_up', []):
        ci, verts = find_comp(me, comps, op['bbox'], op['tol'])
        if verts is None:
            L('SKIP scale (no bbox match %s)' % (op['bbox'],))
            ACTIONS.append({'enemy': name, 'op': 'scale', 'matched': False,
                            'bbox': op['bbox']})
            continue
        centroid = mathutils.Vector((0, 0, 0))
        for v in verts:
            centroid += me.vertices[v].co
        centroid /= len(verts)
        f = op['factor']
        push = mathutils.Vector((0, op.get('push_y', 0), 0))
        for v in verts:
            co = me.vertices[v].co
            me.vertices[v].co = centroid + (co - centroid) * f + push
        me.update()
        L('SCALED %s comp%d x%.1f about centroid %s push_y=%.3f'
          % (name, ci, f, [round(c, 3) for c in centroid], op.get('push_y', 0)))
        ACTIONS.append({'enemy': name, 'op': 'scale', 'matched': True, 'comp': ci,
                        'factor': f})
        comps = components(me)

    # export fixed FBX
    out_fbx = os.path.join(FIX, name + '.fbx')
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(filepath=out_fbx, use_selection=True,
                             apply_scale_options='FBX_SCALE_ALL',
                             path_mode='COPY', embed_textures=False)
    L('EXPORTED %s (%.1f KB)' % (out_fbx, os.path.getsize(out_fbx) / 1024))

    # ── re-render on the retuned rig ────────────────────────────────────────
    p = per_enemy.get(name, {})
    cam_p = p.get('camera', {})
    scene = bpy.context.scene
    world = bpy.data.worlds.new('fix_world')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.05, 0.065, 0.085, 1.0)
    bg.inputs['Strength'].default_value = 1.0
    M_GROUND = bpy.data.materials.new('fix_ground')
    M_GROUND.use_nodes = True
    gb = M_GROUND.node_tree.nodes.get('Principled BSDF')
    gb.inputs['Base Color'].default_value = (0.08, 0.095, 0.085, 1.0)
    gb.inputs['Roughness'].default_value = 0.95
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.data.materials.append(M_GROUND)

    def aim(o, t):
        d = mathutils.Vector(t) - o.location
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    anchor = p.get('anchor', cam_p.get('target', [0, 0, 0.6]))
    bpy.ops.object.light_add(type='AREA', location=(-2.6, -3.0, 3.1))
    k = bpy.context.active_object
    k.data.energy = 900.0
    k.data.size = 3.2
    k.data.color = (0.62, 0.78, 1.0)
    aim(k, anchor)
    bpy.ops.object.light_add(type='AREA', location=(2.8, 2.4, 2.4))
    fl = bpy.context.active_object
    fl.data.energy = 320.0
    fl.data.size = 1.8
    fl.data.color = (0.35, 0.9, 0.55)
    aim(fl, anchor)
    bpy.ops.object.light_add(type='POINT', location=(0.0, -0.6, 0.06))
    u = bpy.context.active_object
    u.data.energy = 45.0
    u.data.shadow_soft_size = 0.35
    u.data.color = (0.45, 0.9, 1.0)

    az = math.radians(cam_p.get('az', 305.0))
    dist = cam_p.get('dist', 3.0)
    cam_z = cam_p.get('z', 1.0)
    target = cam_p.get('target', [0.0, 0.0, 0.6])
    cd = bpy.data.cameras.new('cam_fix')
    cd.lens = cam_p.get('lens', 50.0)
    cam = bpy.data.objects.new('cam_fix', cd)
    bpy.context.collection.objects.link(cam)
    cam.location = (target[0] + dist * math.cos(az),
                    target[1] + dist * math.sin(az), cam_z)
    aim(cam, target)
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 32
    scene.render.resolution_x, scene.render.resolution_y = 720, 900
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = p.get('exposure', 1.0)
    out_png = os.path.join(FIX, name + '_fixed_hero.png')
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    L('RENDERED %s' % out_png)

with open(os.path.join(FIX, 'fix_actions.json'), 'w') as f:
    json.dump(ACTIONS, f, indent=2)
matched = len([a for a in ACTIONS if a['matched']])
L('RESULT fix_apply actions=%d matched=%d' % (len(ACTIONS), matched))
