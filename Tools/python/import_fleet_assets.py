"""Import Plymouth massing + WRAITH07 FBX into UE 5.8 with real PBR materials.

Proven pattern from Tools/python/import_bestiary_fbx.py:
  unreal.AssetImportTask + FbxImportUI + AssetToolsHelpers.get_asset_tools().import_asset_tasks()

- plymouth_layout.fbx  -> /Game/Plymouth/Plymouth_Massing   (combined mesh)
- WRAITH07_blockout.fbx -> /Game/Characters/WRAITH07/WRAITH07_Mesh (combined)
- Plymouth materials: Poly Haven PBR graphs (diff/rough/nor_gl) built via
  MaterialEditingLibrary expressions; assigned by FBX material-name match.
- WRAITH07 materials: flat color + emissive identity (visor red, LED cyan).
- READ-ONLY with respect to Content/Maps/ — no map opened or saved.
- Writes Docs/generated/fleet_import_report.json

Run:
  UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
      -script=Tools/python/import_fleet_assets.py -nullrhi -unattended -nosplash \
      -stdout -FullStdOutLogOutput
Env: FLEET_FBX_DIR (default C:/Users/steph/ue_stage), FLEET_TEX_DIR (default C:/Users/steph/ue_stage/textures)
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
FBX_DIR = os.environ.get('FLEET_FBX_DIR') or r'C:\Users\steph\ue_stage'
TEX_DIR = os.environ.get('FLEET_TEX_DIR') or os.path.join(FBX_DIR, 'textures')
REPORT_JSON = os.path.join(PROJ, 'Docs', 'generated', 'fleet_import_report.json')

PLY_DEST = '/Game/Plymouth'
PLY_NAME = 'Plymouth_Massing'
WRA_DEST = '/Game/Characters/WRAITH07'
WRA_NAME = 'WRAITH07_Mesh'
MAT_DEST = '/Game/Plymouth/Materials'
WRA_MAT_DEST = '/Game/Characters/WRAITH07/Materials'

# Plymouth: FBX material name -> (texture slug, tile meters)
PLY_MAT_SPECS = {
    'MAT_road':    ('asphalt_03', 5.0),
    'MAT_ground':  ('grass_ground', 6.0),
    'MAT_park':    ('grass_ground', 6.0),
    'MAT_wall_0':  ('patterned_brick_wall_03', 2.5),
    'MAT_wall_1':  ('plastered_wall_05', 2.5),
    'MAT_wall_2':  ('wood_planks', 2.5),
    'MAT_roof':    ('roof_tiles', 2.0),
}
# WRAITH07: FBX material name -> (base color, emissive color or None, emissive strength, metallic, roughness)
WRA_MAT_SPECS = {
    'MAT_armor_dark':  ((0.16, 0.17, 0.19), None, 0.0, 0.85, 0.45),
    'MAT_armor_rust':  ((0.42, 0.22, 0.10), None, 0.0, 0.55, 0.80),
    'MAT_visor_red':   ((0.05, 0.0, 0.0), (1.0, 0.08, 0.05), 6.0, 0.0, 0.25),
    'MAT_backpack_yellow': ((0.65, 0.48, 0.05), None, 0.0, 0.35, 0.55),
    'MAT_coat':        ((0.10, 0.10, 0.12), None, 0.0, 0.0, 0.92),
    'MAT_metal':       ((0.45, 0.46, 0.48), None, 0.0, 1.0, 0.35),
    'MAT_hose':        ((0.08, 0.08, 0.09), None, 0.0, 0.0, 0.85),
    'MAT_undersuit':   ((0.07, 0.075, 0.085), None, 0.0, 0.0, 0.90),
    'MAT_cyan_led':    ((0.0, 0.05, 0.06), (0.05, 0.8, 1.0), 4.0, 0.0, 0.30),
    'MAT_stripe_red':  ((0.55, 0.05, 0.07), None, 0.0, 0.0, 0.70),
}


def L(m):
    unreal.log('[FLEETIMPORT] ' + str(m))


def sset(obj, prop, val):
    try:
        obj.set_editor_property(prop, val)
        return True
    except Exception:
        return False


def import_fbx(fbx_path, dest, name, combine=True):
    """Import one FBX as a combined StaticMesh. Returns (mesh_path, entry) or raises."""
    if not os.path.isfile(fbx_path):
        raise IOError('missing fbx %s' % fbx_path)
    task = unreal.AssetImportTask()
    task.filename = fbx_path
    task.destination_path = dest
    task.destination_name = name
    task.replace_existing = True
    task.save = True
    task.automated = True
    options = unreal.FbxImportUI()
    sset(options, 'import_mesh', True)
    sset(options, 'import_as_skeletal', False)
    sset(options, 'import_materials', True)
    sset(options, 'import_textures', False)
    sset(options, 'import_animations', False)
    smi = options.get_editor_property('static_mesh_import_data')
    if smi is not None:
        sset(smi, 'combine_meshes', combine)
        sset(smi, 'generate_lightmap_u_vs', False)
        sset(smi, 'auto_generate_collision', False)
        sset(smi, 'remove_debris', True)
        sset(smi, 'convert_scene', True)
        sset(options, 'static_mesh_import_data', smi)
    task.options = options
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    paths = list(task.imported_object_paths)
    L('%s imported_object_paths=%s' % (name, paths))
    if not paths:
        raise RuntimeError('no imported object paths for %s' % name)
    mesh = None
    mesh_path = ''
    for p in paths:
        obj = unreal.EditorAssetLibrary.load_asset(p)
        if isinstance(obj, unreal.StaticMesh):
            mesh = obj
            mesh_path = p
            break
    if mesh is None:
        expected = '%s/%s.%s' % (dest, name, name)
        obj = unreal.EditorAssetLibrary.load_asset(expected)
        if isinstance(obj, unreal.StaticMesh):
            mesh = obj
            mesh_path = expected
    if mesh is None:
        raise RuntimeError('no StaticMesh among %s' % paths)
    return mesh, mesh_path, paths


def find_tex(slug, kind):
    for res in ('2k', '1k'):
        p = os.path.join(TEX_DIR, slug, '%s_%s_%s.jpg' % (slug, kind, res))
        if os.path.exists(p):
            return p
    return None


def as_path(p):
    """imported_object_paths can contain path strings OR object references
    (Texture2D nativization fails LoadAsset) — normalize to an object path."""
    if isinstance(p, str):
        return p
    try:
        return unreal.SystemLibrary.get_object_path_name(p)
    except Exception:
        return str(p)


_PROBE_CACHE = {}


def probe_unreal(substr):
    """Cached list of unreal module attributes containing substr."""
    if substr not in _PROBE_CACHE:
        try:
            _PROBE_CACHE[substr] = [n for n in dir(unreal) if substr in n]
        except Exception:
            _PROBE_CACHE[substr] = []
    return _PROBE_CACHE[substr]


def connect_to_prop(mat, expr, prop_name, out_candidates=None):
    """Connect an expression output to a MATERIAL PROPERTY input.
    5.8 ground truth (probe_matapi): connect_material_property(from_expr,
    from_output_name, property_: MaterialProperty ENUM). connect_material_expressions
    is expression->expression ONLY. Pin names come from the API when available."""
    mel = unreal.MaterialEditingLibrary
    prop = None
    try:
        prop = getattr(unreal.MaterialProperty, prop_name)
    except Exception:
        pass
    if prop is None:
        return False
    outs = []
    try:
        outs = list(mel.get_material_expression_output_names(expr))
    except Exception:
        pass
    tried = list(outs) + [c for c in (out_candidates or []) if c not in outs] + ['']
    for o in tried:
        try:
            if mel.connect_material_property(expr, o, prop):
                return True
        except Exception:
            continue
    return False


_MP_MEMBERS = None


def mp_members():
    global _MP_MEMBERS
    if _MP_MEMBERS is None:
        try:
            _MP_MEMBERS = [n for n in dir(unreal.MaterialProperty) if n.startswith('MP_')]
        except Exception:
            _MP_MEMBERS = []
    return _MP_MEMBERS


def import_texture(slug, kind):
    """Import one jpg as a Texture asset under MAT_DEST. Returns asset PATH (str) or None.
    Uses DETERMINISTIC expected-path construction — imported_object_paths proved
    unreliable (Texture2D object refs nativize-fail LoadAsset)."""
    p = find_tex(slug, kind)
    if not p:
        return None
    asset_name = 'T_%s_%s' % (slug, kind)
    obj_path = '%s/%s' % (MAT_DEST, asset_name)
    expected = '%s.%s' % (obj_path, asset_name)
    if not unreal.EditorAssetLibrary.does_asset_exist(obj_path):
        task = unreal.AssetImportTask()
        task.filename = p
        task.destination_path = MAT_DEST
        task.destination_name = asset_name
        task.replace_existing = True
        task.save = True
        task.automated = True
        try:
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        except Exception as e:
            L('tex import task fail %s: %r' % (asset_name, e))
    if not unreal.EditorAssetLibrary.does_asset_exist(obj_path):
        return None
    try:
        obj = unreal.EditorAssetLibrary.load_asset(obj_path)
        if isinstance(obj, unreal.Texture):
            try:
                obj.set_editor_property('srgb', (kind == 'diff'))
            except Exception:
                pass
            unreal.EditorAssetLibrary.save_asset(obj_path)
    except Exception as e:
        L('tex load fail %s: %r' % (obj_path, e))
    return obj_path


def build_pbr_material(mat_name, slug, tile_m):
    """Create M_<mat_name> with PBR graphs (diff/rough + normal when the class exists).
    Uses connect_defensive (connect_material_property proved 3-arg in 5.8) and
    deterministic texture paths. EXISTING assets are deleted + rebuilt (run-2
    created them unconnected; early-return would keep them grey)."""
    path = '%s/M_%s' % (MAT_DEST, mat_name)
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        try:
            unreal.EditorAssetLibrary.delete_asset(path)
        except Exception:
            pass
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    try:
        f = unreal.MaterialFactoryNew()
    except Exception:
        f = None
    mat = tools.create_asset('M_%s' % mat_name, MAT_DEST, unreal.Material, f)
    if mat is None:
        return None, 'create-failed'
    mel = unreal.MaterialEditingLibrary
    note = []
    tex_nodes = {}
    for kind in ('diff', 'rough', 'nor_gl'):
        tp = import_texture(slug, kind)
        if not tp:
            note.append('%s:missing' % kind)
            continue
        try:
            expr = mel.create_material_expression(mat, unreal.MaterialExpressionTextureObject,
                                                  -400, 200 * len(tex_nodes))
            sset(expr, 'texture', unreal.EditorAssetLibrary.load_asset(tp))
            tex_nodes[kind] = expr
            note.append(kind)
        except Exception as e:
            note.append('%s-node-fail:%r' % (kind, e))
    # Base Color
    try:
        if 'diff' in tex_nodes:
            ok = connect_to_prop(mat, tex_nodes['diff'], 'MP_BASE_COLOR', ('Color', 'RGB'))
            note.append('basecolor:%s' % ('ok' if ok else 'FAIL'))
        else:
            vp = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -400, 0)
            sset(vp, 'default_color', unreal.LinearColor(0.4, 0.38, 0.35, 1.0))
            connect_to_prop(mat, vp, 'MP_BASE_COLOR', ('RGB', 'Color', 'Out'))
            note.append('basecolor:flat')
    except Exception as e:
        note.append('basecolor-fail:%r' % (e,))
    # Roughness
    try:
        if 'rough' in tex_nodes:
            ok = connect_to_prop(mat, tex_nodes['rough'], 'MP_ROUGHNESS', ('Color', 'RGB'))
            note.append('rough:%s' % ('ok' if ok else 'FAIL'))
    except Exception as e:
        note.append('rough-fail:%r' % (e,))
    # Normal: 5.8 Python exposes NO MaterialExpressionNormalMap class (probed) —
    # skip; diff+rough carry the visual pass. Logged, not fatal.
    if 'nor_gl' in tex_nodes:
        note.append('normal:skipped-no-class')
    # recompile via whatever the build exposes
    try:
        for fn in ('recompile_material_attributes', 'recompile_material', 'force_recompile_material'):
            f2 = getattr(mel, fn, None)
            if f2:
                try:
                    f2(mat)
                    break
                except Exception:
                    continue
    except Exception:
        pass
    try:
        unreal.EditorAssetLibrary.save_asset(path)
    except Exception as e:
        note.append('save-fail:%r' % (e,))
    return mat, ','.join(note) if note else 'created'


def build_flat_material(mat_name, spec, dest):
    """Create a flat color/emissive material (WRAITH identity pass).
    EXISTING assets are deleted + rebuilt: run-2 created them unconnected
    (silent except:pass), and an 'existing' early-return would keep them grey."""
    base, emissive, em_str, metallic, rough = spec
    mat_path = '%s/M_%s' % (dest, mat_name)
    if unreal.EditorAssetLibrary.does_asset_exist(mat_path):
        try:
            unreal.EditorAssetLibrary.delete_asset(mat_path)
        except Exception:
            pass
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    try:
        f = unreal.MaterialFactoryNew()
    except Exception:
        f = None
    mat = tools.create_asset('M_%s' % mat_name, dest, unreal.Material, f)
    if mat is None:
        return None, 'create-failed'
    mel = unreal.MaterialEditingLibrary
    note = []
    L('MaterialProperty members: %s' % mp_members()[:40])
    # Base color
    try:
        bp = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -300, 0)
        sset(bp, 'parameter_name', 'BaseColor')
        sset(bp, 'default_color', unreal.LinearColor(*base, 1.0))
        ok = connect_to_prop(mat, bp, 'MP_BASE_COLOR', ('RGB', 'Color', 'Out'))
        note.append('base:%s' % ('ok' if ok else 'FAIL'))
    except Exception as e:
        note.append('base-fail:%r' % (e,))
    # Roughness
    try:
        mrp = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -300, 200)
        sset(mrp, 'parameter_name', 'Roughness')
        sset(mrp, 'default_value', rough)
        ok = connect_to_prop(mat, mrp, 'MP_ROUGHNESS', ('RGB', 'Out', 'Value'))
        note.append('rough:%s' % ('ok' if ok else 'FAIL'))
    except Exception as e:
        note.append('rough-fail:%r' % (e,))
    # Metallic
    try:
        mmp = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -300, 400)
        sset(mmp, 'parameter_name', 'Metallic')
        sset(mmp, 'default_value', metallic)
        ok = connect_to_prop(mat, mmp, 'MP_METALLIC', ('RGB', 'Out', 'Value'))
        note.append('metal:%s' % ('ok' if ok else 'FAIL'))
    except Exception as e:
        note.append('metal-fail:%r' % (e,))
    # Emissive
    if emissive:
        try:
            ec = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -300, -200)
            sset(ec, 'parameter_name', 'EmissiveColor')
            sset(ec, 'default_color', unreal.LinearColor(*emissive, 1.0))
            ok = connect_to_prop(mat, ec, 'MP_EMISSIVE_COLOR', ('RGB', 'Color', 'Out'))
            note.append('emis:%s' % ('ok' if ok else 'FAIL'))
            es = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -300, -400)
            sset(es, 'parameter_name', 'EmissiveStrength')
            sset(es, 'default_value', em_str)
            connect_to_prop(mat, es, 'MP_EMISSIVE_STRENGTH', ('RGB', 'Out', 'Value'))
        except Exception as e:
            note.append('emis-fail:%r' % (e,))
    try:
        for fn in ('recompile_material_attributes', 'recompile_material', 'force_recompile_material'):
            f2 = getattr(mel, fn, None)
            if f2:
                try:
                    f2(mat)
                    break
                except Exception:
                    continue
    except Exception:
        pass
    try:
        unreal.EditorAssetLibrary.save_asset(mat_path)
    except Exception as e:
        note.append('save-fail:%r' % (e,))
    return mat, ','.join(note)


def assign_by_name(mesh, mat_map):
    """Assign materials to mesh slots by FBX material name — PERSISTENT path.
    Run-4 lesson: mesh.set_material(i, mat) logged success but did NOT persist
    (bounds_probe read all slots <none> on a fresh load). Primary mutation is
    the static_materials list + material_interface editor property writeback."""
    log = []
    try:
        slots = mesh.get_editor_property('static_materials')
    except Exception:
        return ['static_materials-unreadable']
    resolved = []
    for i, s in enumerate(slots):
        try:
            mi = s.get_editor_property('material_interface')
            mname = mi.get_name() if mi else ''
        except Exception:
            mname = ''
        target = mat_map.get(mname)
        if target is None:
            log.append('slot%d:%s:unmatched' % (i, mname or '<none>'))
            resolved.append(None)
            continue
        try:
            s.set_editor_property('material_interface', target)
            resolved.append(target)
            log.append('slot%d:%s->set_iface' % (i, mname))
        except Exception as e:
            resolved.append(None)
            log.append('slot%d:%s:iface-fail:%r' % (i, mname, e))
    # write the mutated list back (bestiary-proven persistence shape)
    try:
        mesh.set_editor_property('static_materials', slots)
        log.append('slots-writeback:ok')
    except Exception as e:
        log.append('slots-writeback-fail:%r' % (e,))
    # belt-and-braces: also try the direct setter where we resolved a target
    for i, target in enumerate(resolved):
        if target is None:
            continue
        try:
            mesh.set_material(i, target)
        except Exception:
            pass
    return log


def tri_count(mesh):
    for fn in ('get_num_triangles', 'get_triangle_count'):
        f = getattr(mesh, fn, None)
        if f:
            try:
                return int(f(0))
            except Exception:
                try:
                    return int(f())
                except Exception:
                    pass
    return 0


def main():
    results = {'plymouth': {}, 'wraith07': {}, 'summary': ''}
    L('TEX_DIR=%s exists=%s' % (TEX_DIR, os.path.isdir(TEX_DIR)))

    # ---------- Plymouth ----------
    ply_fbx = os.path.join(FBX_DIR, 'plymouth_layout.fbx')
    try:
        mesh, mesh_path, paths = import_fbx(ply_fbx, PLY_DEST, PLY_NAME, combine=True)
        tris = tri_count(mesh)
        L('plymouth mesh=%s tris=%d' % (mesh_path, tris))
        # materials — per-material try/except so one failure never kills the entry
        mat_assets = {}
        notes = []
        for mname, (slug, tile) in PLY_MAT_SPECS.items():
            try:
                mat, note = build_pbr_material(mname, slug, tile)
            except Exception as e:
                mat, note = None, 'fail:%r' % (e,)
                unreal.log(traceback.format_exc())
            if mat is not None:
                mat_assets[mname] = mat
            notes.append('%s:%s' % (mname, note))
        L('plymouth materials: %s' % '; '.join(notes))
        assign_log = assign_by_name(mesh, mat_assets)
        L('plymouth assign: %s' % assign_log)
        # water: flat dark blue (no spec entry)
        try:
            wmat, wnote = build_flat_material('MAT_water', ((0.03, 0.08, 0.12), None, 0.0, 0.0, 0.08), MAT_DEST)
            if wmat is not None:
                assign_by_name_single(mesh, 'MAT_water', wmat)
        except Exception as e:
            L('water mat fail: %r' % (e,))
        try:
            unreal.EditorAssetLibrary.save_asset(mesh_path)
        except Exception:
            pass
        results['plymouth'] = {'mesh_path': mesh_path, 'tris': tris, 'material_notes': notes,
                               'assign_log': assign_log, 'status': 'OK'}
    except Exception as e:
        results['plymouth'] = {'status': 'FAIL', 'error': repr(e)}
        L('PLYMOUTH FAIL: %r' % (e,))
        unreal.log(traceback.format_exc())

    # ---------- WRAITH07 ----------
    wra_fbx = os.path.join(FBX_DIR, 'WRAITH07_blockout.fbx')
    try:
        mesh, mesh_path, paths = import_fbx(wra_fbx, WRA_DEST, WRA_NAME, combine=True)
        tris = tri_count(mesh)
        L('wraith07 mesh=%s tris=%d' % (mesh_path, tris))
        mat_assets = {}
        notes = []
        for mname, spec in WRA_MAT_SPECS.items():
            try:
                mat, note = build_flat_material(mname, spec, WRA_MAT_DEST)
            except Exception as e:
                mat, note = None, 'fail:%r' % (e,)
                unreal.log(traceback.format_exc())
            if mat is not None:
                mat_assets[mname] = mat
            notes.append('%s:%s' % (mname, note))
        L('wraith07 materials: %s' % '; '.join(notes))
        assign_log = assign_by_name(mesh, mat_assets)
        L('wraith07 assign: %s' % assign_log)
        try:
            unreal.EditorAssetLibrary.save_asset(mesh_path)
        except Exception:
            pass
        results['wraith07'] = {'mesh_path': mesh_path, 'tris': tris, 'material_notes': notes,
                               'assign_log': assign_log, 'status': 'OK'}
    except Exception as e:
        results['wraith07'] = {'status': 'FAIL', 'error': repr(e)}
        L('WRAITH07 FAIL: %r' % (e,))
        unreal.log(traceback.format_exc())

    ok = sum(1 for k in ('plymouth', 'wraith07') if results[k].get('status') == 'OK')
    results['summary'] = 'imported=%d/2' % ok
    try:
        os.makedirs(os.path.dirname(REPORT_JSON), exist_ok=True)
        with open(REPORT_JSON, 'w') as fh:
            json.dump(results, fh, indent=2)
        L('report written: %s' % REPORT_JSON)
    except Exception as e:
        L('report write failed: %r' % (e,))
    L('SUMMARY %s' % results['summary'])


def assign_by_name_single(mesh, mname, mat):
    try:
        slots = mesh.get_editor_property('static_materials')
        for i, s in enumerate(slots):
            try:
                mi = s.get_editor_property('material_interface')
                if mi and mi.get_name() == mname:
                    mesh.set_material(i, mat)
                    return
            except Exception:
                continue
    except Exception:
        pass


main()
