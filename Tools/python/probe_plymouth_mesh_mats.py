"""probe_plymouth_mesh_mats.py — FRESH-process readback: mesh-dup slot-0 materials from disk."""
import unreal, os, json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'plymouth_meshmat_fresh.json')
CHECK = [
    ('/Game/Environment/PLY/Plane_PlyFloor', 'M_Ply_Road'),
    ('/Game/Environment/PLY/Cube_PlyCover', 'M_Ply_Sidewalk'),
    ('/Game/Environment/PLY/Cube_PlyWall', 'M_Ply_Brick'),
]

out = {'meshes': [], 'status': 'FAIL'}
try:
    for mesh_path, want in CHECK:
        row = {'mesh': mesh_path.rsplit('/', 1)[-1], 'want': want}
        if not unreal.EditorAssetLibrary.does_asset_exist(mesh_path):
            row['state'] = 'mesh-missing'
            out['meshes'].append(row)
            continue
        mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
        try:
            n = mesh.get_num_materials()
        except Exception:
            n = -1
        row['slots'] = n
        if n and n > 0:
            try:
                m = mesh.get_material(0)
                row['slot0'] = m.get_name() if m else '<null>'
            except Exception as e:
                row['slot0'] = '<err:%r>' % (e,)
        row['state'] = 'ok' if row.get('slot0') == want else 'MISMATCH'
        out['meshes'].append(row)
    n_ok = sum(1 for r in out['meshes'] if r['state'] == 'ok')
    out['status'] = 'OK' if n_ok >= 2 else 'PARTIAL'
except Exception as e:
    out['error'] = repr(e)

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
unreal.log('[FRESHPROBE-MESHMAT] %s' % json.dumps(out))
unreal.log('FRESHPROBE_MESHMAT_DONE status=%s' % out['status'])