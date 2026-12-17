"""import_plymouth_textures.py — Poly Haven haul -> UE textures + district materials + graybox re-point.

LOOKS job: the white graybox floor/cover becomes a textured Plymouth district.
Only proven paths are used:
  - AssetImportTask texture import (import_solid_bmp pattern).
  - MIC on XCOM_Armor_Plate — the proven COLORED in-package renderer — with
    DiffuseColorMap=tex, weight 1.0, WHITE tint, specular+ambient kill (the
    round-018/019 white-render scars: bright sun + white specular + ambient
    swamps dark diffuse).
  - Mesh DUPLICATION for per-group materials (Cube -> Cube_PlyCover,
    Plane -> Plane_PlyFloor): component-level material override syntax is
    unproven in this repo; mesh-level set_material + set_static_mesh re-point
    are the density-import proven path. Walls/pillars keep graybox (no
    brick/wood in tonight's haul — follow-up fetch).
  - Fresh-process readback verify is a SEPARATE commandlet (probe_plymouth_district.py).
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'plymouth_tex_import_report.json')
STAGE = 'C:/Users/steph/ue_stage/plymouth_assets/ph_textures'
TEX_DEST = '/Game/Plymouth/Textures'
MAT_DEST = '/Game/Plymouth/Materials'
MESH_DEST = '/Game/Environment/PLY'
PARENT = '/Game/Enemies/BESTIARY/XCOM_Armor_Plate.XCOM_Armor_Plate'
MAP = '/Game/Maps/M_Blockout01'

# slug -> (district material name, texture asset name)
SLUGS = [
    ('asphalt_01', 'M_Ply_Road', 'T_PLY_asphalt_01_diff'),
    ('anti_slip_concrete', 'M_Ply_Sidewalk', 'T_PLY_anti_slip_concrete_diff'),
    ('aerial_sand', 'M_Ply_Sand', 'T_PLY_aerial_sand_diff'),
]

# Actor label prefixes -> duplicated mesh to re-point onto
REPOINT = {
    'BO_Floor_': ('/Game/Environment/PLY/Plane_PlyFloor', 'Plane_PlyFloor'),
    'BO_Cover_': ('/Game/Environment/PLY/Cube_PlyCover', 'Cube_PlyCover'),
    'BO_PillarStep_': ('/Game/Environment/PLY/Cube_PlyCover', 'Cube_PlyCover'),
    'BO_Ramp_': ('/Game/Environment/PLY/Cube_PlyCover', 'Cube_PlyCover'),
    'BO_Platform_': ('/Game/Environment/PLY/Cube_PlyCover', 'Cube_PlyCover'),
}


def L(m):
    unreal.log('[PLYTEX] ' + str(m))


def sset(obj, name, value):
    try:
        obj.set_editor_property(name, value)
    except Exception:
        pass


def import_texture(slug, tex_name):
    src = os.path.join(STAGE, slug, 'Diffuse_2k.jpg')
    if not os.path.isfile(src):
        return None, 'src-missing:%s' % src
    path = '%s/%s' % (TEX_DEST, tex_name)
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    task = unreal.AssetImportTask()
    task.filename = src
    task.destination_path = TEX_DEST
    task.destination_name = tex_name
    task.replace_existing = True
    task.save = True
    task.automated = True
    try:
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    except Exception as e:
        return None, 'import-fail:%r' % (e,)
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        return None, 'imported-none'
    return path, 'ok'


def make_district_mic(mat_name, tex_path):
    mic_path = '%s/%s' % (MAT_DEST, mat_name)
    if unreal.EditorAssetLibrary.does_asset_exist(mic_path):
        unreal.EditorAssetLibrary.delete_asset(mic_path)
    parent = unreal.EditorAssetLibrary.load_asset(PARENT)
    if parent is None:
        return None, 'parent-missing'
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    f = unreal.MaterialInstanceConstantFactoryNew()
    sset(f, 'initial_parent', parent)
    mic = tools.create_asset(mat_name, MAT_DEST, unreal.MaterialInstanceConstant, f)
    if mic is None:
        return None, 'create-failed'
    mel = unreal.MaterialEditingLibrary
    try:
        mel.set_material_instance_parent(mic, parent)
    except Exception as e:
        L('set-parent-fail:%r' % (e,))
    tex = unreal.EditorAssetLibrary.load_asset(tex_path)
    try:
        mel.set_material_instance_texture_parameter_value(mic, 'DiffuseColorMap', tex)
        mel.set_material_instance_scalar_parameter_value(mic, 'DiffuseColorMapWeight', 1.0)
    except Exception as e:
        L('tex-param-fail:%r' % (e,))
    try:
        mel.set_material_instance_vector_parameter_value(
            mic, 'DiffuseColor', unreal.LinearColor(1, 1, 1, 1.0))
    except Exception as e:
        L('tint-fail:%r' % (e,))
    # SPEC+AMBIENT KILL (round-018/019 white-render scars)
    try:
        mel.set_material_instance_vector_parameter_value(
            mic, 'SpecularColor', unreal.LinearColor(0, 0, 0, 1.0))
        mel.set_material_instance_scalar_parameter_value(mic, 'Shininess', 0.05)
        mel.set_material_instance_vector_parameter_value(
            mic, 'AmbientColor', unreal.LinearColor(0, 0, 0, 1.0))
    except Exception as e:
        L('kill-fail:%r' % (e,))
    try:
        unreal.EditorAssetLibrary.save_loaded_asset(mic)
    except Exception as e:
        L('save-mic-fail:%r' % (e,))
    return mic_path, 'ok'


def dup_mesh(src_path, dest_path, dest_name, mat_path):
    if unreal.EditorAssetLibrary.does_asset_exist(dest_path):
        unreal.EditorAssetLibrary.delete_asset(dest_path)
    dup = unreal.EditorAssetLibrary.duplicate_asset(src_path, dest_path)
    if dup is None:
        return 'dup-failed'
    mesh = unreal.EditorAssetLibrary.load_asset(dest_path)
    mat = unreal.EditorAssetLibrary.load_asset(mat_path)
    try:
        mesh.set_material(0, mat)
        mesh.modify()
        unreal.EditorAssetLibrary.save_asset(dest_path, only_if_is_dirty=False)
    except Exception as e:
        return 'mat-fail:%r' % (e,)
    return 'ok'


def main():
    report = {'status': 'FAIL', 'steps': []}
    try:
        # ---- 1. TEXTURES ----
        tex_paths = {}
        for slug, mat_name, tex_name in SLUGS:
            tp, st = import_texture(slug, tex_name)
            report['steps'].append('tex:%s:%s' % (slug, st))
            if tp:
                tex_paths[mat_name] = tp
        # ---- 2. MATERIALS ----
        mat_paths = {}
        for slug, mat_name, tex_name in SLUGS:
            if mat_name not in tex_paths:
                report['steps'].append('mic:%s:skip-no-tex' % mat_name)
                continue
            mp, st = make_district_mic(mat_name, tex_paths[mat_name])
            report['steps'].append('mic:%s:%s' % (mat_name, st))
            if mp:
                mat_paths[mat_name] = mp
        # ---- 3. MESH DUPLICATES ----
        if 'M_Ply_Road' in mat_paths:
            st = dup_mesh('/Engine/BasicShapes/Plane.Plane',
                          '%s/Plane_PlyFloor' % MESH_DEST, 'Plane_PlyFloor',
                          mat_paths['M_Ply_Road'])
            report['steps'].append('mesh:Plane_PlyFloor:%s' % st)
        if 'M_Ply_Sidewalk' in mat_paths:
            st = dup_mesh('/Engine/BasicShapes/Cube.Cube',
                          '%s/Cube_PlyCover' % MESH_DEST, 'Cube_PlyCover',
                          mat_paths['M_Ply_Sidewalk'])
            report['steps'].append('mesh:Cube_PlyCover:%s' % st)
        # ---- 4. LOAD MAP + REPOINT ACTORS ----
        try:
            unreal.EditorLevelLibrary.load_level(MAP)
        except Exception:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
        repointed = []
        for a in unreal.EditorLevelLibrary.get_all_level_actors():
            try:
                lbl = a.get_actor_label()
            except Exception:
                continue
            for prefix, (mesh_path, mesh_name) in REPOINT.items():
                if lbl.startswith(prefix):
                    if not unreal.EditorAssetLibrary.does_asset_exist(mesh_path):
                        continue
                    comp = None
                    try:
                        comp = a.get_component_by_class(unreal.StaticMeshComponent)
                    except Exception:
                        pass
                    if comp is None:
                        try:
                            comp = a.static_mesh_component
                        except Exception:
                            comp = None
                    if comp is None:
                        continue
                    mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
                    try:
                        comp.set_static_mesh(mesh)
                        repointed.append(lbl)
                    except Exception as e:
                        report['steps'].append('repoint-fail:%s:%r' % (lbl, e))
                    break
        report['repointed'] = repointed
        report['repoint_count'] = len(repointed)
        # ---- 5. SAVE LEVEL ----
        saved = unreal.EditorLevelLibrary.save_current_level()
        report['save'] = str(saved)
        L('repointed=%d save=%s' % (len(repointed), saved))
        ok = (len(repointed) >= 12 and str(saved) != 'False'
              and len(mat_paths) >= 2)
        report['status'] = 'OK' if ok else 'PARTIAL'
    except Exception as e:
        report['error'] = repr(e)
        L('FAIL: %r' % (e,))
        unreal.log(traceback.format_exc())
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, 'w') as f:
            json.dump(report, f, indent=2)
        L('report %s' % REPORT)
    except Exception as e:
        L('report write failed: %r' % (e,))
    L('PLYTEX_DONE status=%s' % report['status'])


main()