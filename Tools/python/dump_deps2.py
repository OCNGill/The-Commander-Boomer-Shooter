"""dump_deps2.py — decisive diagnostic round 2.
1. Asset Registry DEPENDENCIES of the three stage-2 materials (do their saved
   refs point at T_dist_* texture assets? empty/stale = swap never persisted).
2. Ground actor MESH names + UV channel counts (Cube_PlyFloor with no/1-degenerate
   UV channel = single-texel flat read, the prime suspect).
3. Existence + sizes of the T_dist_* texture assets themselves.
Writes Docs/generated/mat_deps_dump.json.
"""
import os
import json
import time
import traceback

import unreal

REPO = os.environ.get('UE_REPO', r'C:/Users/steph/boomer_evening/repo').replace('\\', '/')
REPORT = os.path.join(REPO, 'Docs', 'generated', 'mat_deps_dump.json')
MATS = ['/Game/Plymouth/Materials/M_MAT_road',
        '/Game/Plymouth/Materials/M_MAT_wall_concrete',
        '/Game/Plymouth/Materials/M_MAT_wall_0']
TEXDIR = os.path.join(REPO, 'Content', 'Textures', 'District')
GROUND_ACTORS = ['BO_Floor_N', 'BO_Floor_S', 'BO_Floor_E', 'BO_Floor_W',
                 'BO_PitFloor', 'BO_PitRim_W', 'BO_PitRim_N', 'BO_PitRim_S',
                 'BO_PitRim_E1', 'BO_PitRim_E2']
MAP = '/Game/Maps/M_Blockout01'


def L(m):
    unreal.log('[DEPS2] ' + str(m))


report = {'deps': {}, 'textures': {}, 'ground_actors': []}
try:
    # 1. dependencies via Asset Registry
    try:
        ar = unreal.AssetRegistry
        for p in MATS:
            try:
                deps = ar.get_dependencies(unreal.TopLevelAssetPath(*[x for x in p.split('/')][1:][:1] + [p.split('/')[-1]]) if False else None)
            except Exception:
                deps = None
            if deps is None:
                try:
                    deps = ar.get_dependencies(p, include_only_on_disk=True,
                                                recursive_class_filter=None)
                except Exception as e2:
                    try:
                        deps = ar.get_dependencies(p)
                    except Exception as e3:
                        deps = 'ERR %r / %r' % (e2, e3)
            report['deps'][p] = [str(d) for d in deps][:40] if not isinstance(deps, str) else deps
    except Exception as e:
        report['deps_error'] = repr(e)[:300]

    # 2. texture assets on disk
    try:
        for f in sorted(os.listdir(TEXDIR)):
            report['textures'][f] = os.path.getsize(os.path.join(TEXDIR, f))
    except Exception as e:
        report['textures_error'] = repr(e)[:200]

    # 3. ground actors: mesh name + UV channels
    unreal.EditorLevelLibrary.load_level(MAP)
    time.sleep(4.0)
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    by_label = {}
    for a in actors:
        try:
            by_label[a.get_actor_label()] = a
        except Exception:
            pass
    for lab in GROUND_ACTORS:
        a = by_label.get(lab)
        if a is None:
            report['ground_actors'].append({'label': lab, 'found': False})
            continue
        try:
            comp = a.static_mesh_component
            mesh = comp.static_mesh if comp else None
            entry = {'label': lab, 'found': True,
                     'mesh': mesh.get_name() if mesh else None,
                     'mesh_path': mesh.get_path_name() if mesh else None}
            for getter in ('get_num_uv_channels',):
                try:
                    entry['uv_channels'] = getattr(mesh, getter)() if mesh else None
                    break
                except Exception:
                    entry['uv_channels'] = None
            try:
                entry['bounds'] = str(mesh.get_bounds()).__str__()[:120] if mesh else None
            except Exception:
                pass
            report['ground_actors'].append(entry)
        except Exception as e:
            report['ground_actors'].append({'label': lab, 'error': repr(e)[:200]})

    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as f:
        json.dump(report, f, indent=2, default=str)
    L('WROTE %s' % REPORT)
except Exception as e:
    L('FATAL %r' % (e,))
    try:
        with open(REPORT, 'w') as f:
            json.dump(report, f, indent=2, default=str)
    except Exception:
        pass
