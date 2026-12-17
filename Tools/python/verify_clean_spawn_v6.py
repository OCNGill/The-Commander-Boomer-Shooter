"""READ-ONLY verify of the clean+spawn v6 map state. No saves.

Read path ground truth (NOTES lesson): comp.get_static_mesh() does NOT exist
in 5.8 python; the proven reader is actor.get_editor_property('static_mesh').
Scale reader: get_actor_scale3d() (proven by dump_level_transforms + ENC era).
"""
import unreal
import os
import json

MAP_PATH = '/Game/Maps/M_Blockout01'
PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'verify_v6_report.json')


def L(m):
    unreal.log('[VERIFY6] ' + str(m))


def main():
    out = {'map': MAP_PATH, 'actors': [], 'status': 'FAIL'}
    try:
        try:
            unreal.EditorLevelLibrary.load_level(MAP_PATH)
        except Exception:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
        actors = unreal.EditorLevelLibrary.get_all_level_actors()
        L('loaded; actors=%d' % len(actors))
        megas = []
        contaminants = []
        for a in actors:
            try:
                lbl = a.get_actor_label()
            except Exception:
                continue
            rec = {'label': lbl, 'class': ''}
            try:
                rec['class'] = a.get_class().get_name()
            except Exception:
                pass
            try:
                sc = a.get_actor_scale3d()
                rec['scale'] = [round(float(sc.x), 2), round(float(sc.y), 2), round(float(sc.z), 2)]
            except Exception:
                rec['scale'] = None
            mesh_name = ''
            try:
                sm = a.get_editor_property('static_mesh')
                if sm is not None:
                    mesh_name = sm.get_name()
            except Exception:
                pass
            rec['mesh'] = mesh_name
            out['actors'].append(rec)
            if lbl.startswith('WRAITH07_MEGA'):
                megas.append(rec)
            if lbl.startswith('ENC_') or lbl.startswith('WP_') or lbl in ('PU_KeyGreen_PillarTop', 'PU_KeyRed_Pit'):
                contaminants.append(lbl)
        out['megas'] = megas
        out['contaminants'] = contaminants
        out['total'] = len(out['actors'])
        scale_ok = len(megas) == 6 and all(abs(m['scale'][0] - 3.0) < 0.01 for m in megas if m.get('scale'))
        mesh_ok = all(m.get('mesh') == 'WRAITH07_Mesh' for m in megas)
        clean_ok = len(contaminants) == 0
        out['scale_ok'] = scale_ok
        out['mesh_ok'] = mesh_ok
        out['clean_ok'] = clean_ok
        out['status'] = 'OK' if (scale_ok and mesh_ok and clean_ok) else 'PARTIAL'
        L('megas=%d scale_ok=%s mesh_ok=%s clean_ok=%s -> %s' % (len(megas), scale_ok, mesh_ok, clean_ok, out['status']))
    except Exception as e:
        out['error'] = repr(e)
        L('FAIL %r' % (e,))
    try:
        with open(REPORT, 'w') as fh:
            json.dump(out, fh, indent=1)
        L('report written')
    except Exception as e:
        L('report write failed %r' % (e,))
    L('VERIFY6_DONE status=%s' % out['status'])


main()