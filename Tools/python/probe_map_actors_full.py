"""probe_map_actors_full.py — dump EVERY actor in M_Blockout01: label, class,
mesh, scale, location, material overrides. Round-027 forensics: a white
WRAITH07-profile figure (~2m, base platform, rifle-like weapon) appears close
to the bot while the 3x megas (same density mesh) render COLORED in the same
package. Same mesh + different render => actor-level state. This finds it.
"""
import unreal
import os
import json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'map_actors_full.json')
MAP = '/Game/Maps/M_Blockout01'

out = {'actors': [], 'count': 0}
try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        try:
            lbl = a.get_actor_label()
        except Exception:
            lbl = '?'
        row = {'label': lbl, 'class': a.get_class().get_name() if hasattr(a, 'get_class') else '?'}
        try:
            loc = a.get_actor_location()
            row['loc'] = [round(float(loc.x)), round(float(loc.y)), round(float(loc.z))]
        except Exception:
            pass
        try:
            sc = a.get_actor_scale3d()
            row['scale'] = [round(float(sc.x), 2), round(float(sc.y), 2), round(float(sc.z), 2)]
        except Exception:
            pass
        comp = None
        try:
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
        except Exception:
            pass
        if comp is None:
            try:
                comp = a.static_mesh_component
            except Exception:
                comp = None
        if comp is not None:
            try:
                m = comp.get_editor_property('static_mesh')
                row['mesh'] = m.get_name() if m else '<none>'
            except Exception:
                row['mesh'] = '<unreadable>'
            try:
                n = comp.get_num_materials()
                row['num_mats'] = int(n)
            except Exception:
                pass
            try:
                ov = comp.get_material(0)
                row['mat0'] = ov.get_name() if ov else '<none>'
            except Exception:
                pass
            try:
                vis = comp.is_visible()
                row['visible'] = bool(vis)
            except Exception:
                pass
        out['actors'].append(row)
    out['count'] = len(out['actors'])
except Exception as e:
    out['error'] = repr(e)

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
# log a compact summary
for r in out['actors']:
    unreal.log('[MAPACTOR] %s | %s | mesh=%s | scale=%s | loc=%s' % (
        r.get('label'), r.get('class'), r.get('mesh', '-'), r.get('scale', '-'), r.get('loc', '-')))
unreal.log('MAPACTORS_DONE count=%d' % out['count'])