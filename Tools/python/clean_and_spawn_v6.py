"""Entity clean pass + spawn v6: unambiguous WRAITH07 diagnostic frames.

WHY (round-023/024 forensics, 2026-12-17):
- The 103KB map on Main held SIX 'WRAITH07_MEGA' actors saved at scale 1.0,
  NOT 3.0 — spawn v5 used set_actor_scale_3d() which does not exist in 5.8
  python (AttributeError caught+logged, report still CLAIMED scale 3.0).
  populate_encounters.py's set_actor_scale3d() DID persist (ENC scales prove
  the readback works). The 'megas' were 1x mannequins -> round-023 inconclusive.
- The 'existing white figures' contaminating every frame are the 18 legacy
  October-placed proxies: ENC_ enemy blockouts (Golem ON the NE platform,
  Zealots, Brute, Boss, Drones), WP_ weapon proxies, PU_Key* giant white slabs.
  Runtime C++ wave spawner provides the real enemies; placed proxies are pure
  frame contamination.

THIS SCRIPT:
1. Destroy ENC_* (9), WP_* (3), PU_Key* (2) = 14 legacy contaminants.
2. Keep PU_Ammo/Health/Armor (small, read as pickups), base geometry, lights,
   fog, playerstart.
3. Destroy stale WRAITH07_SHOWCASE / WRAITH07_MEGA_* / PLYMOUTH_MASSING.
4. Spawn showcase + SIX 3x megas (10m ring) + Plymouth massing, using the
   PROVEN set_actor_scale3d() API.
5. Save, RELOAD, verify: mega scale == 3.0 persisted, zero ENC_/WP_/PU_Key
   actors remain, mesh names on every spawned actor. Report JSON is the proof.

Run:  UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
      -script=Tools/python/clean_and_spawn_v6.py -nullrhi -unattended \
      -nosplash -stdout -FullStdOutLogOutput
"""
import unreal
import os
import json
import math
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'clean_spawn_v6_report.json')
MAP_PATH = '/Game/Maps/M_Blockout01'
PLY_MESH = '/Game/Plymouth/Plymouth_Massing.Plymouth_Massing'
WRA_MESH = '/Game/Characters/WRAITH07/WRAITH07_Mesh.WRAITH07_Mesh'
PLY_LOC = (0.0, 15000.0, 4000.0)
WRA_OFFSET = (250.0, 0.0, 0.0)
MEGA_SCALE = 3.0
MEGA_RADIUS = 1000.0


def L(m):
    unreal.log('[CLEAN6] ' + str(m))


def spawn_mesh_actor(mesh_path, loc, name, scale=1.0):
    mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
    if mesh is None:
        raise RuntimeError('mesh load failed: %s' % mesh_path)
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.StaticMeshActor, unreal.Vector(*loc), unreal.Rotator(0, 0, 0))
    if actor is None:
        raise RuntimeError('spawn_actor_from_class returned None for %s' % name)
    actor.set_actor_label(name)
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    if comp is None:
        comp = actor.static_mesh_component
    comp.set_static_mesh(mesh)
    if scale != 1.0:
        # PROVEN API (populate_encounters pattern); set_actor_scale_3d does
        # NOT exist in 5.8 python and fails silently under try/except.
        actor.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    L('spawned %s at %s scale=%.1f mesh=%s' % (name, loc, scale, mesh.get_name()))
    return actor


