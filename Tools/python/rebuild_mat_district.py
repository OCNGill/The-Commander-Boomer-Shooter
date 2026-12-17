"""rebuild_mat_district.py — fix the gray district at the ROOT.

Root cause (import_fleet_assets.py:262): M_MAT_* graphs were built with
MaterialExpressionTextureObject (an object-reference node — NO color output),
so connect_material_property(..., MP_BASE_COLOR) failed silently, BaseColor
was left unconnected, and the shader FAILED TO COMPILE AT COOK
("Default Material will be used in game") -> flat gray floors/walls in every
package since the plan era. The connection API (connect_material_property +
MaterialProperty.MP_BASE_COLOR) is correct 5.8 — it was fed the wrong node.

Fix: in-place rebuild of all 7 M_MAT_* with MaterialExpressionTextureSample
(diffuse -> MP_BASE_COLOR 'RGB', roughness -> MP_ROUGHNESS 'RGB'). In-place
keeps every dup reference valid (same asset path). Normal skipped (5.8 Python
exposes no MaterialExpressionNormalMap — documented; diff+rough carry the
look). Unconnected TextureObject remnants are harmless (compiler ignores
unused nodes).

Tiling note: the plane/cube UVs are 0-1 across the whole mesh, so each
texture tiles ONCE (asphalt across 40m = fine grain, reads fine; brick across
walls = large-scale pattern). Phase 2 = UV-tile graph if Ebert flags scale.

Run: UnrealEditor-Cmd -run=pythonscript -script=rebuild_mat_district.py
"""
import unreal, os, json, traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'mat_district_rebuild_report.json')
MAT_DEST = '/Game/Plymouth/Materials'

# material name -> texture slug (full PBR trios on disk: diff/rough/nor_gl)
SPECS = {
    'M_MAT_road':   'asphalt_03',
    'M_MAT_wall_0': 'patterned_brick_wall_03',
    'M_MAT_wall_1': 'plastered_wall_05',
    'M_MAT_wall_2': 'wood_planks',
    'M_MAT_ground': 'grass_ground',
    'M_MAT_park':   'grass_ground',
    'M_MAT_roof':   'roof_tiles',
}

def L(m):
    unreal.log('[MATREBUILD] ' + str(m))

def sset(obj, prop, val):
    try:
        obj.set_editor_property(prop, val)
        return True
    except Exception:
        return False

def load_tex(slug, kind):
    p = '%s/T_%s_%s' % (MAT_DEST, slug, kind)
    if not unreal.EditorAssetLibrary.does_asset_exist(p):
        return None
    return unreal.EditorAssetLibrary.load_asset(p)

def connect_prop(mat, expr, prop_name, outs_try):
    mel = unreal.MaterialEditingLibrary
    prop = None
    try:
        prop = getattr(unreal.MaterialProperty, prop_name)
    except Exception:
        pass
    if prop is None:
        return False, 'no-prop'
    outs = []
    try:
        outs = list(mel.get_material_expression_output_names(expr))
    except Exception:
        pass
    for o in list(outs) + [c for c in outs_try if c not in outs]:
        try:
            if mel.connect_material_property(expr, o, prop):
                return True, o
        except Exception:
            continue
    return False, 'connect-failed(outs=%s)' % (outs,)

def recompile(mat):
    mel = unreal.MaterialEditingLibrary
    for fn in ('recompile_material_attributes', 'recompile_material',
               'force_recompile_material'):
        f = getattr(mel, fn, None)
        if f:
            try:
                f(mat)
                return fn
            except Exception:
                continue
    return 'none'

report = {'materials': {}, 'summary': ''}
ok_count = 0
for mat_name, slug in SPECS.items():
    path = '%s/%s' % (MAT_DEST, mat_name)
    row = {'slug': slug}
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        row['status'] = 'missing'
        report['materials'][mat_name] = row
        continue
    mat = unreal.EditorAssetLibrary.load_asset(path)
    if mat is None:
        row['status'] = 'load-fail'
        report['materials'][mat_name] = row
        continue
    mel = unreal.MaterialEditingLibrary
    notes = []
    # diffuse -> BaseColor
    dtex = load_tex(slug, 'diff')
    if dtex is None:
        row['status'] = 'diff-missing'
        report['materials'][mat_name] = row
        continue
    try:
        dnode = mel.create_material_expression(mat,
                    unreal.MaterialExpressionTextureSample, -600, 0)
        sset(dnode, 'texture', dtex)
        ok, how = connect_prop(mat, dnode, 'MP_BASE_COLOR', ('RGB', 'Color', 'Out'))
        notes.append('diff:%s(%s)' % ('ok' if ok else 'FAIL', how))
        row['diff'] = 'ok' if ok else 'FAIL'
    except Exception as e:
        notes.append('diff-node-fail:%r' % (e,))
        row['diff'] = 'node-fail'
    # roughness -> Roughness
    rtex = load_tex(slug, 'rough')
    if rtex is not None:
        try:
            rnode = mel.create_material_expression(mat,
                        unreal.MaterialExpressionTextureSample, -600, 300)
            sset(rnode, 'texture', rtex)
            ok, how = connect_prop(mat, rnode, 'MP_ROUGHNESS', ('RGB', 'R', 'Color'))
            notes.append('rough:%s(%s)' % ('ok' if ok else 'FAIL', how))
            row['rough'] = 'ok' if ok else 'FAIL'
        except Exception as e:
            notes.append('rough-node-fail:%r' % (e,))
            row['rough'] = 'node-fail'
    else:
        row['rough'] = 'missing'
    # normal: skipped (no class in 5.8 python)
    row['normal'] = 'skipped-no-class'
    # recompile + save
    row['recompile'] = recompile(mat)
    try:
        unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
        row['saved'] = True
    except Exception as e:
        row['saved'] = 'fail:%r' % (e,)
    row['notes'] = ';'.join(notes)
    row['status'] = 'OK' if (row.get('diff') == 'ok') else 'PARTIAL'
    if row['status'] == 'OK':
        ok_count += 1
    report['materials'][mat_name] = row
    L('%s: %s' % (mat_name, row['status']))

report['summary'] = 'rebuilt %d/%d' % (ok_count, len(SPECS))
L('SUMMARY %s' % report['summary'])
with open(REPORT, 'w') as f:
    json.dump(report, f, indent=2)
L('report: %s' % REPORT)
L('MATREBUILD_DONE %s' % report['summary'])