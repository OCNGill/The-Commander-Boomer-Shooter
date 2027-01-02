# swatch_walls.py — DO MATERIAL EDITS REACH THE PACKAGE RENDER AT ALL?
#
# Four ground-swap rounds (fleece/concrete/brick/cobblestone) all rendered
# IDENTICAL off-white streaky ground. Nothing has changed visually in ANY
# round. Decisive question: does ANY material edit reach the packaged render?
# This swatches the WALL materials (M_MAT_wall_1, M_MAT_wall_2 — rendered as
# 'ribbed gray-blue / cream with vertical seams') to cobblestone_diff on
# EVERY TextureSample expression (brute force, unambiguous).
# Read: walls cobblestone = edits reach render (ground surface != M_MAT_road
# lane). Walls unchanged = ALL edits inert (deep cook/shader lane).
# Report -> Docs/generated/swatch_walls.json
import json
import os

import unreal

MAP_PATH = '/Game/Maps/M_Blockout01'
SWATCH_MAT = '/Game/Textures/District/T_dist_cobblestone_02_diff'
WALL_MATS = [
    '/Game/Plymouth/Materials/M_MAT_wall_1',
    '/Game/Plymouth/Materials/M_MAT_wall_2',
]

out = {'steps': [], 'materials': {}}
try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)
    out['steps'].append('map loaded')

    tex = unreal.EditorAssetLibrary.load_asset(SWATCH_MAT)
    out['steps'].append('swatch texture loaded: %r' % (tex is not None,))

    for mat_path in WALL_MATS:
        rec = {'swapped': [], 'errors': []}
        try:
            material = unreal.EditorAssetLibrary.load_asset(mat_path)
            if material is None:
                rec['errors'].append('material not found')
                out['materials'][mat_path] = rec
                continue
            rec['class'] = material.get_class().get_name()
            exprs = unreal.MaterialEditingLibrary.get_material_expressions(material)
            rec['expr_count'] = len(exprs)
            n_samples = 0
            for e in exprs:
                if e is None:
                    continue
                if e.get_class().get_name() == 'MaterialExpressionTextureSample':
                    try:
                        e.set_editor_property('texture', tex)
                        rec['swapped'].append(e.get_name())
                        n_samples += 1
                    except Exception as ex:
                        rec['errors'].append('%s: %s' % (e.get_name(), str(ex)[:80]))
            rec['n_samples'] = n_samples
            saved = unreal.EditorAssetLibrary.save_loaded_asset(material)
            rec['saved'] = saved
            rec['verdict'] = 'SAVED' if saved else 'SAVE_FAILED'
        except Exception as ex:
            rec['errors'].append('%s: %s' % (type(ex).__name__, str(ex)[:120]))
        out['materials'][mat_path] = rec
        out['steps'].append('%s -> %r' % (mat_path, rec.get('verdict')))

    out['status'] = 'OK'
except Exception as e:  # noqa: BLE001
    import traceback
    out['status'] = 'FAIL'
    out['fatal'] = '%s: %s' % (type(e).__name__, e)
    out['trace'] = traceback.format_exc()

path = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Docs',
    'generated', 'swatch_walls.json'))
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1)
unreal.log('[SWATCHWALLS] status=%s %r' % (out.get('status'),
           {k: v.get('verdict') for k, v in out['materials'].items()}))
print('[SWATCHWALLS_DONE]', out.get('status'))
