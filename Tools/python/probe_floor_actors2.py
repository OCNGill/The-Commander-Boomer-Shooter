"""probe_floor_actors2.py — full actor+mesh inventory (mesh=null gap fix)
+ StaticMeshDescription UV-channel audit.

Probe-3 gaps: every actor reported mesh=null (both component accessors failed
silently) and no UV state was read. This round logs RAW accessor results
(repr of every attempt, errors included) for all 73 actors, then audits the
UV channels of every mesh used by an M_MAT_road actor via
StaticMeshDescription.get + dir()-inventory (no API guessing).

Discriminators:
  (a) visible ground surface != BO_Floor actors  -> full inventory shows all surfaces
  (b) degenerate/missing UV0 on the floor mesh   -> UV audit shows channel count/range
  (c) else -> cook/render side (pak extraction / clean cook next)

Report: Docs/generated/probe_floor_actors2.json
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'probe_floor_actors2.json')
MAP_PATH = '/Game/Maps/M_Blockout01'

out = {'actors': [], 'mesh_audits': {}}
try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    out['actor_total'] = len(actors)

    road_meshes = set()
    for a in actors:
        try:
            name = a.get_name()
        except Exception:
            name = 'ERR'
        rec = {'name': name}
        try:
            loc = a.get_actor_location()
            rec['loc'] = [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)]
        except Exception:
            pass
        # --- mesh access: log EVERY accessor attempt raw
        mesh_name = None
        attempts = {}
        try:
            c = a.static_mesh_component
            attempts['prop'] = repr(c)[:100]
            if c is not None:
                sm = c.get_static_mesh()
                attempts['prop_mesh'] = sm.get_name() if sm else 'None'
                if sm:
                    mesh_name = sm.get_name()
        except Exception as e:
            attempts['prop'] = 'ERR %r' % (str(e)[:80],)
        if mesh_name is None:
            try:
                c2 = a.get_component_by_class(unreal.StaticMeshComponent)
                attempts['gcc'] = repr(c2)[:100]
                if c2 is not None:
                    sm = c2.get_static_mesh()
                    mesh_name = sm.get_name() if sm else None
            except Exception as e:
                attempts['gcc'] = 'ERR %r' % (str(e)[:80],)
        rec['mesh'] = mesh_name
        rec['mesh_attempts'] = attempts
        # --- materials (slots 0..3)
        mats = []
        comp = None
        try:
            comp = a.static_mesh_component
        except Exception:
            pass
        if comp is None:
            try:
                comp = a.get_component_by_class(unreal.StaticMeshComponent)
            except Exception:
                pass
        if comp is not None:
            for idx in range(4):
                try:
                    m = comp.get_material(idx)
                    if m:
                        mats.append(m.get_name())
                    else:
                        break
                except Exception:
                    break
        rec['materials'] = mats
        if any(x == 'M_MAT_road' for x in mats):
            road_meshes.add(mesh_name or 'UNKNOWN')
        out['actors'].append(rec)

    out['road_meshes'] = sorted(road_meshes)

    # --- UV audit for each road mesh (inventory-driven)
    def uv_audit(asset_path):
        res = {}
        try:
            mesh = unreal.EditorAssetLibrary.load_asset(asset_path)
            if mesh is None:
                res['note'] = 'load None at %s' % asset_path
                return res
            res['class'] = mesh.get_class().get_name()
            desc = mesh.get_static_mesh_description()
            res['desc_type'] = type(desc).__name__ if desc else 'None'
            if desc is None:
                return res
            uv_attrs = [x for x in dir(desc) if 'uv' in x.lower() and not x.startswith('_')]
            res['uv_attrs'] = uv_attrs
            for meth in uv_attrs:
                fn = getattr(desc, meth, None)
                if not callable(fn):
                    continue
                try:
                    res[meth] = str(fn())[:150]
                except TypeError:
                    try:
                        res[meth] = str(fn(0))[:150]
                    except Exception as e2:
                        res[meth] = 'ERR2 %r' % (str(e2)[:80],)
                except Exception as e:
                    res[meth] = 'ERR %r' % (str(e)[:80],)
        except Exception as e:
            res['fatal'] = repr(e)[:150]
        return res

    for mn in road_meshes:
        if mn == 'UNKNOWN':
            continue
        # candidate asset paths for the mesh name
        for cand in ('/Game/Environment/PLY/' + mn,
                     '/Game/Plymouth/Meshes/' + mn,
                     '/Game/Meshes/' + mn,
                     '/Game/Environment/' + mn):
            probe = unreal.EditorAssetLibrary.does_asset_exist(cand)
            if probe:
                out['mesh_audits'][mn] = uv_audit(cand)
                out['mesh_audits'][mn]['path'] = cand
                break
        else:
            out['mesh_audits'][mn] = {'note': 'asset path not found among candidates'}
except Exception as e:
    out['fatal'] = repr(e)
    traceback.print_exc()

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as fh:
        json.dump(out, fh, indent=1)
    unreal.log('[PROBEFA2] report=%s actors=%d road_meshes=%s' % (
        REPORT, len(out.get('actors', [])), out.get('road_meshes')))
except Exception as e:
    unreal.log('[PROBEFA2] report write failed: %r' % (e,))
unreal.log('[PROBEFA2_DONE]')
