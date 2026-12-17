"""tile_materials_district.py — UV-tile the district textures so they READ.

Round-038 verdict: walls render brick (stretched — horizontal bands), floor
reads flat (asphalt stretched 40m = sub-pixel grain). The materials COMPILE
and SAMPLE now (TextureSample fix worked); the problem is UV scale — one
texture tile per mesh. Fix: a fresh TextureCoordinate -> Multiply(tileN) ->
TextureSample.UVs chain per map, with NEW diff+rough sample nodes fed by the
tiled UVs, reconnected to MP_BASE_COLOR / MP_ROUGHNESS (the new connect
replaces the old direct one; the old sample nodes go orphaned = harmless).

Pin names are DISCOVERED/attempted at runtime with candidate lists — a failed
connection is skipped, never fatal (materials keep their current state = no
regression).

Tile counts (first pass; Ebert judges):
  road 16, wall_0 brick 10, wall_1 plaster 8, wall_2 wood 10,
  ground/park grass 16, roof 12.

Run: UnrealEditor-Cmd -run=pythonscript -script=tile_materials_district.py
"""
import unreal, os, json, traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'mat_tile_report.json')
MAT_DEST = '/Game/Plymouth/Materials'

# material -> (texture slug, tile count)
SPECS = {
    'M_MAT_road':   ('asphalt_03', 16),
    'M_MAT_wall_0': ('patterned_brick_wall_03', 10),
    'M_MAT_wall_1': ('plastered_wall_05', 8),
    'M_MAT_wall_2': ('wood_planks', 10),
    'M_MAT_ground': ('grass_ground', 16),
    'M_MAT_park':   ('grass_ground', 16),
    'M_MAT_roof':   ('roof_tiles', 12),
}

def L(m):
    unreal.log('[TILE] ' + str(m))

def sset(obj, prop, val):
    try:
        obj.set_editor_property(prop, val)
        return True
    except Exception:
        return False

def out_names(mel, expr):
    try:
        return list(mel.get_material_expression_output_names(expr))
    except Exception:
        return []

def conn(mel, src, src_out_cands, tgt, tgt_in_cands):
    sn = out_names(mel, src)
    order = [c for c in src_out_cands if c in sn] + [c for c in src_out_cands if c not in sn] + sn
    for so in order:
        for ti in tgt_in_cands:
            try:
                if mel.connect_material_expressions(src, so, tgt, ti):
                    return '%s->%s' % (so, ti)
            except Exception:
                continue
    return None

def load_tex(slug, kind):
    p = '%s/T_%s_%s' % (MAT_DEST, slug, kind)
    if not unreal.EditorAssetLibrary.does_asset_exist(p):
        return None
    return unreal.EditorAssetLibrary.load_asset(p)

def connect_prop(mel, expr, prop_name, outs_try):
    prop = None
    try:
        prop = getattr(unreal.MaterialProperty, prop_name)
    except Exception:
        pass
    if prop is None:
        return False, 'no-prop'
    sn = out_names(mel, expr)
    for o in [c for c in outs_try if c in sn] + [c for c in outs_try if c not in sn] + sn:
        try:
            if mel.connect_material_property(expr, o, prop):
                return True, o
        except Exception:
            continue
    return False, 'fail'

report = {'materials': {}, 'summary': ''}
ok = 0
for mat_name, (slug, tile_n) in SPECS.items():
    path = '%s/%s' % (MAT_DEST, mat_name)
    row = {'slug': slug, 'tile_n': tile_n}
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
    links = []
    try:
        # UV-tile chain
        tc = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -1400, 0)
        mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -1200, 0)
        const = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -1200, 220)
        sset(const, 'r', float(tile_n))
        sset(const, 'vector', unreal.LinearColor(tile_n, tile_n, tile_n, 1.0))
        links.append('tc->mul:%s' % conn(mel, tc, ['Out', 'TexCoord'], mul, ['A', 'InputA']))
        links.append('const->mul:%s' % conn(mel, const, ['Out', 'Result'], mul, ['B', 'InputB']))
        # fresh diff sample on tiled UVs -> BaseColor
        dtex = load_tex(slug, 'diff')
        if dtex is not None:
            ds = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -1000, 0)
            sset(ds, 'texture', dtex)
            links.append('mul->dsUV:%s' % conn(mel, mul, ['Out', 'Result'], ds, ['UVs', 'UV', 'Coordinates']))
            bok, bout = connect_prop(mel, ds, 'MP_BASE_COLOR', ('RGB', 'Color', 'Out'))
            links.append('ds->basecolor:%s(%s)' % (bok, bout))
        # fresh rough sample on tiled UVs -> Roughness
        rtex = load_tex(slug, 'rough')
        if rtex is not None:
            rs = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -1000, 320)
            sset(rs, 'texture', rtex)
            links.append('mul->rsUV:%s' % conn(mel, mul, ['Out', 'Result'], rs, ['UVs', 'UV', 'Coordinates']))
            rok, rout = connect_prop(mel, rs, 'MP_ROUGHNESS', ('RGB', 'R', 'Color'))
            links.append('rs->roughness:%s(%s)' % (rok, rout))
    except Exception as e:
        row['build-fail'] = repr(e)
    try:
        mel.recompile_material(mat)
    except Exception:
        try:
            mel.recompile_material_attributes(mat)
        except Exception:
            pass
    try:
        unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
        row['saved'] = True
    except Exception as e:
        row['saved'] = 'fail:%r' % (e,)
    row['links'] = links
    tiled_ok = any('ds->basecolor:True' in str(l) for l in links)
    row['status'] = 'OK' if tiled_ok else 'PARTIAL'
    if row['status'] == 'OK':
        ok += 1
    report['materials'][mat_name] = row
    L('%s: %s | %s' % (mat_name, row['status'], ' ; '.join(str(x) for x in links)))

report['summary'] = 'tiled %d/%d' % (ok, len(SPECS))
L('SUMMARY %s' % report['summary'])
with open(REPORT, 'w') as f:
    json.dump(report, f, indent=2)
L('TILE_DONE %s' % report['summary'])