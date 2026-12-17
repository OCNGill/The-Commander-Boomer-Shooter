"""probe_plymouth_district.py — FRESH-process readback: repointed actors' meshes + district MIC params."""
import unreal, os, json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'plymouth_district_fresh.json')
MAP = '/Game/Maps/M_Blockout01'
CHECK_MESHES = {'Plane_PlyFloor', 'Cube_PlyCover'}
CHECK_MICS = {'M_Ply_Road': 'T_PLY_asphalt_01_diff',
              'M_Ply_Sidewalk': 'T_PLY_anti_slip_concrete_diff',
              'M_Ply_Sand': 'T_PLY_aerial_sand_diff'}

out = {'repointed': [], 'mics': {}, 'status': 'FAIL'}
try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        try:
            lbl = a.get_actor_label()
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
            if comp is None:
                comp = a.static_mesh_component
            m = comp.get_editor_property('static_mesh') if comp else None
            mn = m.get_name() if m else '<none>'
            if mn in CHECK_MESHES:
                out['repointed'].append({'label': lbl, 'mesh': mn})
        except Exception:
            pass
    for mic_name, tex_name in CHECK_MICS.items():
        path = '/Game/Plymouth/Materials/%s' % mic_name
        exists = unreal.EditorAssetLibrary.does_asset_exist(path)
        row = {'exists': bool(exists)}
        if exists:
            mic = unreal.EditorAssetLibrary.load_asset(path)
            try:
                p = mic.get_editor_property('parent')
                row['parent'] = p.get_name() if p else '<none>'
            except Exception:
                row['parent'] = '<unreadable>'
            try:
                t = unreal.MaterialEditingLibrary.get_material_instance_texture_parameter_value(mic, 'DiffuseColorMap')
                row['tex'] = t.get_name() if t else '<none>'
                row['tex_expected'] = tex_name
                row['tex_ok'] = bool(t and t.get_name() == tex_name)
            except Exception as e:
                row['tex'] = '<fail:%r>' % (e,)
        out['mics'][mic_name] = row
    n_repoint = len(out['repointed'])
    n_mic_ok = sum(1 for r in out['mics'].values() if r.get('tex_ok'))
    out['status'] = 'OK' if (n_repoint >= 12 and n_mic_ok >= 2) else 'PARTIAL'
except Exception as e:
    out['error'] = repr(e)

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
unreal.log('[FRESHPROBE-PLY] %s' % json.dumps(out))
unreal.log('FRESHPROBE_PLY_DONE status=%s' % out['status'])