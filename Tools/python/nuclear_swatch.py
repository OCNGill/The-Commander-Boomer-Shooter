# nuclear_swatch.py — SWATCH EVERY /Game/ MATERIAL TO COBBLESTONE.
# The ground ignores M_MAT_road's swatch while walls (same material structure)
# show theirs. Decisive question: does the visible ground render ANY /Game/
# material at all? This swatches EVERY Material asset under /Game/ (all
# texture-bearing expressions -> cobblestone_diff), saves, and we cook+bot.
#   ground changes     -> it's a /Game/ material (bisect next)
#   ground unchanged   -> non-/Game/ fallback (WorldGrid/Default) -> the
#                         slab's material is lost in the package -> fix via
#                         runtime SetMaterial in CommanderLevelFixSubsystem.
# RESTORE: git checkout -- Content/ (all uassets tracked).
import json
import os

import unreal

REPORT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Docs',
    'generated', 'nuclear_swatch.json')
SWATCH = '/Game/Textures/District/T_dist_cobblestone_02_diff'

out = {'steps': [], 'swatched': [], 'skipped': [], 'errors': []}
try:
    tex = unreal.EditorAssetLibrary.load_asset(SWATCH)
    out['steps'].append('swatch texture: %r' % (tex is not None,))

    all_assets = unreal.EditorAssetLibrary.list_assets('/Game/', recursive=True,
                                                       include_files=False)
    out['steps'].append('assets under /Game/: %d' % len(all_assets))

    n_mat = 0
    for path in all_assets:
        try:
            asset = unreal.EditorAssetLibrary.does_asset_exist(path)
            if not asset:
                continue
            obj = unreal.EditorAssetLibrary.load_asset(path)
            if obj is None:
                continue
            cls = obj.get_class().get_name()
            if cls != 'Material':
                continue
            n_mat += 1
            # Swatch every texture-bearing expression
            swapped = 0
            try:
                for e in unreal.MaterialEditingLibrary.get_material_expressions(obj):
                    if e is None:
                        continue
                    ecls = e.get_class().get_name()
                    if ecls in ('MaterialExpressionTextureSample',
                                'MaterialExpressionTextureObject'):
                        try:
                            e.set_editor_property('texture', tex)
                            swapped += 1
                        except Exception:
                            pass
            except Exception:
                pass
            try:
                saved = unreal.EditorAssetLibrary.save_loaded_asset(obj)
            except Exception:
                saved = False
            out['swatched'].append({'path': path, 'n': swapped, 'saved': bool(saved)})
        except Exception as e:
            out['errors'].append('%s: %s' % (path, str(e)[:70]))

    out['steps'].append('materials found: %d, swatched: %d, errors: %d'
                        % (n_mat, len(out['swatched']), len(out['errors'])))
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
unreal.log('[NUCLEARSWATCH] status=%s materials=%d' % (out.get('status'), len(out['swatched'])))
print('[NUCLEARSWATCH_DONE]', out.get('status'))
