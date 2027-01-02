# swatch_all.py — SWATCH EVERY TEXTURE-BEARING EXPRESSION.
# Two mistakes uncovered: (1) the perimeter walls render M_MAT_wall_concrete
# (NOT wall_1/2 which I swatched before); (2) M_MAT_road carries BOTH
# TextureSamples (swatched->cobblestone) AND TextureObjects (T_asphalt_03,
# untouched) — if BaseColor is fed by a TextureObject, the sample swatch was
# invisible. This swatches EVERY expression with a texture property (samples
# + objects) on M_MAT_road AND M_MAT_wall_concrete to cobblestone_diff.
# Walls cobble = edits reach render + wall_concrete was the real wall mat.
# Ground cobble = BaseColor <- TextureObject path. Neither = deeper lane.
# Report -> Docs/generated/swatch_all.json
import json
import os

import unreal

MAP_PATH = '/Game/Maps/M_Blockout01'
SWATCH = '/Game/Textures/District/T_dist_cobblestone_02_diff'
MATS = [
    '/Game/Plymouth/Materials/M_MAT_road',
    '/Game/Plymouth/Materials/M_MAT_wall_concrete',
]

out = {'steps': [], 'materials': {}}
try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)
    out['steps'].append('map loaded')

    tex = unreal.EditorAssetLibrary.load_asset(SWATCH)
    out['steps'].append('swatch texture: %r' % (tex is not None,))

    for mat_path in MATS:
        rec = {'swapped': [], 'errors': []}
        try:
            material = unreal.EditorAssetLibrary.load_asset(mat_path)
            if material is None:
                rec['errors'].append('not found')
                out['materials'][mat_path] = rec
                continue
            for e in unreal.MaterialEditingLibrary.get_material_expressions(material):
                if e is None:
                    continue
                cls = e.get_class().get_name()
                name = e.get_name()
                if cls in ('MaterialExpressionTextureSample', 'MaterialExpressionTextureObject'):
                    try:
                        e.set_editor_property('texture', tex)
                        rec['swapped'].append('%s(%s)' % (name, cls.replace('MaterialExpression', '')))
                    except Exception as ex:
                        rec['errors'].append('%s: %s' % (name, str(ex)[:70]))
            saved = unreal.EditorAssetLibrary.save_loaded_asset(material)
            rec['saved'] = saved
            rec['verdict'] = 'SAVED' if saved else 'SAVE_FAILED'
        except Exception as ex:
            rec['errors'].append('%s: %s' % (type(ex).__name__, str(ex)[:100]))
        out['materials'][mat_path] = rec
        out['steps'].append('%s: %r swapped, saved=%r' % (
            mat_path.split('/')[-1], len(rec['swapped']), rec.get('saved')))

    out['status'] = 'OK'
except Exception as e:  # noqa: BLE001
    import traceback
    out['status'] = 'FAIL'
    out['fatal'] = '%s: %s' % (type(e).__name__, e)
    out['trace'] = traceback.format_exc()

path = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Docs',
    'generated', 'swatch_all.json'))
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1)
unreal.log('[SWATCHALL] status=%s %r' % (out.get('status'),
           {k: v.get('verdict') for k, v in out['materials'].items()}))
print('[SWATCHALL_DONE]', out.get('status'))
