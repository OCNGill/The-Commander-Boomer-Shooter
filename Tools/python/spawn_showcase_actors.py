"""Spawn Plymouth massing + WRAITH07 into M_Blockout01 for in-engine showcase.

UE 5.8 headless lessons baked in (The_Commander_Boomer_Shooter):
- spawn_actor_from_object() returns NULL for every input -> use
  spawn_actor_from_class(StaticMeshActor) + StaticMeshComponent.set_static_mesh
- ONLY ONE UnrealEditor-Cmd per project at a time
- READ THE SAVED MAP BACK: after save, reload and count actors by group
- UnrealEditor-Cmd often exits 1 benignly on success -> trust log markers

Placement:
- WRAITH07_Mesh at PlayerStart + (250, 0, 0) cm (hero shot in bot rounds)
- Plymouth_Massing centered 1500m north (0, 150000, 0) — skyline backdrop

Run:
  UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
      -script=Tools/python/spawn_showcase_actors.py -nullrhi -unattended -nosplash \
      -stdout -FullStdOutLogOutput
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'showcase_spawn_report.json')
MAP_PATH = '/Game/Maps/M_Blockout01'
PLY_MESH = '/Game/Plymouth/Plymouth_Massing.Plymouth_Massing'
WRA_MESH = '/Game/Characters/WRAITH07/WRAITH07_Mesh.WRAITH07_Mesh'
PLY_LOC = (0.0, 15000.0, 4000.0)    # 150 m north on a +40 m "harbor ridge" —
                                     # 6.4 m low-rise at 250 m sat ~1.5 deg above
                                     # horizon, fully occluded by arena walls;
                                     # ridge placement lifts the skyline to ~16 deg
WRA_OFFSET = (250.0, 0.0, 0.0)      # beside player start


def L(m):
    unreal.log('[SHOWCASE] ' + str(m))


def spawn_mesh_actor(mesh_path, loc, name):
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
    L('spawned %s at %s mesh=%s' % (name, loc, mesh.get_name()))
    return actor


def main():
    results = {'map': MAP_PATH, 'spawned': [], 'status': 'FAIL'}
    try:
        # load the game map
        try:
            unreal.EditorLevelLibrary.load_level(MAP_PATH)
        except Exception:
            sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
            sub.load_level(MAP_PATH)
        L('level loaded: %s' % unreal.EditorLevelLibrary.get_editor_world().get_name())

        # find player start
        ps_loc = unreal.Vector(0, 0, 100)
        try:
            actors = unreal.EditorLevelLibrary.get_all_level_actors()
            for a in actors:
                if isinstance(a, unreal.PlayerStart):
                    ps_loc = a.get_actor_location()
                    L('PlayerStart found at %s' % (ps_loc,))
                    break
        except Exception as e:
            L('player start scan failed: %r — using origin+100' % (e,))

        # idempotent: destroy prior showcase actors (re-runs would otherwise duplicate)
        try:
            for a in unreal.EditorLevelLibrary.get_all_level_actors():
                try:
                    lbl = a.get_actor_label()
                except Exception:
                    continue
                if lbl in ('WRAITH07_SHOWCASE', 'PLYMOUTH_MASSING', 'WRAITH07_MEGA') or lbl.startswith('WRAITH07_RING_') or lbl == 'WRAITH07_CENTER':
                    unreal.EditorLevelLibrary.destroy_actor(a)
                    L('cleaned old %s' % lbl)
        except Exception as e:
            L('cleanup scan failed: %r' % (e,))

        # WRAITH07 beside the player start
        wra_loc = (ps_loc.x + WRA_OFFSET[0], ps_loc.y + WRA_OFFSET[1], ps_loc.z)
        spawn_mesh_actor(WRA_MESH, wra_loc, 'WRAITH07_SHOWCASE')
        results['spawned'].append({'name': 'WRAITH07_SHOWCASE', 'loc': wra_loc})

        # V3: RING of 6 instances around the spawn (radius 5m) — round-start
        # frames face ONE unknown direction; the ring guarantees 1-2 figures in
        # frame at readable distance (round-017: spawn-side instance likely
        # behind camera; bot combat frames miss the center instance).
        import math as _m
        for k in range(6):
            ang = _m.radians(k * 60)
            rx = ps_loc.x + 500.0 * _m.cos(ang)
            ry = ps_loc.y + 500.0 * _m.sin(ang)
            spawn_mesh_actor(WRA_MESH, (rx, ry, 100.0), 'WRAITH07_RING_%d' % k)
            results['spawned'].append({'name': 'WRAITH07_RING_%d' % k,
                                       'loc': (round(rx, 1), round(ry, 1), 100.0)})
        # DIAGNOSTIC MEGA: 3x scale (~6m tall) 10m out at angle 0 — unmissable
        # in the spawn frame, settles the white-figure question for good:
        # colored mega = our MIC materials render (white figures = existing
        # entities); white mega = material problem is real, diagnose cook.
        mega_loc = (ps_loc.x + 1000.0, ps_loc.y, 100.0)
        mega = spawn_mesh_actor(WRA_MESH, mega_loc, 'WRAITH07_MEGA')
        try:
            mega.set_actor_scale_3d(unreal.Vector(3.0, 3.0, 3.0))
            results['spawned'].append({'name': 'WRAITH07_MEGA', 'loc': mega_loc, 'scale': 3.0})
        except Exception as e:
            L('mega scale failed: %r' % (e,))

        # Plymouth massing 1.5 km north
        spawn_mesh_actor(PLY_MESH, PLY_LOC, 'PLYMOUTH_MASSING')
        results['spawned'].append({'name': 'PLYMOUTH_MASSING', 'loc': PLY_LOC})

        # save the level
        unreal.EditorLevelLibrary.save_current_level()
        L('level saved')

        # ---- READ BACK: reload and verify the actors persisted (5.8 lesson) ----
        unreal.EditorLevelLibrary.load_level(MAP_PATH)
        actors = unreal.EditorLevelLibrary.get_all_level_actors()
        found = {'WRAITH07_SHOWCASE': None, 'PLYMOUTH_MASSING': None}
        mesh_actors = 0
        for a in actors:
            label = a.get_actor_label()
            if label in found:
                comp = a.get_component_by_class(unreal.StaticMeshComponent)
                sm = None
                try:
                    sm = comp.get_static_mesh()
                except Exception:
                    pass
                loc = a.get_actor_location()   # Vector: unpack fields, NOT tuple()
                found[label] = {'loc': (round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)),
                                'mesh': sm.get_name() if sm else '<none>'}
            if isinstance(a, unreal.StaticMeshActor):
                mesh_actors += 1
        results['readback'] = found
        results['static_mesh_actors_total'] = mesh_actors
        ok = all(v is not None for v in found.values())
        results['status'] = 'OK' if ok else 'PARTIAL'
        L('readback: %s' % json.dumps(found))
        L('static mesh actors total: %d' % mesh_actors)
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
    L('SUMMARY status=%s' % results['status'])


main()
