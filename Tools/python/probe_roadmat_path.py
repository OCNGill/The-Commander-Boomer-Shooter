# probe_roadmat_path.py — WHO FEEDS THE VISIBLE GROUND? (fleece-dry follow-up)
#
# The SCALE=0.0 fleece test came back DRY even after a full -clean cook: the
# rendered ground still shows streaks, so the visible ground is NOT sampling the
# M_MAT_road graph we edit/save at /Game/Plymouth/Materials/M_MAT_road.
# Two surviving hypotheses:
#   (A) duplicate material — the map's ground slots point at a DIFFERENT
#       M_MAT_road package (the Arts-vs-Plymouth path war never got a registry
#       scan; if /Game/Arts/Materials/M_MAT_road exists and the map references
#       it, every edit landed on the wrong twin).
#   (B) the BaseColor feed does not run through the 8 texture samples we wired.
#
# This probe dumps: (1) every ground-band actor (|z|<60, |x|,|y|<2000) with its
# mesh path and the FULL object path of every material slot; (2) a registry scan
# of every asset whose name contains 'road' or 'mat_road' under /Game/ (any
# package); (3) any actor whose name suggests a floor/ground/plane. Read-only.
import json
import os

import unreal

REPORT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Docs',
    'generated', 'probe_roadmat_path.json')

out = {'steps': []}
try:
    # --- load the map (proven lane: EditorLoadingAndSavingUtils.load_map) ---
    map_path = '/Game/Maps/M_Blockout01'
    ok = unreal.EditorLoadingAndSavingUtils.load_map(map_path)
    out['steps'].append('load_map %s -> %s' % (map_path, ok))

    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = eas.get_all_level_actors()
    out['actor_total'] = len(actors)

    # --- (1) ground-band actors + full material slot paths ---
    ground = []
    floor_named = []
    for a in actors:
        if a is None:
            continue
        cls = a.get_class().get_name()
        name = a.get_actor_label() or a.get_name()
        low = name.lower()
        try:
            loc = a.get_actor_location()
        except Exception:
            loc = None
        if any(k in low for k in ('floor', 'ground', 'plane', 'slab', 'ply')):
            floor_named.append({'name': name, 'class': cls,
                                'loc': [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)] if loc else None})
        if cls != 'StaticMeshActor' or loc is None:
            continue
        if abs(loc.z) > 60 or abs(loc.x) > 2000 or abs(loc.y) > 2000:
            continue
        smcomp = None
        try:
            fn = getattr(a, 'get_component_by_class', None)
            if callable(fn):
                smcomp = fn(unreal.StaticMeshComponent)
        except Exception:
            smcomp = None
        if smcomp is None:
            smcomp = getattr(a, 'static_mesh_component', None)
        if smcomp is None:
            continue
        mesh_path = None
        try:
            mesh_obj = smcomp.get_static_mesh()
            if mesh_obj:
                mesh_path = mesh_obj.get_path_name()
        except Exception:
            pass
        mats = []
        try:
            n = smcomp.get_num_materials()
        except Exception:
            n = 4
        for i in range(int(n)):
            try:
                m = smcomp.get_material(i)
                if m is None:
                    break
                try:
                    mats.append(m.get_path_name())
                except Exception:
                    mats.append(m.get_name())
            except Exception:
                break
        ground.append({'name': name, 'loc': [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)],
                       'mesh': mesh_path, 'mats': mats})
    out['ground_actors'] = ground
    out['ground_count'] = len(ground)
    out['floor_named_actors'] = floor_named

    # --- material path census across ground actors ---
    census = {}
    for g in ground:
        for m in g['mats']:
            census[m] = census.get(m, 0) + 1
    out['material_census'] = census

    # --- (2) registry scan: every asset with 'road' in the name, any package ---
    road_assets = []
    try:
        all_assets = unreal.EditorAssetLibrary.list_assets('/Game/', recursive=True)
        for pkg in all_assets:
            base = pkg.split('/')[-1].lower()
            if 'road' in base or 'mat_road' in base:
                road_assets.append(pkg)
    except Exception as e:
        out['scan_err'] = str(e)
    out['road_assets'] = road_assets

    # --- (3) explicit existence checks on candidate twin paths ---
    candidates = [
        '/Game/Plymouth/Materials/M_MAT_road',
        '/Game/Arts/Materials/M_MAT_road',
        '/Game/Environment/PLY/M_MAT_road',
        '/Game/Environment/Materials/M_MAT_road',
        '/Game/Plymouth/Materials/M_MAT_road_instance',
        '/Game/Plymouth/Materials/M_MAT_ground_dirt',
    ]
    exists = {}
    for c in candidates:
        try:
            exists[c] = bool(unreal.EditorAssetLibrary.does_asset_exist(c))
        except Exception as e:
            exists[c] = 'ERR %s' % e
    out['candidate_exists'] = exists

    out['status'] = 'OK'
except Exception as e:  # noqa: BLE001
    import traceback
    out['status'] = 'FAIL'
    out['fatal'] = '%s: %s' % (type(e).__name__, e)
    out['trace'] = traceback.format_exc()

path = os.path.normpath(REPORT)
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1)
unreal.log('[PROBEROADMAT] status=%s ground=%d road_assets=%d report=%s'
           % (out.get('status'), out.get('ground_count', -1),
              len(out.get('road_assets', [])), path))
print('[PROBEROADMAT_DONE]', out.get('status'))
