"""probe_floor_meshuv.py — the decisive mesh-UV audit (correct accessor).

Probe-4 root cause of ITS OWN failure: UE 5.8 Python exposes StaticMeshComponent's
mesh as the `static_mesh` PROPERTY (no get_static_mesh method). The floor actors
DO have components + M_MAT_road; the mesh read was never attempted correctly.

This probe: every StaticMeshActor -> comp.static_mesh -> mesh name + material;
then for each unique mesh: get_static_mesh_description() -> dir() UV-attribute
inventory -> call every UV method (0-arg then 0-index forms), logging results.

Verdict logic:
  - mesh NULL on road actors        -> actors render nothing (contradicted by pixels; would be shocking)
  - UV attrs empty / count 0        -> mesh has NO UV channel -> constant UV -> single-texel flat read = ROOT CAUSE
  - UV count >0                     -> mesh side clean -> cook/render side next (pak extract / clean cook)

Report: Docs/generated/probe_floor_meshuv.json
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'probe_floor_meshuv.json')
MAP_PATH = '/Game/Maps/M_Blockout01'

out = {'meshes': {}, 'null_mesh_actors': [], 'err': []}
try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    out['actor_total'] = len(actors)

    for a in actors:
        try:
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
        except Exception as e:
            out['err'].append('%s gcc: %r' % (a.get_name(), str(e)[:60]))
            continue
        if comp is None:
            continue
        try:
            sm = comp.static_mesh
        except Exception as e:
            out['err'].append('%s static_mesh: %r' % (a.get_name(), str(e)[:60]))
            continue
        name = a.get_name()
        mat = ''
        try:
            m0 = comp.get_material(0)
            mat = m0.get_name() if m0 else ''
        except Exception:
            pass
        if sm is None:
            out['null_mesh_actors'].append({'actor': name, 'mat': mat})
            continue
        mname = sm.get_name()
        rec = out['meshes'].setdefault(mname, {'count': 0, 'actors': [], 'mat': mat, 'uv': None})
        rec['count'] += 1
        if len(rec['actors']) < 4:
            rec['actors'].append(name)
        if rec['uv'] is None:
            try:
                desc = sm.get_static_mesh_description()
                if desc is None:
                    rec['uv'] = 'DESC_NONE'
                else:
                    uv_attrs = [x for x in dir(desc) if 'uv' in x.lower() and not x.startswith('_')]
                    rec['uv_attrs'] = uv_attrs
                    uvr = {}
                    for meth in uv_attrs:
                        fn = getattr(desc, meth, None)
                        if not callable(fn):
                            continue
                        try:
                            uvr[meth] = str(fn())[:120]
                        except TypeError:
                            try:
                                uvr[meth] = str(fn(0))[:120]
                            except Exception as e2:
                                uvr[meth] = 'ERR2 %r' % (str(e2)[:60],)
                        except Exception as e:
                            uvr[meth] = 'ERR %r' % (str(e)[:60],)
                    rec['uv'] = uvr if uvr else 'NO_UV_METHODS_FOUND'
                    # vertex count context
                    try:
                        rec['verts'] = str(desc.get_num_vertices())[:40]
                    except Exception:
                        pass
            except Exception as e:
                rec['uv'] = 'DESC-FAIL %r' % (str(e)[:100],)
except Exception as e:
    out['fatal'] = repr(e)
    traceback.print_exc()

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as fh:
        json.dump(out, fh, indent=1)
    unreal.log('[PROBEFA3] report=%s meshes=%d null=%d' % (
        REPORT, len(out.get('meshes', {})), len(out.get('null_mesh_actors', []))))
except Exception as e:
    unreal.log('[PROBEFA3] report write failed: %r' % (e,))
unreal.log('[PROBEFA3_DONE]')
