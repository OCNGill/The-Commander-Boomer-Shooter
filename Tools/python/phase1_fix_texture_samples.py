"""phase1_fix_texture_samples.py — repair the Phase-1 material graphs (crash fix).

ROOT CAUSE (packaged bot round 2026-12-28, render-thread crash + 45x 'Loading a
material resource None with an invalid ShaderMap'): phase1_district_materials.py
built every district material with MaterialExpressionTextureObject — which outputs
a TEXTURE REFERENCE, not color data. Connecting it to Base Color / Roughness makes
the HLSL cross-compiler fail with 'Cannot force a cast between non-numeric types';
cook fell back to Default Material ('Failed to compile Material for platform
PCD3D_SM5/SM6'), and the packaged renderer crashed shading those slots.

FIX: for each of the 14 existing M_MAT_* Phase-1 materials, delete every
TextureObject expression and rebuild with MaterialExpressionTextureSample
(RGB -> Base Color, RGB -> Roughness), reusing the already-imported T_<slug>_*
texture assets. In-place graph surgery — actor references survive (same asset
paths). Materials whose texture kind is missing keep the flat VectorParameter
fallback (same as Phase-1 did).

READ of the old report is NOT trusted; the script probes the disk for each
T_<slug>_<kind> asset and logs what it finds.

Run:
  UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
    -script=Tools/python/phase1_fix_texture_samples.py -nullrhi -unattended \
    -nosplash -NoSound -stdout -FullStdOutLogOutput
"""
import os
import json
import unreal

PROJ = unreal.SystemLibrary.get_project_directory()
MAT_DEST = '/Game/Plymouth/Materials'
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'phase1_fix_report.json')

# same specs as phase1 (urban_street_02 was HDRI-only; its mat was deleted — skip)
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
    unreal.log('[PHASE1FIX] ' + str(m))


def sset(obj, prop, val):
    try:
        obj.set_editor_property(prop, val)
        return True
    except Exception:
        return False


def tex_asset(slug, kind):
    p = '%s/T_%s_%s' % (MAT_DEST, slug, kind)
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        return p
    return None


def rebuild(mat_name, slug):
    path = '%s/M_%s' % (MAT_DEST, mat_name)
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        return {'mat': mat_name, 'status': 'missing', 'path': path}
    mat = unreal.EditorAssetLibrary.load_asset(path)
    if mat is None:
        return {'mat': mat_name, 'status': 'load-fail', 'path': path}
    mel = unreal.MaterialEditingLibrary
    result = {'mat': mat_name, 'slug': slug, 'removed': 0, 'added': [], 'status': 'ok'}

    # 1. delete every TextureObject expression (the bug)
    try:
        exprs = list(mel.get_material_expressions(mat))
    except Exception as e:
        result['status'] = 'expressions-fail:%r' % (e,)
        return result
    for e in exprs:
        if isinstance(e, unreal.MaterialExpressionTextureObject):
            try:
                mel.delete_material_expression(mat, e)
                result['removed'] += 1
            except Exception as ex:
                L('delete fail %s: %r' % (e, ex))

    # 2. rebuild Base Color
    diff_path = tex_asset(slug, 'diff')
    if diff_path:
        try:
            s = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -400, 200)
            sset(s, 'texture', unreal.EditorAssetLibrary.load_asset(diff_path))
            ok = mel.connect_material_property(s, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR)
            result['added'].append('diff-sample:%s' % ('ok' if ok else 'connect-fail'))
        except Exception as e:
            result['added'].append('diff-fail:%r' % (e,))
    else:
        try:
            vp = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -400, 0)
            sset(vp, 'default_color', unreal.LinearColor(0.4, 0.38, 0.35, 1.0))
            mel.connect_material_property(vp, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR)
            result['added'].append('diff:flat-fallback')
        except Exception as e:
            result['added'].append('diff-flat-fail:%r' % (e,))

    # 3. rebuild Roughness
    rough_path = tex_asset(slug, 'rough')
    if rough_path:
        try:
            s = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -400, 400)
            sset(s, 'texture', unreal.EditorAssetLibrary.load_asset(rough_path))
            # linear sampler for the grayscale roughness map
            sset(s, 'sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR)
            ok = mel.connect_material_property(s, 'R', unreal.MaterialProperty.MP_ROUGHNESS)
            if not ok:
                ok = mel.connect_material_property(s, 'RGB', unreal.MaterialProperty.MP_ROUGHNESS)
            result['added'].append('rough-sample:%s' % ('ok' if ok else 'connect-fail'))
        except Exception as e:
            result['added'].append('rough-fail:%r' % (e,))
    else:
        result['added'].append('rough:missing')

    # 4. recompile + save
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
    except Exception as e:
        result['status'] = 'save-fail:%r' % (e,)
    L('%s: removed=%d added=%s status=%s' % (mat_name, result['removed'], result['added'], result['status']))
    return result


out = {'results': [], 'summary': ''}
try:
    for mat_name, slug in SPECS.items():
        out['results'].append(rebuild(mat_name, slug))
    ok = len([r for r in out['results'] if r.get('status') == 'ok'])
    out['summary'] = 'phase1 fix: %d/%d materials rebuilt with TextureSample' % (ok, len(SPECS))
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
