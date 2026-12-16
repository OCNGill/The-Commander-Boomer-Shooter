"""probe_matfix.py — why do Python-built materials fail cook compile, and what
parameters do the PROVEN bestiary materials expose (for MIC tint fallback)?"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'matfix_probe_report.json')

PROVEN = [
    '/Game/Enemies/BESTIARY/XCOM_Armor_Plate.XCOM_Armor_Plate',
    '/Game/Enemies/BESTIARY/XCOM_Armor_Accent.XCOM_Armor_Accent',
    '/Game/Enemies/BESTIARY/M_XCOM_Chitin.M_XCOM_Chitin',
    '/Game/Enemies/BESTIARY/XCOM_Chryssalid_ACCENT_EMISSIVE.XCOM_Chryssalid_ACCENT_EMISSIVE',
    '/Game/Enemies/BESTIARY/XCOM_Chitin_Dark.XCOM_Chitin_Dark',
]
MINE = '/Game/Characters/WRAITH07/Materials/M_MAT_armor_dark.M_MAT_armor_dark'

out = {'proven': {}, 'mine': {}}
mel = unreal.MaterialEditingLibrary


def params_of(path):
    try:
        mat = unreal.EditorAssetLibrary.load_asset(path)
    except Exception as e:
        return {'load_err': repr(e)}
    if mat is None:
        return {'load': 'NONE'}
    entry = {'class': mat.get_class().get_name()}
    for kind, fn in (('tex', 'get_texture_parameter_names'),
                     ('vec', 'get_vector_parameter_names'),
                     ('scalar', 'get_scalar_parameter_names'),
                     ('static_switch', 'get_static_switch_parameter_names')):
        try:
            f = getattr(mel, fn)
            entry[kind + '_params'] = [str(x) for x in f(mat)]
        except Exception as e:
            entry[kind + '_err'] = repr(e)
    # is it a Material or MIC?
    entry['is_mic'] = isinstance(mat, unreal.MaterialInstanceConstant)
    try:
        entry['usage'] = str(mat.get_editor_property('usage'))
    except Exception:
        pass
    return entry


for p in PROVEN:
    name = p.split('.')[0].split('/')[-1]
    out['proven'][name] = params_of(p)
    unreal.log('[MATFIX] proven %s: %s' % (name, json.dumps(out['proven'][name])[:300]))

# my material: expressions + verbose recompile
try:
    mat = unreal.EditorAssetLibrary.load_asset(MINE)
    if mat is None:
        out['mine'] = {'load': 'NONE'}
    else:
        exprs = mel.get_material_expressions(mat)
        out['mine'] = {
            'class': mat.get_class().get_name(),
            'expr_count': len(exprs),
            'expr_types': [str(e.get_class().get_name()) for e in exprs],
            'tex_params': [str(x) for x in mel.get_texture_parameter_names(mat)],
            'vec_params': [str(x) for x in mel.get_vector_parameter_names(mat)],
        }
        unreal.log('[MATFIX] mine exprs: %s' % json.dumps(out['mine'])[:400])
        # verbose recompile — errors land in the commandlet log (LogMaterial)
        try:
            res = mel.recompile_material(mat)
            out['mine']['recompile_result'] = [str(r) for r in res][:10]
            unreal.log('[MATFIX] recompile result: %s' % out['mine']['recompile_result'])
        except Exception as e:
            out['mine']['recompile_err'] = repr(e)
            unreal.log('[MATFIX] recompile err: %r' % (e,))
except Exception as e:
    out['mine'] = {'error': repr(e)}
    unreal.log(traceback.format_exc())

with open(REPORT, 'w') as fh:
    json.dump(out, fh, indent=2)
unreal.log('[MATFIX] WROTE %s' % REPORT)
