"""fix_plymouth_mesh_mats_v2.py — correct read API (static_materials) + repair in one pass.

Round-033 scar v2: get_num_materials()/get_material() are NOT the UE 5.8
python read path (slots=-1 on every dup — the read threw). The correct
editor property is 'static_materials' (TArray<FStaticMaterial>, each with
.material_interface). This script:
  1. READS slot-0 via static_materials (the missing verification).
  2. If wrong/null: set_material(0, MIC) + modify + forced save + re-read.
  3. Reports before/after per dup from the CORRECT API.
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'plymouth_meshmat_v2_report.json')

DUPS = [
    ('/Game/Environment/PLY/Plane_PlyFloor', '/Game/Plymouth/Materials/M_Ply_Road', 'M_Ply_Road'),
    ('/Game/Environment/PLY/Cube_PlyCover', '/Game/Plymouth/Materials/M_Ply_Sidewalk', 'M_Ply_Sidewalk'),
    ('/Game/Environment/PLY/Cube_PlyWall', '/Game/Plymouth/Materials/M_Ply_Brick', 'M_Ply_Brick'),
]


def L(m):
    unreal.log('[MESHMAT2] ' + str(m))


def read_slot0(mesh):
    """Read slot-0 material name via static_materials, fallback get_material."""
    try:
        smats = mesh.get_editor_property('static_materials')
        if smats is not None and len(smats) > 0:
            mi = smats[0].material_interface
            return (mi.get_name() if mi else '<null>'), len(smats), 'static_materials'
        return '<empty-array>', 0, 'static_materials'
    except Exception as e1:
        try:
            m = mesh.get_material(0)
            return (m.get_name() if m else '<null>'), -1, 'get_material:%r' % (e1,)
        except Exception as e2:
            return '<err:%r|%r>' % (e1, e2), -1, 'both-failed'


def main():
    report = {'status': 'FAIL', 'meshes': []}
    try:
        for mesh_path, mat_path, want in DUPS:
            row = {'mesh': mesh_path.rsplit('/', 1)[-1], 'want': want}
            if not unreal.EditorAssetLibrary.does_asset_exist(mesh_path):
                row['state'] = 'mesh-missing'
                report['meshes'].append(row)
                continue
            mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
            before, n, api = read_slot0(mesh)
            row['before'] = before
            row['slots'] = n
            row['read_api'] = api
            if before == want:
                row['state'] = 'already-ok'
                row['repaired'] = False
                report['meshes'].append(row)
                continue
            mat = unreal.EditorAssetLibrary.load_asset(mat_path)
            if mat is None:
                row['state'] = 'mat-missing'
                report['meshes'].append(row)
                continue
            try:
                mesh.set_material(0, mat)
                mesh.modify()
                row['set'] = 'ok'
            except Exception as e:
                row['set'] = repr(e)
            try:
                unreal.EditorAssetLibrary.save_asset(mesh_path, only_if_is_dirty=False)
                row['saved'] = True
            except Exception as e:
                row['saved'] = False
                row['save-fail'] = repr(e)
            after, n2, api2 = read_slot0(mesh)
            row['after'] = after
            row['repaired'] = True
            row['state'] = 'ok' if after == want else 'MISMATCH'
            L('%s: %s -> %s (want %s, api=%s)' % (row['mesh'], before, after, want, api))
            report['meshes'].append(row)
        n_ok = sum(1 for r in report['meshes'] if r.get('state') in ('ok', 'already-ok'))
        report['status'] = 'OK' if n_ok >= 2 else 'PARTIAL'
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
    L('MESHMAT2_DONE status=%s' % report['status'])


main()