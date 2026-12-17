"""probe_plymouth_walls.py — FRESH-process readback: BO_Wall_* meshes + M_Ply_Brick params."""
import unreal, os, json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'plymouth_walls_fresh.json')
MAP = '/Game/Maps/M_Blockout01'

out = {'repointed': [], 'mic': {}, 'status': 'FAIL'}
try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        try:
            lbl = a.get_actor_label()
            if not lbl.startswith('BO_Wall_'):
                continue
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
            if comp is None:
                comp = a.static_mesh_component
            m = comp.get_editor_property('static_mesh') if comp else None
            out['repointed'].append({'label': lbl, 'mesh': m.get_name() if m else '<none>'})
        except Exception:
            pass
    mic_path = '/Game/Plymouth/Materials/M_Ply_Brick'
    exists = unreal.EditorAssetLibrary.does_asset_exist(mic_path)
    row = {'exists': bool(exists)}
    if exists:
        mic = unreal.EditorAssetLibrary.load_asset(mic_path)
        try:
            t = unreal.MaterialEditingLibrary.get_material_instance_texture_parameter_value(mic, 'DiffuseColorMap')
            row['tex'] = t.get_name() if t else '<none>'
            row['tex_ok'] = bool(t and t.get_name() == 'T_PLY_brick_wall_02_diff')
        except Exception as e:
            row['tex'] = '<fail:%r>' % (e,)
    out['mic'] = row
    n = sum(1 for r in out['repointed'] if r['mesh'] == 'Cube_PlyWall')
    out['status'] = 'OK' if (n >= 2 and row.get('tex_ok')) else 'PARTIAL'
except Exception as e:
    out['error'] = repr(e)

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
unreal.log('[FRESHPROBE-WALLS] %s' % json.dumps(out))
unreal.log('FRESHPROBE_WALLS_DONE status=%s' % out['status'])