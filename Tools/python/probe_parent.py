"""probe_parent.py — how does the PROVEN XCOM parent wire its material properties?
Ground truth for MIC parameter overrides: which expression feeds Base Color, and
what parameter names the base graph actually exposes."""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'parent_probe_report.json')
mel = unreal.MaterialEditingLibrary

MIC_PATH = '/Game/Enemies/BESTIARY/XCOM_Armor_Plate.XCOM_Armor_Plate'
out = {}


def L(m):
    unreal.log('[PARENT] ' + str(m))
    out.setdefault('log', []).append(str(m))


def prop_node(mat, prop_name):
    """Return description of the expression feeding a material property."""
    try:
        prop = getattr(unreal.MaterialProperty, prop_name)
    except Exception:
        return {'err': 'no prop ' + prop_name}
    try:
        node = mel.get_material_property_input_node(mat, prop)
    except Exception as e:
        return {'err': repr(e)}
    if node is None:
        return {'node': None}
    entry = {'class': str(node.get_class().get_name())}
    # what feeds the node?
    try:
        inputs = mel.get_inputs_for_material_expression(node)
        entry['inputs'] = [str(i.get_class().get_name()) if i else None for i in inputs]
    except Exception:
        pass
    # parameter name if it's a parameter node
    for p in ('parameter_name',):
        try:
            entry[p] = str(node.get_editor_property(p))
        except Exception:
            pass
    return entry


try:
    mic = unreal.EditorAssetLibrary.load_asset(MIC_PATH)
    out['mic_class'] = str(mic.get_class().get_name()) if mic else None
    # find the base/parent material
    parent = None
    try:
        parent = mic.get_editor_property('parent') if hasattr(mic, 'get_editor_property') else None
    except Exception:
        pass
    if parent is None:
        # MIC parent property name may differ; scan editor properties
        try:
            for n in dir(mic):
                if 'parent' in n.lower():
                    L('mic attr: %s' % n)
        except Exception:
            pass
    base = parent if parent is not None else mic
    out['base_class'] = str(base.get_class().get_name()) if base else None
    L('base = %s' % (base.get_full_name() if base else None))

    # expressions in the base graph
    try:
        exprs = mel.get_material_expressions(base)
        out['expr_count'] = len(exprs)
        out['expr_types'] = [str(e.get_class().get_name()) for e in exprs][:40]
        L('expressions: %s' % out['expr_types'][:20])
    except Exception as e:
        out['expr_err'] = repr(e)

    # which expression feeds which property
    for prop in ('MP_BASE_COLOR', 'MP_ROUGHNESS', 'MP_METALLIC', 'MP_SPECULAR',
                 'MP_EMISSIVE_COLOR', 'MP_NORMAL', 'MP_OPACITY'):
        out[prop] = prop_node(base, prop)
        L('%s -> %s' % (prop, json.dumps(out[prop])[:200]))

    # parameters the base exposes
    try:
        out['base_vec_params'] = [str(x) for x in mel.get_vector_parameter_names(base)]
        out['base_tex_params'] = [str(x) for x in mel.get_texture_parameter_names(base)]
        L('base vec params: %s' % out['base_vec_params'])
        L('base tex params: %s' % out['base_tex_params'])
    except Exception as e:
        out['params_err'] = repr(e)
except Exception as e:
    out['fatal'] = repr(e)
    L(traceback.format_exc())

with open(REPORT, 'w') as fh:
    json.dump(out, fh, indent=2, default=str)
L('WROTE %s' % REPORT)
