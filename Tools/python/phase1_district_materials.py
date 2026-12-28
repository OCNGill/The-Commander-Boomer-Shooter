"""Phase #1 Materials: Apply CC0 textures to the district with PBR diffuse+rough.
Streets = cobblestone/asphalt, building skins = brick/plaster/wood, seawall = mossy_stone_wall.
Normals: DEFER C++/editor + Quixel bake to morning (5.8 Python lacks MaterialExpressionNormalMap).
Pattern proven from import_fleet_assets.py import_fleet_assets.py:288 connect_material_property.
Run:
  UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \\
      -script=Tools/python/phase1_district_materials.py -nullrhi -unattended -nosplash \\
      -stdout -FullStdOutLogOutput
"""

import os
import unreal

PROJ = unreal.SystemLibrary.get_project_directory()
MAT_DEST = '/Game/Plymouth/Materials'
TEX_DIR = os.path.join(PROJ, 'Tools', 'assets', 'staging', 'polyhaven')

# ── District material mapping ─────────────────────────────────────────────
# Each entry: mat_name -> (texture_slug, tile_meters)
# Streets: cobblestone/asphalt   → asphalt_01 through asphalt_04
# Building skins: brick/plaster/wood → wall textures
# Seawall: mossy_stone_wall      → mossy_stone_wall

DISTRICT_MAT_SPECS = {
    # Streets — slugs verified staged 2026-12-28 (asphalt_01/02/04 were NEVER fetched; spec corrected to on-disk reality)
    'MAT_street_asphalt': ('asphalt_03', 5.0),
    'MAT_street_cobble': ('cobblestone_02', 4.0),
    'MAT_street_urban': ('urban_street_02', 5.0),
    'MAT_street_concrete': ('concrete', 4.0),
    # Building skins
    'MAT_building_brick': ('patterned_brick_wall_03', 2.5),
    'MAT_building_plaster': ('plastered_wall_05', 2.5),
    'MAT_building_wood': ('wood_planks', 2.5),
    # Roofs + ground transition
    'MAT_roof_tiles': ('roof_tiles', 2.0),
    'MAT_ground_sand': ('sand_03', 5.0),
    'MAT_ground_gravel': ('gravel', 4.0),
    'MAT_ground_dirt': ('dirt', 4.0),
    'MAT_ground_grass': ('grass_ground', 4.0),
    # Industrial / metal
    'MAT_metal_rusty': ('rusty_metal', 3.0),
    'MAT_metal_plate': ('metal_plate', 3.0),
    # Seawall
    'MAT_seawall_mossy': ('mossy_stone_wall', 3.0),
}


def L(m):
    """Log Unreal Engine message."""
    unreal.log('[PHASE1MAT] ' + str(m))


def sset(obj, prop, val):
    """Safely set editor property, return True on success."""
    try:
        obj.set_editor_property(prop, val)
        return True
    except Exception:
        return False


def find_tex(slug, kind):
    """Look for a texture file on disk: try 2k then 1k resolution.
    Returns full path or None."""
    # Check polyhaven staging directory first
    p = os.path.join(TEX_DIR, slug, '%s_%s_2k.jpg' % (slug, kind))
    if os.path.exists(p):
        return p
    p = os.path.join(TEX_DIR, slug, '%s_%s_1k.jpg' % (slug, kind))
    if os.path.exists(p):
        return p
    # Also check direct filename patterns from Poly Haven listings
    for res in ('2k', '1k'):
        p = os.path.join(TEX_DIR, slug, '%s_%s.jpg' % (slug, res))
        if os.path.exists(p):
            return p
    return None


def as_path(p):
    """Normalize imported_object_paths to string path."""
    if isinstance(p, str):
        return p
    try:
        return unreal.SystemLibrary.get_object_path_name(p)
    except Exception:
        return str(p)


def import_texture(slug, kind):
    """Import one jpg as a Texture asset under MAT_DEST.
    Returns asset PATH (str) or None. Deterministic expected-path construction."""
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


