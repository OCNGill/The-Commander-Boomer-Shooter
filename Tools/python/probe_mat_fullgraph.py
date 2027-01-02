# probe_mat_fullgraph.py — THE definitive graph truth for M_MAT_road.
#
# Fleece-dry after a clean cook means the rendered ground is NOT sampling the
# graph we edit. This probe answers, with zero inference:
#   (1) what expression feeds each material PROPERTY (BaseColor, Roughness,
#       Normal, EmissiveColor, ...) via MaterialEditingLibrary property-input
#       lookup — i.e. is BaseColor fed by a TextureSample (our wired lane) or
#       a TextureObject (the untouched lane)?
#   (2) the FULL edge list: every expression and the source expressions feeding
#       its inputs.
#   (3) every TextureObject's texture asset + whether its UV input is connected.
#   (4) the COMPLETE actor list (all 73, no band filter) with full material
#       paths — to catch any ground-like surface outside the probed band.
# Read-only. Report -> Docs/generated/probe_mat_fullgraph.json
import json
import os

import unreal

REPORT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Docs',
    'generated', 'probe_mat_fullgraph.json')
MAT_PATH = '/Game/Plymouth/Materials/M_MAT_road'

out = {'steps': []}
try:
    mel = unreal.MaterialEditingLibrary
    mat = unreal.EditorAssetLibrary.load_asset(MAT_PATH)
    if mat is None:
        # fallback: TObjectIterator (proven lane)
        for c in unreal.TObjectIterator(unreal.Material):
            if c.get_path_name().startswith(MAT_PATH):
                mat = c
                break
    out['mat'] = mat.get_path_name() if mat else None

    # --- (1) property feeds ---
    props = {}
    mp = getattr(unreal, 'MaterialProperty', None)
    if mp is None:
        out['prop_enum'] = 'MISSING'
    else:
        entries = [e for e in dir(mp) if not e.startswith('_')]
        out['prop_enum_entries'] = entries
        for ename in entries:
            try:
                prop = getattr(mp, ename)
            except Exception:
                continue
            try:
                node = mel.get_material_property_input_node(mat, prop)
                if node is not None:
                    props[ename] = {
                        'node': node.get_name(),
                        'class': node.get_class().get_name(),
                        'path': node.get_path_name(),
                    }
                else:
                    props[ename] = None
            except Exception as e:
                props[ename] = 'ERR %s' % str(e)[:120]
    out['property_feeds'] = props

    # --- (2)+(3) full edge list + texture object UV status ---
    exprs = mel.get_material_expressions(mat)
    edges = []
    texobjs = []
    for e in exprs:
        rec = {'name': e.get_name(), 'class': e.get_class().get_name()}
        try:
            srcs = mel.get_inputs_for_material_expression(mat, e)
            rec['inputs_from'] = [s.get_name() for s in srcs] if srcs else []
        except Exception as ex:
            rec['inputs_err'] = str(ex)[:100]
        if rec['class'] == 'MaterialExpressionTextureObject':
            try:
                t = e.get_editor_property('texture')
                rec['texture'] = t.get_path_name() if t else None
            except Exception as ex:
                rec['texture_err'] = str(ex)[:100]
            # UV input connection?
            try:
                uv_srcs = mel.get_inputs_for_material_expression(mat, e)
                rec['uv_connected'] = bool(uv_srcs)
            except Exception:
                rec['uv_connected'] = 'ERR'
            texobjs.append(rec)
        edges.append(rec)
    out['edges'] = edges
    out['texture_objects'] = texobjs

    # --- (4) COMPLETE actor list, no band filter ---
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
unreal.log('[PROBEGRAPH] status=%s props=%d edges=%d actors=%d report=%s'
           % (out.get('status'), len(out.get('property_feeds') or {}),
              len(out.get('edges') or []), out.get('actor_total', -1), path))
print('[PROBEGRAPH_DONE]', out.get('status'))