def main():
    results = {'map': MAP_PATH, 'destroyed': [], 'spawned': [], 'status': 'FAIL'}
    try:
        try:
            unreal.EditorLevelLibrary.load_level(MAP_PATH)
        except Exception:
            sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
            sub.load_level(MAP_PATH)
        L('level loaded: %s' % unreal.EditorLevelLibrary.get_editor_world().get_name())

        ps_loc = unreal.Vector(0, 0, 100)
        actors = unreal.EditorLevelLibrary.get_all_level_actors()
        for a in actors:
            if isinstance(a, unreal.PlayerStart):
                ps_loc = a.get_actor_location()
                L('PlayerStart at %s' % (ps_loc,))
                break

        # ---- 1. DESTROY legacy contaminants + stale showcase actors ----
        destroy_prefixes = ('ENC_', 'WP_')
        destroy_exact = ('PU_KeyGreen_PillarTop', 'PU_KeyRed_Pit',
                         'WRAITH07_SHOWCASE', 'PLYMOUTH_MASSING')
        for a in list(unreal.EditorLevelLibrary.get_all_level_actors()):
            try:
                lbl = a.get_actor_label()
            except Exception:
                continue
            hit = (lbl.startswith(destroy_prefixes)
                   or lbl in destroy_exact
                   or lbl.startswith('WRAITH07_MEGA')
                   or lbl == 'WRAITH07_CENTER'
                   or lbl.startswith('WRAITH07_RING_'))
            if hit:
                unreal.EditorLevelLibrary.destroy_actor(a)
                results['destroyed'].append(lbl)
        L('destroyed %d actors: %s' % (len(results['destroyed']), results['destroyed']))

        # ---- 2. SPAWN showcase + 3x mega ring + Plymouth ----
        wra_loc = (ps_loc.x + WRA_OFFSET[0], ps_loc.y + WRA_OFFSET[1], ps_loc.z)
        spawn_mesh_actor(WRA_MESH, wra_loc, 'WRAITH07_SHOWCASE')
        results['spawned'].append({'name': 'WRAITH07_SHOWCASE', 'loc': wra_loc, 'scale': 1.0})

        for k in range(6):
            ang = math.radians(k * 60)
            rx = ps_loc.x + MEGA_RADIUS * math.cos(ang)
            ry = ps_loc.y + MEGA_RADIUS * math.sin(ang)
            spawn_mesh_actor(WRA_MESH, (rx, ry, 100.0), 'WRAITH07_MEGA_%d' % k,
                             scale=MEGA_SCALE)
            results['spawned'].append({'name': 'WRAITH07_MEGA_%d' % k,
                                       'loc': (round(rx, 1), round(ry, 1), 100.0),
                                       'scale': MEGA_SCALE})

        spawn_mesh_actor(PLY_MESH, PLY_LOC, 'PLYMOUTH_MASSING')
        results['spawned'].append({'name': 'PLYMOUTH_MASSING', 'loc': PLY_LOC, 'scale': 1.0})

        # ---- 3. SAVE ----
        unreal.EditorLevelLibrary.save_current_level()
        L('level saved')

        # ---- 4. READ BACK (reload + verify scale/mesh/count) ----
        unreal.EditorLevelLibrary.load_level(MAP_PATH)
        actors = unreal.EditorLevelLibrary.get_all_level_actors()
        megas = []
        leftovers = []
        mesh_actors = 0
        for a in actors:
            try:
                lbl = a.get_actor_label()
            except Exception:
                continue
            if lbl.startswith('WRAITH07_MEGA'):
                try:
                    sc = a.get_actor_scale3d()
                    megas.append({'label': lbl,
                                  'scale': (round(float(sc.x), 2), round(float(sc.y), 2), round(float(sc.z), 2)),
                                  'mesh': (a.get_component_by_class(unreal.StaticMeshComponent)
                                           .get_static_mesh().get_name()
                                           if a.get_component_by_class(unreal.StaticMeshComponent)
                                           and a.get_component_by_class(unreal.StaticMeshComponent).get_static_mesh()
                                           else '<none>')})
                except Exception as e:
                    megas.append({'label': lbl, 'error': repr(e)})
            if (lbl.startswith('ENC_') or lbl.startswith('WP_')
                    or lbl in ('PU_KeyGreen_PillarTop', 'PU_KeyRed_Pit')):
                leftovers.append(lbl)
            if isinstance(a, unreal.StaticMeshActor):
                mesh_actors += 1

        scale_ok = (len(megas) == 6 and all(
            abs(m.get('scale', (0, 0, 0))[0] - MEGA_SCALE) < 0.01 for m in megas))
        results['readback'] = {'megas': megas, 'contaminant_leftovers': leftovers,
                               'static_mesh_actors_total': mesh_actors,
                               'total_actors': len(actors)}
        results['scale_persisted'] = scale_ok
        results['clean'] = (len(leftovers) == 0)
        ok = scale_ok and len(leftovers) == 0 and len(megas) == 6
        results['status'] = 'OK' if ok else 'PARTIAL'
        L('readback megas: %s' % json.dumps(megas))
        L('leftovers: %s' % leftovers)
        L('SUMMARY status=%s scale_persisted=%s clean=%s' % (results['status'], scale_ok, results['clean']))
    except Exception as e:
        results['error'] = repr(e)
        L('FAIL: %r' % (e,))
        unreal.log(traceback.format_exc())
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, 'w') as fh:
            json.dump(results, fh, indent=2)
        L('report written: %s' % REPORT)
    except Exception as e:
        L('report write failed: %r' % (e,))
    L('CLEAN6_DONE status=%s' % results['status'])


main()