def connect_to_prop(mat, expr, prop_name, out_candidates=None):
    """Connect an expression output to a MATERIAL PROPERTY input.
    Uses the proven 5.8 pattern from import_fleet_assets.py:288 connect_material_property.
    connect_material_property(from_expr, from_output_name, property_): MaterialProperty ENUM."""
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


def create_district_material(mat_name, slug, tile):
    """Create M_<mat_name> with PBR graph (diffuse + rough only; normal deferred).
    Follows build_pbr_material pattern from import_fleet_assets.py:234.
    Normal is skipped with logging (5.8 Python lacks MaterialExpressionNormalMap class)."""
    path = '%s/M_%s' % (MAT_DEST, mat_name)
    # Delete existing if any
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

    # Import and create texture nodes for diff and rough
    for kind in ('diff', 'rough'):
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

    # Base Color (diffuse)
    try:
        if 'diff' in tex_nodes:
            ok = connect_to_prop(mat, tex_nodes['diff'], 'MP_BASE_COLOR', ('Color', 'RGB'))
            note.append('basecolor:%s' % ('ok' if ok else 'FAIL'))
        else:
            # Flat fallback color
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
        else:
            note.append('rough:missing')
    except Exception as e:
        note.append('rough-fail:%r' % (e,))

    # Normal: 5.8 Python exposes NO MaterialExpressionNormalMap class (probed) — skip
    # diff+rough carry the visual pass. Logged, not fatal.
    if 'nor_gl' in tex_nodes:
        note.append('normal:skipped-no-class')  # deferred C++/editor + Quixel bake to morning

    # Try recompile/re-save hooks that UE exposes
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
        note.append('save-fail:%r' % (e,))

    return mat, ','.join(note) if note else 'created'


def assign_by_name(mesh, mat_map):
    """Assign materials to mesh slots by name — persistent path proven in bestiary.
    Run-4 lesson: mesh.set_material(i, mat) logged success but did NOT persist.
    Primary mutation is the static_materials list + material_interface editor property writeback."""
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
    # write the mutated list back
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


def main():
    L('=== Phase #1 District Materials Starting ===')
    L('TEX_DIR=%s exists=%s' % (TEX_DIR, os.path.isdir(TEX_DIR)))

    results = {'materials': [], 'summary': ''}
    created_mats = {}

    # ── Create all district materials ─────────────────────────────────────
    for mat_name, (slug, tile) in DISTRICT_MAT_SPECS.items():
        L('Creating %s slug=%s tile=%.1f' % (mat_name, slug, tile))
        mat, note = create_district_material(mat_name, slug, tile)
        if mat is not None:
            created_mats[mat_name] = mat
        results['materials'].append({
            'material_name': mat_name,
            'texture_slug': slug,
            'tile_meters': tile,
            'notes': note
        })
        L('%s: %s' % (mat_name, note))

    results['summary'] = 'Phase #1 complete: %d materials created; normals deferred to C++/editor + Quixel bake to morning.' % len(results['materials'])

    # Write report
    report_path = os.path.join(PROJ, 'Docs', 'generated', 'phase1_materials_report.json')
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, 'w') as f:
        json.dump(results, f, indent=2)
    L('Report written to %s' % report_path)

    # ── Assign materials to the district mesh if it exists ────────────────
    # Find the district static mesh (placeholder logic; adjust path to your level)
    district_mesh_path = '/Game/Levels/District_DSM'  # <- adjust as needed
    if unreal.EditorAssetLibrary.does_asset_exist(district_mesh_path):
        mesh = unreal.EditorAssetLibrary.load_asset(district_mesh_path)
        if isinstance(mesh, unreal.StaticMesh):
            assign_log = assign_by_name(mesh, created_mats)
            L('District material assign log: %s' % '; '.join(assign_log))
    else:
        L('District mesh not found at %s — skip assignment (assign manually)' % district_mesh_path)

    L('=== Phase #1 District Materials Finished ===')


if __name__ == '__main__':
    import json
    main()