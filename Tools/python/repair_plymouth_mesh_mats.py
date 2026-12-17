"""repair_plymouth_mesh_mats.py — close the diagnostic gap: mesh-dup MATERIAL SLOTS.

Round-033 scar: floors/covers rendered flat gray + checkerboard in-package
despite actor repoints + MIC tex params verified. Checkerboard = engine
default fallback => the mesh-dup slot-0 material assignments (Plane_PlyFloor
-> M_Ply_Road, Cube_PlyCover -> M_Ply_Sidewalk, Cube_PlyWall -> M_Ply_Brick)
did NOT persist (or were stripped). This script:
  1. READS each dup's slot-0 material (before state — the missing probe).
  2. Re-assigns when wrong: set_material(0, MIC) + modify + forced save.
  3. READS again (after state).
Then probe_plymouth_mesh_mats.py does the FRESH-process readback (persistence
law: verify from disk, never from call success).
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'plymouth_meshmat_repair_report.json')

DUPS = [
    ('/Game/Environment/PLY/Plane_PlyFloor', '/Game/Plymouth/Materials/M_Ply_Road', 'Plane_PlyFloor', 'M_Ply_Road'),
    ('/Game/Environment/PLY/Cube_PlyCover', '/Game/Plymouth/Materials/M_Ply_Sidewalk', 'Cube_PlyCover', 'M_Ply_Sidewalk'),
    ('/Game/Environment/PLY/Cube_PlyWall', '/Game/Plymouth/Materials/M_Ply_Brick', 'Cube_PlyWall', 'M_Ply_Brick'),
]


def L(m):
    unreal.log('[PLYMESHMAT] ' + str(m))


def slot0_name(mesh):
    try:
        n = mesh.get_num_materials()
    except Exception:
        n = -1
    if n <= 0:
        return '<no-slots:%s>' % n, n
    try:
        m = mesh.get_material(0)
        return (m.get_name() if m else '<null>'), n
    except Exception as e:
        return '<err:%r>' % (e,), n


def main():
    report = {'status': 'FAIL', 'meshes': []}
    try:
        for mesh_path, mat_path, mesh_name, mat_name in DUPS:
            row = {'mesh': mesh_name, 'want': mat_name}
            if not unreal.EditorAssetLibrary.does_asset_exist(mesh_path):
                row['state'] = 'mesh-missing'
                report['meshes'].append(row)
                continue
            mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
            before, nslots = slot0_name(mesh)
            row['slots'] = nslots
            row['before'] = before
            mat = unreal.EditorAssetLibrary.load_asset(mat_path)
            if mat is None:
                row['state'] = 'mat-missing'
                report['meshes'].append(row)
                continue
            try:
                mesh.set_material(0, mat)
                mesh.modify()
            except Exception as e:
                row['set-fail'] = repr(e)
            try:
                unreal.EditorAssetLibrary.save_asset(mesh_path, only_if_is_dirty=False)
                row['saved'] = True
            except Exception as e:
                row['save-fail'] = repr(e)
                row['saved'] = False
            after, _ = slot0_name(mesh)
            row['after'] = after
            row['state'] = 'ok' if after == mat_name else 'MISMATCH'
            L('%s: %s -> %s (want %s)' % (mesh_name, before, after, mat_name))
            report['meshes'].append(row)
        ok = all(r.get('state') == 'ok' for r in report['meshes']) and len(report['meshes']) >= 2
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
    L('PLYMESHMAT_DONE status=%s' % report['status'])


main()