"""bestiary_v4_components_inspect.py — READ-ONLY island census of the v4 kit FBXs.

Geometry surgery (Ebert deltas #3 Harrower fragments, #4 Drifter tab+filament,
#5 Ratline eyes) needs a measured island table first — never cut what you have
not seen. Loads each v4 FBX, decomposes every mesh into connected components
(vertex adjacency), and prints/logs: component index, vert/tri counts, bbox,
material slots. No export, no modification.

Run: blender -b -P Tools/blender/bestiary_v4_components_inspect.py
"""
import bpy
import os
import json
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4')
OUT = os.path.join(REPO, 'Docs', 'generated', 'bestiary_v4_components.json')

ENEMIES = ['BESTIARY_Graytide', 'BESTIARY_Ratline', 'BESTIARY_Drifter',
           'BESTIARY_Bulwark', 'BESTIARY_Harrower']


def L(m):
    print('[COMP] ' + str(m), flush=True)


def components(me):
    """Connected components via vertex adjacency (union-find over edges)."""
    n = len(me.vertices)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for e in me.edges:
        union(e.vertices[0], e.vertices[1])
    groups = {}
    for v in range(n):
        groups.setdefault(find(v), []).append(v)
    return list(groups.values())


report = {}
for name in ENEMIES:
    fbx = os.path.join(SRC, name + '.fbx')
    if not os.path.exists(fbx):
        L('MISSING %s' % fbx)
        continue
    # fresh scene per enemy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    entries = []
    for o in meshes:
        me = o.data
        mats = [s.material.name if s.material else '<none>' for s in o.material_slots]
        comps = components(me)
        # map each component to tris via loop vertices
        tri_counts = {ci: 0 for ci in range(len(comps))}
        comp_of_vert = {}
        for ci, verts in enumerate(comps):
            for v in verts:
                comp_of_vert[v] = ci
        for poly in me.polygons:
            ci = comp_of_vert.get(poly.vertices[0], -1)
            if ci >= 0:
                tri_counts[ci] += len(poly.vertices) - 2
        for ci, verts in enumerate(sorted(comps, key=len, reverse=True)):
            xs = [me.vertices[v].co.x for v in verts]
            ys = [me.vertices[v].co.y for v in verts]
            zs = [me.vertices[v].co.z for v in verts]
            # materials on this component's faces
            cmats = set()
            for poly in me.polygons:
                if poly.vertices[0] in set(verts[:50]):
                    cmats.add(mats[poly.material_index] if poly.material_index < len(mats) else '?')
            entries.append({
                'mesh': o.name,
                'comp': ci,
                'verts': len(verts),
                'tris': tri_counts.get(ci, 0),
                'bbox': [round(min(xs), 3), round(min(ys), 3), round(min(zs), 3),
                         round(max(xs), 3), round(max(ys), 3), round(max(zs), 3)],
                'mats_sample': sorted(cmats)[:4],
            })
    entries.sort(key=lambda e: -e['tris'])
    report[name] = entries
    L('%s: %d mesh(es), %d components' % (name, len(meshes), len(entries)))
    for e in entries[:14]:
        L('  %s comp%-3d verts=%-5d tris=%-5d bbox=%s mats=%s'
          % (e['mesh'][:22], e['comp'], e['verts'], e['tris'], e['bbox'], e['mats_sample']))
    if len(entries) > 14:
        L('  ... %d more components (see JSON)' % (len(entries) - 14))

with open(OUT, 'w') as f:
    json.dump(report, f, indent=1)
L('RESULT components written %s' % OUT)
