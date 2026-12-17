"""dump_mega_labels.py — decisive: load map fresh, count actors, dump WRAITH/MEGA labels + positions."""
import unreal, os, json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'mega_label_dump.json')
MAP = '/Game/Maps/M_Blockout01'

out = {'load': '<none>', 'total_actors': -1, 'wraith_labels': [], 'status': 'FAIL'}
try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
        out['load'] = 'EditorLevelLibrary'
    except Exception as e1:
        try:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
            out['load'] = 'LevelEditorSubsystem'
        except Exception as e2:
            out['load'] = '<both-failed:%r|%r>' % (e1, e2)
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    out['total_actors'] = len(actors)
    for a in actors:
        try:
            lbl = a.get_actor_label()
        except Exception:
            continue
        if 'WRAITH' in lbl.upper() or 'MEGA' in lbl.upper():
            try:
                loc = a.get_actor_location()
                try:
                    pos = [round(loc.x), round(loc.y), round(loc.z)]
                except Exception:
                    pos = [round(loc.X), round(loc.Y), round(loc.Z)]
            except Exception as e:
                pos = '<err:%r>' % (e,)
            out['wraith_labels'].append({'label': lbl, 'pos': pos})
    n = len(out['wraith_labels'])
    outside = sum(1 for w in out['wraith_labels']
                  if isinstance(w['pos'], list) and len(w['pos']) == 3
                  and (w['pos'][0]**2 + w['pos'][1]**2) ** 0.5 > 2500 and abs(w['pos'][2]) < 50)
    out['outside_count'] = outside
    out['status'] = 'OK' if (n >= 6 and outside >= 5) else ('EMPTY' if n == 0 else 'PARTIAL')
except Exception as e:
    out['error'] = repr(e)

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
unreal.log('[MEGADUMP] %s' % json.dumps(out))
unreal.log('MEGADUMP_DONE status=%s' % out['status'])