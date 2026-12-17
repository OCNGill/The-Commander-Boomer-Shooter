"""repurpose_plymouth_district.py — PASS 3: swap dup slot-0 onto the project's OWN textured base materials.

Round-033/034 scar: M_Ply_* MICs on XCOM_Armor_Plate are ORPHANED — the
parent graph is tint-only (uasset scan: DiffuseColorMap => -1; the graph
never samples any texture), so MIC texture overrides render as flat white
tint. The project already owns a working textured set from the old Plymouth
plan: M_MAT_* base materials with HARDCODED texture-sample graphs (standard
cook path) wired to full PBR trios on disk (T_asphalt_03, T_patterned_brick_
wall_03, T_plastered_wall_05, T_wood_planks, T_roof_tiles, T_grass_ground).

Fix: swap the three mesh dups' slot-0 onto those base materials:
  Plane_PlyFloor -> M_MAT_road   (asphalt_03 — district streets)
  Cube_PlyCover  -> M_MAT_wall_1 (plastered_wall_05 — concrete-style cover)
  Cube_PlyWall   -> M_MAT_wall_0 (patterned_brick — harbor warehouses)
The swap also creates the reference chain the cook needs (map -> dup ->
M_MAT_* -> T_*): unsolicited packages are NOT cooked otherwise.

Fresh-process readback: probe_plymouth_district_v3.py.
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'plymouth_district_v3_report.json')

SWAPS = [
    ('/Game/Environment/PLY/Plane_PlyFloor', '/Game/Plymouth/Materials/M_MAT_road', 'M_MAT_road'),
    ('/Game/Environment/PLY/Cube_PlyCover', '/Game/Plymouth/Materials/M_MAT_wall_1', 'M_MAT_wall_1'),
    ('/Game/Environment/PLY/Cube_PlyWall', '/Game/Plymouth/Materials/M_MAT_wall_0', 'M_MAT_wall_0'),
]


def L(m):
    unreal.log('[PLYV3] ' + str(m))


def read_slot0(mesh):
    try:
        smats = mesh.get_editor_property('static_materials')
        if smats is not None and len(smats) > 0:
            mi = smats[0].material_interface
            return (mi.get_name() if mi else '<null>'), len(smats)
        return '<empty>', 0
    except Exception as e:
        return '<err:%r>' % (e,), -1


def main():
    report = {'status': 'FAIL', 'meshes': []}
    try:
        for mesh_path, mat_path, want in SWAPS:
            row = {'mesh': mesh_path.rsplit('/', 1)[-1], 'want': want}
            if not unreal.EditorAssetLibrary.does_asset_exist(mesh_path):
                row['state'] = 'mesh-missing'
                report['meshes'].append(row)
                continue
            if not unreal.EditorAssetLibrary.does_asset_exist(mat_path):
                row['state'] = 'mat-missing'
                report['meshes'].append(row)
                continue
            mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
            mat = unreal.EditorAssetLibrary.load_asset(mat_path)
            before, _ = read_slot0(mesh)
            row['before'] = before
            try:
                mesh.set_material(0, mat)
                mesh.modify()
            except Exception as e:
                row['set-fail'] = repr(e)
            try:
                unreal.EditorAssetLibrary.save_asset(mesh_path, only_if_is_dirty=False)
                row['saved'] = True
            except Exception as e:
                row['saved'] = False
                row['save-fail'] = repr(e)
            after, _ = read_slot0(mesh)
            row['after'] = after
            row['state'] = 'ok' if after == want else 'MISMATCH'
            L('%s: %s -> %s (want %s)' % (row['mesh'], before, after, want))
            report['meshes'].append(row)
        n_ok = sum(1 for r in report['meshes'] if r.get('state') == 'ok')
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
    L('PLYV3_DONE status=%s' % report['status'])


main()