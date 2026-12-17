"""probe_pass3.py — FRESH readback: dup slot-0 = M_MAT_* + megas outside walls at Z=0."""
import unreal, os, json, math

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'pass3_fresh.json')
MAP = '/Game/Maps/M_Blockout01'
CHECK = [
    ('/Game/Environment/PLY/Plane_PlyFloor', 'M_MAT_road'),
    ('/Game/Environment/PLY/Cube_PlyCover', 'M_MAT_wall_1'),
    ('/Game/Environment/PLY/Cube_PlyWall', 'M_MAT_wall_0'),
]

out = {'swaps': [], 'megas': [], 'status': 'FAIL'}
try:
    for mesh_path, want in CHECK:
        row = {'mesh': mesh_path.rsplit('/', 1)[-1], 'want': want}
        if not unreal.EditorAssetLibrary.does_asset_exist(mesh_path):
            row['state'] = 'mesh-missing'
            out['swaps'].append(row)
            continue
        mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
        try:
            smats = mesh.get_editor_property('static_materials')
            mi = smats[0].material_interface if (smats and len(smats) > 0) else None
            row['slot0'] = mi.get_name() if mi else '<null>'
        except Exception as e:
            row['slot0'] = '<err:%r>' % (e,)
        row['state'] = 'ok' if row['slot0'] == want else 'MISMATCH'
        out['swaps'].append(row)
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        try:
            lbl = a.get_actor_label()
            if not lbl.startswith('WRAITH07_MEGA_'):
                continue
            loc = a.get_actor_location()
            r = math.sqrt(loc.X * loc.X + loc.Y * loc.Y)
            out['megas'].append({'label': lbl, 'r': round(r), 'z': round(loc.Z),
                                 'outside': bool(r > 2500 and abs(loc.Z) < 50)})
        except Exception:
            pass
    n_swap = sum(1 for r in out['swaps'] if r['state'] == 'ok')
    n_out = sum(1 for m in out['megas'] if m['outside'])
    out['status'] = 'OK' if (n_swap >= 2 and n_out >= 5) else 'PARTIAL'
except Exception as e:
    out['error'] = repr(e)

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
unreal.log('[FRESHPROBE-PASS3] %s' % json.dumps(out))
unreal.log('FRESHPROBE_PASS3_DONE status=%s' % out['status'])