"""probe_floor_meshuv2.py — UV audit with the CORRECT signature:
get_static_mesh_description(lod_index). Probe-5 failed on all meshes with
"required argument 'lod_index' (pos 1) not found".

Targets: Cube_PlyFloor (the 10 M_MAT_road floor actors) + engine Cube as a
CONTROL (a known-good UV reference). Logs the FULL desc attribute inventory
(not just 'uv'-filtered — UV methods may hide under other names) + calls
every attribute that looks UV/vertex related.

Report: Docs/generated/probe_floor_meshuv2.json
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'probe_floor_meshuv2.json')
MAP_PATH = '/Game/Maps/M_Blockout01'
TARGETS = ('Cube_PlyFloor', 'Cube')

out = {'meshes': {}}
try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)
    actors = unreal.EditorLevelLibrary.get_all_level_actors()

    seen = set()
    for a in actors:
        try:
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
            if comp is None:
                continue
            sm = comp.static_mesh
            if sm is None:
                continue
            mname = sm.get_name()
        except Exception:
            continue
        if mname not in TARGETS or mname in seen:
            continue
        seen.add(mname)
        rec = {'actor': a.get_name()}
        try:
            desc = sm.get_static_mesh_description(0)
            rec['desc_type'] = type(desc).__name__ if desc else 'None'
            if desc is not None:
                attrs = [x for x in dir(desc) if not x.startswith('_')]
                rec['desc_attr_count'] = len(attrs)
                # UV-ish + vertex-ish attributes (broad net, evidence over filtering)
                interesting = [x for x in attrs
                               if any(k in x.lower() for k in ('uv', 'vertex', 'tangent', 'statmesh'))]
                rec['interesting_attrs'] = interesting[:40]
                calls = {}
                for meth in interesting:
                    fn = getattr(desc, meth, None)
                    if not callable(fn):
                        continue
                    try:
                        calls[meth] = str(fn())[:100]
                    except TypeError:
                        try:
                            calls[meth] = str(fn(0))[:100]
                        except Exception as e2:
                            calls[meth] = 'ERR2 %r' % (str(e2)[:60],)
                    except Exception as e:
                        calls[meth] = 'ERR %r' % (str(e)[:60],)
                rec['calls'] = calls
        except Exception as e:
            rec['desc_fail'] = repr(e)[:150]
        out['meshes'][mname] = rec
        if len(out['meshes']) >= len(TARGETS):
            break
except Exception as e:
    out['fatal'] = repr(e)
    traceback.print_exc()

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as fh:
        json.dump(out, fh, indent=1)
    unreal.log('[PROBEFA4] report=%s meshes=%s' % (REPORT, list(out.get('meshes', {}).keys())))
except Exception as e:
    unreal.log('[PROBEFA4] report write failed: %r' % (e,))
unreal.log('[PROBEFA4_DONE]')
