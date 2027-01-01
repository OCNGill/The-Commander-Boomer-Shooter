"""dump_mat_graph.py — zero-trust diagnostic: is the stage-2 ground repair actually
wired in the SAVED material asset, and do its texture refs resolve?

Dumps for M_MAT_road (the ground material) + M_MAT_wall_concrete + M_MAT_wall_0:
- every texture sample/object node: name + resolved texture asset path (or DEAD)
- BaseColor / Roughness input connections (what feeds them, node name)
- ground actor slot-0 material names (BO_Floor_N, BO_Floor_S, BO_PitFloor)
Writes Docs/generated/mat_graph_dump.json. Run via UnrealEditor-Cmd -run=pythonscript.
"""
import os
import json
import traceback

import unreal

REPO = os.environ.get('UE_REPO', r'C:/Users/steph/boomer_evening/repo').replace('\\', '/')
REPORT = os.path.join(REPO, 'Docs', 'generated', 'mat_graph_dump.json')
MATS = ['/Game/Plymouth/Materials/M_MAT_road',
        '/Game/Plymouth/Materials/M_MAT_wall_concrete',
        '/Game/Plymouth/Materials/M_MAT_wall_0']
GROUND_ACTORS = ['BO_Floor_N', 'BO_Floor_S', 'BO_PitFloor', 'BO_PitRim_W']
MAP = '/Game/Maps/M_Blockout01'


def L(m):
    unreal.log('[MATGRAPH] ' + str(m))


def dump_mat(path):
    out = {'path': path, 'exists': False, 'textures': [], 'inputs': {}}
    try:
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            out['note'] = 'asset missing'
            return out
        out['exists'] = True
        mat = unreal.EditorAssetLibrary.load_asset(path)
        if mat is None:
            out['note'] = 'load failed'
            return out
        try:
            nodes = mat.get_editor_property('expression_input_group' if False else 'nodes')
        except Exception:
            nodes = None
        # walk all expressions via the material's node list
        try:
            exprs = mat.get_editor_property('expression_collection') if False else None
        except Exception:
            exprs = None
        # portable: use unreal.MaterialEditingLibrary? fall back to graph property
        try:
            graph = mat.get_editor_property('graph')
            nodes = graph.nodes if graph else []
        except Exception:
            nodes = []
        for n in nodes or []:
            try:
                cls = n.get_class().get_name()
            except Exception:
                continue
            if 'TextureSample' in cls or 'TextureObject' in cls:
                entry = {'node': getattr(n, 'name', None) or cls, 'class': cls}
                try:
                    t = n.get_editor_property('texture')
                    entry['texture'] = t.get_path_name() if t else None
                except Exception:
                    entry['texture'] = '<unreadable>'
                out['textures'].append(entry)
        # input connections on the material itself (BaseColor etc. via proxy inputs)
        try:
            mil = unreal.MaterialEditingLibrary
        except Exception:
            mil = None
        out['mil_available'] = mil is not None
        if mil is not None:
            for iname in ('BaseColor', 'Roughness', 'Normal'):
                try:
                    links = mil.get_material_property_connections(mat, iname) if hasattr(mil, 'get_material_property_connections') else None
                except Exception:
                    links = None
                if links is None:
                    # alternate: list connected expressions via proxy
                    try:
                        proxy = mil.get_material_attribute_proxy_inputs(mat) if hasattr(mil, 'get_material_attribute_proxy_inputs') else None
                    except Exception:
                        proxy = None
                    links = None
                out['inputs'][iname] = str(links)[:300] if links is not None else '<no api>'
    except Exception as e:
        out['note'] = 'exception %r' % (e,)
        out['traceback'] = traceback.format_exc()[-800:]
    return out


def dump_actors():
    out = []
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
        import time
        time.sleep(4.0)
        world = unreal.EditorLevelLibrary.get_editor_world()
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
                out.append({'label': lab, 'found': False})
                continue
            try:
                comp = a.static_mesh_component
                n = comp.get_num_materials() if comp else -1
                names = []
                for i in range(n if n and n > 0 else 0):
                    m = comp.get_material(i)
                    names.append(m.get_name() if m else None)
                out.append({'label': lab, 'found': True, 'slots': n, 'materials': names})
            except Exception as e:
                out.append({'label': lab, 'found': True, 'error': repr(e)[:200]})
    except Exception as e:
        out.append({'error': repr(e)[:300]})
    return out


report = {'materials': [], 'ground_actors': []}
try:
    for p in MATS:
        report['materials'].append(dump_mat(p))
    report['ground_actors'] = dump_actors()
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
