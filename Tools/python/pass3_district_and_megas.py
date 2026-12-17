"""pass3_district_and_megas.py — TWO fixes in one commandlet.

FIX 1 (district materials): swap dup slot-0 onto the project's OWN textured
base materials (M_MAT_* — hardcoded texture-sample graphs wired to the full
PBR trios on disk). The M_Ply_* MICs are ORPHANED: the XCOM_Armor_Plate
parent graph is tint-only (uasset scan: DiffuseColorMap => -1), so MIC
texture overrides never sample — flat white tint = the round-033/034 gray.
  Plane_PlyFloor -> M_MAT_road   (asphalt_03)
  Cube_PlyCover  -> M_MAT_wall_1 (plastered_wall_05)
  Cube_PlyWall   -> M_MAT_wall_0 (patterned_brick)

FIX 2 (megas out of the play space): round-034 forensic — 92% of hitscan
impacts at Z=100.00 in arcs following the bot's orbit band; the frame shows
a giant black mass (3x WRAITH07_Density, dark Bulwark material) filling the
crosshair with enemies off to the side. The six 3x megas (Z=100, floating)
ring the spawn and EAT the orbiting bot's line of fire. Move all six OUTSIDE
the walls (radius ~2900 ring, grounded Z=0) — still skyline monuments, out
of the play space.

Verse: Micah 4:4 - "They shall sit every man under his vine and under his
fig tree; and none shall make them afraid." Chosen because the monuments
retreat beyond the walls and the district can breathe.
"""
import unreal
import os
import json
import math
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'pass3_report.json')
MAP = '/Game/Maps/M_Blockout01'

SWAPS = [
    ('/Game/Environment/PLY/Plane_PlyFloor', '/Game/Plymouth/Materials/M_MAT_road', 'M_MAT_road'),
    ('/Game/Environment/PLY/Cube_PlyCover', '/Game/Plymouth/Materials/M_MAT_wall_1', 'M_MAT_wall_1'),
    ('/Game/Environment/PLY/Cube_PlyWall', '/Game/Plymouth/Materials/M_MAT_wall_0', 'M_MAT_wall_0'),
]
MEGA_RING_RADIUS = 2900.0
MEGA_COUNT = 6


def L(m):
    unreal.log('[PASS3] ' + str(m))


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
    report = {'status': 'FAIL', 'swaps': [], 'megas': [], 'steps': []}
    try:
        # ---- FIX 1: district material swaps ----
        for mesh_path, mat_path, want in SWAPS:
            row = {'mesh': mesh_path.rsplit('/', 1)[-1], 'want': want}
            if not (unreal.EditorAssetLibrary.does_asset_exist(mesh_path)
                    and unreal.EditorAssetLibrary.does_asset_exist(mat_path)):
                row['state'] = 'missing'
                report['swaps'].append(row)
                continue
            mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
            mat = unreal.EditorAssetLibrary.load_asset(mat_path)
            before, _ = read_slot0(mesh)
            row['before'] = before
            try:
                mesh.set_material(0, mat)
                mesh.modify()
                unreal.EditorAssetLibrary.save_asset(mesh_path, only_if_is_dirty=False)
            except Exception as e:
                row['fail'] = repr(e)
            after, _ = read_slot0(mesh)
            row['after'] = after
            row['state'] = 'ok' if after == want else 'MISMATCH'
            L('swap %s: %s -> %s' % (row['mesh'], before, after))
            report['swaps'].append(row)

        # ---- FIX 2: megas outside the walls ----
        try:
            unreal.EditorLevelLibrary.load_level(MAP)
        except Exception:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
        moved = 0
        for a in unreal.EditorLevelLibrary.get_all_level_actors():
            try:
                lbl = a.get_actor_label()
            except Exception:
                continue
            if not lbl.startswith('WRAITH07_MEGA_'):
                continue
            try:
                idx = int(lbl.rsplit('_', 1)[-1])
            except Exception:
                idx = moved
            # ring positions: evenly spaced at radius 2900, grounded Z=0
            ang = (2.0 * math.pi * idx) / MEGA_COUNT
            nx = MEGA_RING_RADIUS * math.cos(ang)
            ny = MEGA_RING_RADIUS * math.sin(ang)
            old = a.get_actor_location()
            try:
                a.set_actor_location(unreal.Vector(nx, ny, 0.0), False, True)  # sweep+teleport
                moved += 1
                report['megas'].append({'label': lbl, 'from': [round(old.X), round(old.Y), round(old.Z)],
                                        'to': [round(nx), round(ny), 0]})
            except Exception as e:
                report['steps'].append('mega-move-fail:%s:%r' % (lbl, e))
        report['mega_moved'] = moved
        L('megas moved: %d' % moved)

        # ---- SAVE LEVEL ----
        saved = unreal.EditorLevelLibrary.save_current_level()
        report['save'] = str(saved)
        n_swap_ok = sum(1 for r in report['swaps'] if r.get('state') == 'ok')
        ok = n_swap_ok >= 2 and moved >= 5 and str(saved) != 'False'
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
    L('PASS3_DONE status=%s' % report['status'])


main()