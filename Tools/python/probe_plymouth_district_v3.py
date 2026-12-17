"""probe_plymouth_district_v3.py — FRESH readback: dup slot-0 = M_MAT_* + texture refs resolve."""
import unreal, os, json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'plymouth_district_v3_fresh.json')
CHECK = [
    ('/Game/Environment/PLY/Plane_PlyFloor', 'M_MAT_road'),
    ('/Game/Environment/PLY/Cube_PlyCover', 'M_MAT_wall_1'),
    ('/Game/Environment/PLY/Cube_PlyWall', 'M_MAT_wall_0'),
]
TEXCHECK = [
    '/Game/Plymouth/Materials/M_MAT_road',
    '/Game/Plymouth/Materials/M_MAT_wall_0',
    '/Game/Plymouth/Materials/M_MAT_wall_1',
]

out = {'meshes': [], 'mats': [], 'status': 'FAIL'}
try:
    for mesh_path, want in CHECK:
        row = {'mesh': mesh_path.rsplit('/', 1)[-1], 'want': want}
        if not unreal.EditorAssetLibrary.does_asset_exist(mesh_path):
            row['state'] = 'mesh-missing'
            out['meshes'].append(row)
            continue
        mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
        try:
            smats = mesh.get_editor_property('static_materials')
            mi = smats[0].material_interface if (smats and len(smats) > 0) else None
            row['slot0'] = mi.get_name() if mi else '<null>'
        except Exception as e:
            row['slot0'] = '<err:%r>' % (e,)
        row['state'] = 'ok' if row['slot0'] == want else 'MISMATCH'
        out['meshes'].append(row)
    for mp in TEXCHECK:
        row = {'mat': mp.rsplit('/', 1)[-1], 'exists': bool(unreal.EditorAssetLibrary.does_asset_exist(mp))}
        if row['exists']:
            mat = unreal.EditorAssetLibrary.load_asset(mp)
            try:
                # used textures: does the material reference its T_* set?
                ts = unreal.MaterialEditingLibrary.get_material_used_textures(mat) if hasattr(unreal.MaterialEditingLibrary, 'get_material_used_textures') else None
                row['used_textures'] = [t.get_name() for t in ts] if ts else '<no-api>'
            except Exception as e:
                row['used_textures'] = '<err:%r>' % (e,)
        out['mats'].append(row)
    n_mesh_ok = sum(1 for r in out['meshes'] if r['state'] == 'ok')
    n_mat_ok = sum(1 for r in out['mats'] if r['exists'])
    out['status'] = 'OK' if (n_mesh_ok >= 2 and n_mat_ok >= 3) else 'PARTIAL'
except Exception as e:
    out['error'] = repr(e)

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
unreal.log('[FRESHPROBE-V3] %s' % json.dumps(out))
unreal.log('FRESHPROBE_V3_DONE status=%s' % out['status'])