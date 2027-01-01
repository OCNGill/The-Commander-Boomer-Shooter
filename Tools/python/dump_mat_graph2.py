"""dump_mat_graph2.py — graph truth via the PROVEN headless API (mel.get_material_expressions,
the same call stage2_fixup2.py used successfully). For M_MAT_road + M_MAT_wall_concrete +
M_MAT_wall_0: every expression (name/class/constant), every TextureSample (texture ref +
UV-input source node), every input connection state. Writes Docs/generated/mat_graph_dump2.json.
"""
import os
import json
import time
import traceback

import unreal

REPO = os.environ.get('UE_REPO', r'C:/Users/steph/boomer_evening/repo').replace('\\', '/')
REPORT = os.path.join(REPO, 'Docs', 'generated', 'mat_graph_dump2.json')
MATS = ['/Game/Plymouth/Materials/M_MAT_road',
        '/Game/Plymouth/Materials/M_MAT_wall_concrete',
        '/Game/Plymouth/Materials/M_MAT_wall_0']
MAP = '/Game/Maps/M_Blockout01'
GROUND_ACTORS = ['BO_Floor_N', 'BO_PitFloor']


def L(m):
    unreal.log('[MATGRAPH2] ' + str(m))


def expr_scan(mat, out):
    mel = unreal.MaterialEditingLibrary
    exprs = mel.get_material_expressions(mat)
    exprs = list(exprs)
    out['expr_count'] = len(exprs)
    out['expressions'] = []
    tex_samples = []
    for e in exprs:
        try:
            cls = e.get_class().get_name()
        except Exception:
            cls = '?'
        entry = {'name': None, 'class': cls}
        try:
            entry['name'] = e.get_name()
        except Exception:
            pass
        # scalar constant if present
        for prop in ('constant', 'constant_b'):
            try:
                v = e.get_editor_property(prop)
                if isinstance(v, (int, float)):
                    entry[prop] = v
            except Exception:
                pass
        if 'TextureSample' in cls or 'TextureObject' in cls:
            try:
                t = e.get_editor_property('texture')
                entry['texture'] = t.get_name() if t else None
                entry['texture_path'] = t.get_path_name() if t else None
            except Exception:
                entry['texture'] = '<unreadable>'
            # UV input connection state
            try:
                inputs = mel.get_inputs_for_material_expression(e)
                conns = []
                for i in inputs:
                    iname = str(i.get_name()) if hasattr(i, 'get_name') else str(i)
                    try:
                        src = mel.get_input_node_output_name_for_material_expression(e, i)
                    except Exception:
                        src = 'n/a'
                    conns.append('%s<-%s' % (iname, src))
                entry['input_connections'] = conns
            except Exception as ex:
                entry['input_connections'] = 'ERR %r' % (ex,)
            tex_samples.append(entry)
        out['expressions'].append(entry)
    out['texture_samples'] = tex_samples


report = {'materials': {}}
try:
    for p in MATS:
        rec = {'path': p, 'exists': False}
        try:
            if unreal.EditorAssetLibrary.does_asset_exist(p):
                rec['exists'] = True
                mat = unreal.EditorAssetLibrary.load_asset(p)
                if mat is not None:
                    expr_scan(mat, rec)
        except Exception as e:
            rec['error'] = repr(e)[:300]
            rec['traceback'] = traceback.format_exc()[-600:]
        report['materials'][p] = rec
        L('scanned %s exprs=%s samples=%s' % (p, rec.get('expr_count'),
                                              len(rec.get('texture_samples', []))))

    # ground actor mesh sanity (current state)
    unreal.EditorLevelLibrary.load_level(MAP)
    time.sleep(4.0)
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    ga = []
    for a in actors:
        try:
            lab = a.get_actor_label()
        except Exception:
            continue
        if lab in GROUND_ACTORS:
            try:
                comp = a.static_mesh_component
                m = comp.static_mesh if comp else None
                ga.append({'label': lab, 'mesh': m.get_name() if m else None,
                           'scale': str(a.get_actor_scale3d())[:80]})
            except Exception as e:
                ga.append({'label': lab, 'error': repr(e)[:150]})
    report['ground_actors'] = ga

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
