# probe_mat_edges.py — SAFE graph facts only (no MaterialEditor property lookups:
# get_material_property_input_node ACCESS_VIOLATES headless under -nullrhi).
#   (1) COMPLETE actor list (all 73, no band filter) + full material paths.
#   (2) Edge list: every expression in M_MAT_road + the expressions feeding its
#       inputs (mel.get_inputs_for_material_expression — proven safe).
#   (3) TextureObject texture assets + their input connections.
#   (4) Sample texture assets (which T_* each sample carries).
# Read-only. Report -> Docs/generated/probe_mat_edges.json
import json
import os

import unreal

REPORT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Docs',
    'generated', 'probe_mat_edges.json')
MAT_PATH = '/Game/Plymouth/Materials/M_MAT_road'

out = {'steps': []}
try:
    mel = unreal.MaterialEditingLibrary
    mat = unreal.EditorAssetLibrary.load_asset(MAT_PATH)
    if mat is None:
        for c in unreal.TObjectIterator(unreal.Material):
            if c.get_path_name().startswith(MAT_PATH):
                mat = c
                break
    out['mat'] = mat.get_path_name() if mat else None

    exprs = mel.get_material_expressions(mat)
    edges = []
    for e in exprs:
        rec = {'name': e.get_name(), 'class': e.get_class().get_name()}
        try:
            srcs = mel.get_inputs_for_material_expression(mat, e)
            # FExpressionInputIterator yields nullptr for UNCONNECTED inputs —
            # filter them (the None crash that masked the real edges, round-045).
            rec['inputs_from'] = [s.get_name() for s in (srcs or []) if s is not None]
            rec['null_inputs'] = sum(1 for s in (srcs or []) if s is None)
        except Exception as ex:
            rec['inputs_err'] = str(ex)[:100]
        cls = rec['class']
        if cls in ('MaterialExpressionTextureObject', 'MaterialExpressionTextureSample'):
            try:
                t = e.get_editor_property('texture')
                rec['texture'] = t.get_path_name() if t else None
            except Exception as ex:
                rec['texture_err'] = str(ex)[:80]
        edges.append(rec)
    out['edges'] = edges

    # COMPLETE actor list, no filter
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Maps/M_Blockout01')
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = eas.get_all_level_actors()
    full = []
    for a in actors:
        if a is None:
            continue
        rec = {'name': a.get_actor_label() or a.get_name(),
               'class': a.get_class().get_name()}
        try:
            loc = a.get_actor_location()
            rec['loc'] = [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)]
        except Exception:
            rec['loc'] = None
        comp = None
        try:
            fn = getattr(a, 'get_component_by_class', None)
            if callable(fn):
                comp = fn(unreal.StaticMeshComponent)
        except Exception:
            comp = None
        if comp is None:
            comp = getattr(a, 'static_mesh_component', None)
        mats = []
        if comp is not None:
            try:
                n = comp.get_num_materials()
            except Exception:
                n = 4
            for i in range(int(n)):
                try:
                    m = comp.get_material(i)
                    if m is None:
                        break
                    try:
                        mats.append(m.get_path_name())
                    except Exception:
                        mats.append(m.get_name())
                except Exception:
                    break
        rec['mats'] = mats
        full.append(rec)
    out['all_actors'] = full
    out['actor_total'] = len(full)

    out['status'] = 'OK'
except Exception as e:  # noqa: BLE001
    import traceback
    out['status'] = 'FAIL'
    out['fatal'] = '%s: %s' % (type(e).__name__, e)
    out['trace'] = traceback.format_exc()

path = os.path.normpath(REPORT)
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1)
unreal.log('[PROBEEDGES] status=%s edges=%d actors=%d report=%s'
           % (out.get('status'), len(out.get('edges') or []),
              out.get('actor_total', -1), path))
print('[PROBEEDGES_DONE]', out.get('status'))
