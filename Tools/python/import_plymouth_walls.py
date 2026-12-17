"""import_plymouth_walls.py — PASS 2: brick_wall_02 -> M_Ply_Brick + Cube_PlyWall + BO_Wall_* repoint.

Same proven path as pass 1 (import_plymouth_textures.py): AssetImportTask
texture, MIC on XCOM_Armor_Plate with spec/ambient kill, mesh duplication
for per-group material, set_static_mesh repoint, fresh-process readback via
probe_plymouth_walls.py.
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'plymouth_walls_import_report.json')
SRC = 'C:/Users/steph/ue_stage/plymouth_assets/ph_textures_walls/brick_wall_02/Diffuse_2k.jpg'
TEX_DEST = '/Game/Plymouth/Textures'
MAT_DEST = '/Game/Plymouth/Materials'
MESH_DEST = '/Game/Environment/PLY'
PARENT = '/Game/Enemies/BESTIARY/XCOM_Armor_Plate.XCOM_Armor_Plate'
MAP = '/Game/Maps/M_Blockout01'
TEX_NAME = 'T_PLY_brick_wall_02_diff'
MIC_NAME = 'M_Ply_Brick'
MESH_NAME = 'Cube_PlyWall'


def L(m):
    unreal.log('[PLYWALLS] ' + str(m))


def sset(obj, name, value):
    try:
        obj.set_editor_property(name, value)
    except Exception:
        pass


def main():
    report = {'status': 'FAIL', 'steps': []}
    try:
        # 1. TEXTURE
        if not os.path.isfile(SRC):
            report['error'] = 'src-missing:%s' % SRC
        else:
            tex_path = '%s/%s' % (TEX_DEST, TEX_NAME)
            if unreal.EditorAssetLibrary.does_asset_exist(tex_path):
                unreal.EditorAssetLibrary.delete_asset(tex_path)
            task = unreal.AssetImportTask()
            task.filename = SRC
            task.destination_path = TEX_DEST
            task.destination_name = TEX_NAME
            task.replace_existing = True
            task.save = True
            task.automated = True
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            if not unreal.EditorAssetLibrary.does_asset_exist(tex_path):
                report['error'] = 'import-none'
            else:
                report['steps'].append('tex:ok')
                # 2. MIC
                mic_path = '%s/%s' % (MAT_DEST, MIC_NAME)
                if unreal.EditorAssetLibrary.does_asset_exist(mic_path):
                    unreal.EditorAssetLibrary.delete_asset(mic_path)
                parent = unreal.EditorAssetLibrary.load_asset(PARENT)
                tools = unreal.AssetToolsHelpers.get_asset_tools()
                f = unreal.MaterialInstanceConstantFactoryNew()
                sset(f, 'initial_parent', parent)
                mic = tools.create_asset(MIC_NAME, MAT_DEST, unreal.MaterialInstanceConstant, f)
                if mic is None:
                    report['error'] = 'mic-create-failed'
                else:
                    mel = unreal.MaterialEditingLibrary
                    try:
                        mel.set_material_instance_parent(mic, parent)
                    except Exception as e:
                        L('parent-fail:%r' % (e,))
                    tex = unreal.EditorAssetLibrary.load_asset(tex_path)
                    try:
                        mel.set_material_instance_texture_parameter_value(mic, 'DiffuseColorMap', tex)
                        mel.set_material_instance_scalar_parameter_value(mic, 'DiffuseColorMapWeight', 1.0)
                    except Exception as e:
                        L('tex-param-fail:%r' % (e,))
                    try:
                        mel.set_material_instance_vector_parameter_value(mic, 'DiffuseColor', unreal.LinearColor(1, 1, 1, 1.0))
                        mel.set_material_instance_vector_parameter_value(mic, 'SpecularColor', unreal.LinearColor(0, 0, 0, 1.0))
                        mel.set_material_instance_scalar_parameter_value(mic, 'Shininess', 0.05)
                        mel.set_material_instance_vector_parameter_value(mic, 'AmbientColor', unreal.LinearColor(0, 0, 0, 1.0))
                    except Exception as e:
                        L('kill-fail:%r' % (e,))
                    unreal.EditorAssetLibrary.save_loaded_asset(mic)
                    report['steps'].append('mic:ok')
                    # 3. MESH DUP
                    mesh_path = '%s/%s' % (MESH_DEST, MESH_NAME)
                    if unreal.EditorAssetLibrary.does_asset_exist(mesh_path):
                        unreal.EditorAssetLibrary.delete_asset(mesh_path)
                    dup = unreal.EditorAssetLibrary.duplicate_asset('/Engine/BasicShapes/Cube.Cube', mesh_path)
                    if dup is None:
                        report['error'] = 'dup-failed'
                    else:
                        mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
                        mat = unreal.EditorAssetLibrary.load_asset(mic_path)
                        mesh.set_material(0, mat)
                        mesh.modify()
                        unreal.EditorAssetLibrary.save_asset(mesh_path, only_if_is_dirty=False)
                        report['steps'].append('mesh:ok')
                        # 4. REPOINT WALLS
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
                            if not lbl.startswith('BO_Wall_'):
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
                            m = unreal.EditorAssetLibrary.load_asset(mesh_path)
                            try:
                                comp.set_static_mesh(m)
                                repointed.append(lbl)
                            except Exception as e:
                                report['steps'].append('repoint-fail:%s:%r' % (lbl, e))
                        report['repointed'] = repointed
                        report['repoint_count'] = len(repointed)
                        saved = unreal.EditorLevelLibrary.save_current_level()
                        report['save'] = str(saved)
                        ok = len(repointed) >= 2 and str(saved) != 'False'
                        report['status'] = 'OK' if ok else 'PARTIAL'
                        L('repointed=%d save=%s' % (len(repointed), saved))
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
    L('PLYWALLS_DONE status=%s' % report['status'])


main()