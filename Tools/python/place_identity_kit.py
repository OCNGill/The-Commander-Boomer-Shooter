"""place_identity_kit.py — put the Plymouth identity kit on the harbor strip (west).

West of the arena wall (x=-2000) lies the harbor water plane (phase2 leg). This
script builds the shoreline: a dirt ground pad, then places the five kitbash
identity pieces (lighthouse landmark, dock sections, seawall courses, fish shack,
props tray) with CC0 district materials (phase1 palette — real textures, unlike
the FBX-embedded material refs whose textures were not imported).

KEEP doctrine: no existing actor touched; all new actors are IDN_/BO_ prefixed
and idempotent (label guards). Saves once, then asserts in-process; a separate
fresh-process verify (verify_identity_place.py) is the readback of record.

Coordinates measured against: west wall x=-2000 (BO_Wall_W), quay x=-2150
(BO_Anchor_Quay_W), water plane x=-6200..-2000 at z=-40 (BO_Water_Harbor).
Kit scale: Blender meters -> UE cm via FBX_SCALE_ALL (lighthouse ~15m = 1500uu).
"""
import os
import json
import time
import unreal

PROJ = unreal.SystemLibrary.get_project_directory()
MAP = '/Game/Maps/M_Blockout01'
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'identity_place_report.json')
IDENTITY_MESH_DIR = '/Game/Plymouth/Identity'

PLANE = '/Engine/BasicShapes/Plane.Plane'
M_DIRT = '/Game/Plymouth/Materials/M_MAT_ground_dirt'

# (label, mesh_name_in_identity_dir, loc, scale_override, yaw, material, fallback_mesh)
# scale None = import-time scale (FBX_SCALE_ALL, meters->cm)
PLACEMENTS = [
    ('IDN_Shore_Pad', None, (-2900, 0, -20), (16.0, 42.0, 1.0), 0.0, M_DIRT, PLANE),
    ('IDN_Lighthouse', 'IDN_Lighthouse', (-3300, 1600, -20), None, 0.0,
     '/Game/Plymouth/Materials/M_MAT_building_plaster', PLANE),
    ('IDN_Dock_A', 'IDN_Dock', (-2600, -900, -20), None, 0.0,
     '/Game/Plymouth/Materials/M_MAT_building_wood', PLANE),
    ('IDN_Dock_B', 'IDN_Dock', (-2600, 100, -20), None, 0.0,
     '/Game/Plymouth/Materials/M_MAT_building_wood', PLANE),
    ('IDN_Dock_C', 'IDN_Dock', (-3050, -400, -20), None, 90.0,
     '/Game/Plymouth/Materials/M_MAT_building_wood', PLANE),
    ('IDN_Seawall_N', 'IDN_Seawall', (-2350, 900, -20), None, 90.0,
     '/Game/Plymouth/Materials/M_MAT_seawall_mossy', PLANE),
    ('IDN_Seawall_S', 'IDN_Seawall', (-2350, -1400, -20), None, 90.0,
     '/Game/Plymouth/Materials/M_MAT_seawall_mossy', PLANE),
    ('IDN_FishShack', 'IDN_FishShack', (-2950, -1650, -20), None, 90.0,
     '/Game/Plymouth/Materials/M_MAT_building_wood', PLANE),
    ('IDN_Props_Tray', 'IDN_Props', (-2450, -450, -20), None, 0.0,
     '/Game/Plymouth/Materials/M_MAT_building_wood', PLANE),
]


def L(m):
    unreal.log('[IDNPLACE] ' + str(m))


out = {'placed': [], 'skipped': [], 'errors': [], 'saved': False, 'status': 'FAIL'}
try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    L('map load requested: %s' % MAP)
    time.sleep(4.0)
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = sub.get_all_level_actors()
    L('actors after load: %d' % len(actors))
    if len(actors) < 50:
        raise SystemExit('actor count suspiciously low — wrong world?')

    labels = {a.get_actor_label(): a for a in actors
              if a.get_actor_label()}

    for (label, mesh_name, loc, scale, yaw, mat_path, mesh_fallback) in PLACEMENTS:
        if label in labels:
            out['skipped'].append(label)
            L('skip (already present) %s' % label)
            continue
        mesh_path = mesh_fallback
        if mesh_name:
            cand = '%s/%s' % (IDENTITY_MESH_DIR, mesh_name)
            if unreal.EditorAssetLibrary.does_asset_exist(cand):
                mesh_path = cand
            else:
                L('WARN identity mesh %s not found — falling back to Plane' % cand)
        mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
        if not mesh:
            out['errors'].append({'label': label, 'error': 'mesh load fail %s' % mesh_path})
            L('MESH FAIL %s' % label)
            continue
        a = sub.spawn_actor_from_class(
            unreal.StaticMeshActor, unreal.Vector(*loc),
            unreal.Rotator(yaw=yaw))
        if not a:
            out['errors'].append({'label': label, 'error': 'spawn NULL'})
            L('SPAWN FAIL %s' % label)
            continue
        try:
            a.static_mesh_component.set_static_mesh(mesh)
        except Exception as e:
            out['errors'].append({'label': label, 'error': repr(e)})
            L('MESH ASSIGN FAIL %s %r' % (label, e))
            continue
        if scale:
            a.set_actor_scale3d(unreal.Vector(*scale))
        a.set_actor_label(label)
        mat = unreal.EditorAssetLibrary.load_asset(mat_path)
        if mat:
            try:
                a.static_mesh_component.set_material(0, mat)
            except Exception as e:
                L('MAT FAIL %s %r' % (label, e))
        labels[label] = a
        out['placed'].append({'label': label, 'loc': list(loc), 'mesh': mesh_path,
                              'mat': mat_path})
        L('placed %s loc=%s mesh=%s mat=%s' % (label, loc, mesh_path, mat_path))

    try:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        out['saved'] = True
        L('save_dirty_packages OK')
    except Exception as e:
        out['save_err'] = repr(e)
        L('SAVE FAIL %r' % e)

    # in-process assert
    sub2 = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    found = [a.get_actor_label() for a in sub2.get_all_level_actors()
             if a.get_actor_label().startswith(('IDN_',))]
    expected = [p[0] for p in PLACEMENTS]
    missing = [e for e in expected if e not in found]
    out['idn_found'] = sorted(found)
    out['missing'] = missing
    out['status'] = 'OK' if (out['saved'] and not missing and not out['errors']) else 'PARTIAL'
    L('RESULT placed=%d skipped=%d errors=%d idn_found=%d missing=%s saved=%s status=%s'
      % (len(out['placed']), len(out['skipped']), len(out['errors']),
         len(found), missing, out['saved'], out['status']))
except Exception as e:
    out['error'] = repr(e)
    L('FATAL %r' % e)

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as f:
        json.dump(out, f, indent=2)
    L('report written %s' % REPORT)
except Exception as e:
    L('report write fail %r' % e)
