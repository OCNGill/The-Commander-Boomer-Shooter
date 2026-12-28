"""phase1_fix_roughness.py — add the roughness TextureSample connections (follow-up).

The main fix pass rebuilt Base Color (14/14 ok) but the roughness step died on a
bad enum reference (MaterialSamplerType.SAMPLERTYPE_LINEAR does not exist in 5.8
Python; the AttributeError fired before the sample was created). This pass adds
the roughness sample with the DEFAULT sampler and the standard RGB->scalar cast
(R -> MP_ROUGHNESS, fallback RGB -> MP_ROUGHNESS). No sampler_type manipulation.

Run: UnrealEditor-Cmd.exe ... -run=pythonscript -script=Tools/python/phase1_fix_roughness.py -nullrhi ...
"""
import os
import json
import unreal

PROJ = unreal.SystemLibrary.get_project_directory()
MAT_DEST = '/Game/Plymouth/Materials'
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'phase1_roughness_fix_report.json')

SPECS = {
    'MAT_street_asphalt': 'asphalt_03',
    'MAT_street_cobble': 'cobblestone_02',
    'MAT_street_concrete': 'concrete',
    'MAT_building_brick': 'patterned_brick_wall_03',
    'MAT_building_plaster': 'plastered_wall_05',
    'MAT_building_wood': 'wood_planks',
    'MAT_roof_tiles': 'roof_tiles',
    'MAT_ground_sand': 'sand_03',
    'MAT_ground_gravel': 'gravel',
    'MAT_ground_dirt': 'dirt',
    'MAT_ground_grass': 'grass_ground',
    'MAT_metal_rusty': 'rusty_metal',
    'MAT_metal_plate': 'metal_plate',
    'MAT_seawall_mossy': 'mossy_stone_wall',
}


def L(m):
    unreal.log('[ROUGHFIX] ' + str(m))


def sset(obj, prop, val):
    try:
        obj.set_editor_property(prop, val)
        return True
    except Exception:
        return False


out = {'results': [], 'summary': ''}
try:
    mel = unreal.MaterialEditingLibrary
    for mat_name, slug in SPECS.items():
        path = '%s/M_%s' % (MAT_DEST, mat_name)
        rough_path = '%s/T_%s_rough' % (MAT_DEST, slug)
        rec = {'mat': mat_name}
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            rec['status'] = 'mat-missing'
            out['results'].append(rec)
            continue
        if not unreal.EditorAssetLibrary.does_asset_exist(rough_path):
            rec['status'] = 'rough-tex-missing'
            out['results'].append(rec)
            L('%s: rough texture missing' % mat_name)
            continue
        mat = unreal.EditorAssetLibrary.load_asset(path)
        try:
            s = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -400, 600)
            sset(s, 'texture', unreal.EditorAssetLibrary.load_asset(rough_path))
            ok = False
            for out_name in ('R', 'RGB'):
                try:
                    if mel.connect_material_property(s, out_name, unreal.MaterialProperty.MP_ROUGHNESS):
                        rec['connected_via'] = out_name
                        ok = True
                        break
                except Exception:
                    continue
            # recompile + SAVE (in-memory graph edits are lost at commandlet exit otherwise)
            for fn in ('recompile_material_attributes', 'recompile_material', 'force_recompile_material'):
                f2 = getattr(mel, fn, None)
                if f2:
                    try:
                        f2(mat)
                        break
                    except Exception:
                        continue
            try:
                unreal.EditorAssetLibrary.save_asset(path)
                rec['saved'] = True
            except Exception as se:
                rec['save_fail'] = repr(se)
            rec['status'] = 'ok' if ok else 'connect-fail'
        except Exception as e:
            rec['status'] = 'fail:%r' % (e,)
        out['results'].append(rec)
        L('%s: %s' % (mat_name, rec))
    ok = len([r for r in out['results'] if r.get('status') == 'ok'])
    out['summary'] = 'roughness fix: %d/%d connected' % (ok, len(SPECS))
    L('RESULT ' + out['summary'])
except Exception as e:
    out['error'] = repr(e)
    L('FATAL %r' % e)

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as f:
        json.dump(out, f, indent=1)
    L('report %s' % REPORT)
except Exception as e:
    L('report fail %r' % e)
