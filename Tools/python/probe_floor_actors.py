"""probe_floor_actors.py — actor-level floor audit + Cube_PlyFloor UV-channel probe.

Context: M_MAT_road graph VERIFIED-CONNECTED (BaseColor<-TextureSample_2<-
T_dist_asphalt_03_diff, 64x UVFix chain, probe_mat_basecolor2.json), texture
assets healthy (3.7MB), bot teleports all at Z=141.15 (standing on a surface
throughout), yet packaged frames read a BRIGHT TAN FLAT ground (207,186,173)
instead of asphalt gray. Remaining discriminators:
  (a) the visible ground surface is NOT a BO_Floor_* actor with M_MAT_road
  (b) Cube_PlyFloor UV channel degenerate/missing -> constant UV -> single-
      texel flat read (any color)
  (c) stale cook (pak-side check runs separately)

This probe loads M_Blockout01 in the commandlet, audits every floor-ish actor
(name/mesh/materials/position), and dumps the mesh UV-channel state for
Cube_PlyFloor via inventory-driven API discovery (dir() filters, try/except —
no guessing). Report: Docs/generated/probe_floor_actors.json
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'probe_floor_actors.json')
MAP_PATH = '/Game/Maps/M_Blockout01'

out = {'actors': [], 'mesh_uv': {}}
try:
    # ---- load the map (commandlet context has no active level by default)
    loaded = False
    for loader in ('EditorLoadingAndSavingUtils', 'EditorLevelLibrary'):
        mod = getattr(unreal, loader, None)
        if mod is None:
            continue
        for fname in ('load_map', 'load_level', 'open_level'):
            fn = getattr(mod, fname, None)
            if not callable(fn):
                continue
            try:
                fn(MAP_PATH)
                out['map_loaded_via'] = '%s.%s' % (loader, fname)
                loaded = True
                break
            except Exception as e:
                out.setdefault('map_load_attempts', []).append(
                    '%s.%s: %r' % (loader, fname, str(e)[:100]))
        if loaded:
            break
    if not loaded:
        out['map_note'] = 'no loader worked; auditing whatever level is active'

    # ---- actor audit
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    out['actor_total'] = len(actors)
    KEYWORDS = ('floor', 'ground', 'pit', 'plane', 'blockout', 'ply', 'road', 'terrain')
    for a in actors:
        try:
            name = a.get_fName().toString() if hasattr(a, 'get_fName') else str(a.name)
        except Exception:
            try:
                name = a.get_name()
            except Exception:
                name = 'ERR'
        low = name.lower()
        cls = ''
        try:
            cls = a.get_class().get_name()
        except Exception:
            pass
        rec = {'name': name, 'class': cls}
        # position
        try:
            loc = a.get_actor_location()
            rec['loc'] = [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)]
        except Exception:
            pass
        # mesh + materials (inventory-driven)
        mesh_name = None
        mats = []
        try:
            comp = None
            for meth in ('get_component_by_class',):
                fn = getattr(a, meth, None)
                if callable(fn):
                    try:
                        comp = fn(unreal.StaticMeshComponent)
                        break
                    except Exception:
                        pass
            if comp is None:
                comp = getattr(a, 'static_mesh_component', None)
            if comp is not None:
                try:
                    sm = comp.get_static_mesh()
                    mesh_name = sm.get_name() if sm else None
                except Exception:
                    pass
                for idx in range(4):
                    try:
                        m = comp.get_material(idx)
                        if m:
                            mats.append(m.get_name())
                        else:
                            break
                    except Exception:
                        break
        except Exception as e:
            rec['mesh_probe_fail'] = repr(e)[:80]
        rec['mesh'] = mesh_name
        rec['materials'] = mats
        hit = any(k in low for k in KEYWORDS) or any(
            k in (mesh_name or '').lower() for k in KEYWORDS) or any(
            'road' in (m or '').lower() or 'ground' in (m or '').lower() for m in mats)
        if hit:
            out['actors'].append(rec)
        # UV probe target
        if mesh_name and 'PlyFloor' in mesh_name:
            out['uv_target'] = mesh_name

    # ---- Cube_PlyFloor UV-channel probe (inventory-driven)
    try:
        mesh = unreal.EditorAssetLibrary.load_asset('/Game/Plymouth/Meshes/Cube_PlyFloor')
        if mesh is None:
            # try common locations
            for cand in ('/Game/Meshes/Cube_PlyFloor', '/Game/Environment/PLY/Cube_PlyFloor',
                         '/Game/Plymouth/Cube_PlyFloor'):
                mesh = unreal.EditorAssetLibrary.load_asset(cand)
                if mesh:
                    out['uv_target_path'] = cand
                    break
        if mesh is None:
            out['mesh_uv']['note'] = 'Cube_PlyFloor not found at probed paths'
        else:
            out['mesh_uv']['class'] = mesh.get_class().get_name()
            uv_attrs = [a for a in dir(mesh) if 'uv' in a.lower() and not a.startswith('_')]
            out['mesh_uv']['uv_attrs'] = uv_attrs
            desc_attrs = [a for a in dir(mesh) if 'description' in a.lower() and not a.startswith('_')]
            out['mesh_uv']['desc_attrs'] = desc_attrs[:10]
            for meth in uv_attrs:
                fn = getattr(mesh, meth, None)
                if not callable(fn):
                    continue
                try:
                    r = fn()
                    out['mesh_uv'][meth] = str(r)[:200]
                except Exception as e:
                    out['mesh_uv'][meth] = 'ERR %r' % (str(e)[:100],)
    except Exception as e:
        out['mesh_uv']['fatal'] = repr(e)[:200]
except Exception as e:
    out['fatal'] = repr(e)
    traceback.print_exc()

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as fh:
        json.dump(out, fh, indent=1)
    unreal.log('[PROBEFA] report=%s actors=%s uv=%s' % (
        REPORT, len(out.get('actors', [])), out.get('mesh_uv', {}).get('uv_attrs')))
except Exception as e:
    unreal.log('[PROBEFA] report write failed: %r' % (e,))
unreal.log('[PROBEFA_DONE]')
