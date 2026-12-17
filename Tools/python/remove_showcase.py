"""remove_showcase.py — destroy WRAITH07_SHOWCASE from M_Blockout01 and save.

Round-027 forensics: a white WRAITH07-profile figure (~2m, rifle-like weapon,
base platform) dominates close frames near the spawn while the editor state
reads healthy (density mesh + Bulwark MICs). The 6 megas (3x, 10m ring) are
the real WRAITH-07 showcase; the 2m showcase beside the player start is
redundant clutter AND the prime suspect for the white figure. Removing it
doubles as the diagnostic: if a white figure persists in round-028 frames it
is NOT the showcase, and its position relative to the (now absent) showcase
triangulates it.
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'remove_showcase_report.json')
MAP = '/Game/Maps/M_Blockout01'
TARGET = 'WRAITH07_SHOWCASE'

out = {'destroyed': [], 'status': 'FAIL'}
try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        try:
            if a.get_actor_label() == TARGET:
                unreal.EditorLevelLibrary.destroy_actor(a)
                out['destroyed'].append(TARGET)
        except Exception as e:
            out.setdefault('errors', []).append(repr(e))
    saved = unreal.EditorLevelLibrary.save_current_level()
    out['save'] = str(saved)
    # fresh readback
    remaining = []
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        try:
            if a.get_actor_label() == TARGET:
                remaining.append(TARGET)
        except Exception:
            pass
    out['remaining'] = remaining
    out['status'] = 'OK' if (out['destroyed'] and not remaining and saved != 'False') else 'PARTIAL'
except Exception as e:
    out['error'] = repr(e)
    unreal.log(traceback.format_exc())

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
unreal.log('[SHOWCASE-RM] %s' % json.dumps(out))
unreal.log('SHOWCASE_RM_DONE status=%s' % out['status'])