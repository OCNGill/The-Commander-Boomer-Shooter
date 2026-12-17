"""fix_pillar_pit_mats.py — round-042 craft pass: kill the district's
default-material defects. BO_Pillar_Center renders DefaultMaterial (gray) and
BO_PitFloor/PitRim_* render WorldGridMaterial (checker) — both flagged as
greybox-craft eyesores. Assign the district's REAL materials (pillar -> brick
M_MAT_wall_0, pit -> asphalt M_MAT_road), save, verify readback.

Materials are proven (actor dump: BO_Wall_* already mat0=M_MAT_wall_0,
BO_Floor_* mat0=M_MAT_road)."""
import unreal, os, json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'pillar_pit_matfix.json')
MAP = '/Game/Maps/M_Blockout01'

FIXES = {
    'BO_Pillar_Center': '/Game/Plymouth/Materials/M_MAT_wall_0',
    'BO_PitFloor': '/Game/Plymouth/Materials/M_MAT_road',
    'BO_PitRim_W': '/Game/Plymouth/Materials/M_MAT_road',
    'BO_PitRim_N': '/Game/Plymouth/Materials/M_MAT_road',
    'BO_PitRim_S': '/Game/Plymouth/Materials/M_MAT_road',
    'BO_PitRim_E1': '/Game/Plymouth/Materials/M_MAT_road',
    'BO_PitRim_E2': '/Game/Plymouth/Materials/M_MAT_road',
}

out = {'fixed': [], 'failed': [], 'saved': False, 'status': 'FAIL'}
try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        try:
            lbl = a.get_actor_label()
        except Exception:
            continue
        if lbl not in FIXES:
            continue
        mat_path = FIXES[lbl]
        mat = unreal.EditorAssetLibrary.load_asset(mat_path)
        if mat is None:
            out['failed'].append({'label': lbl, 'reason': 'mat load fail ' + mat_path})
            continue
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
        if comp is None:
            out['failed'].append({'label': lbl, 'reason': 'no static mesh comp'})
            continue
        try:
            comp.set_material(0, mat)
            out['fixed'].append({'label': lbl, 'mat': mat_path})
        except Exception as e:
            out['failed'].append({'label': lbl, 'reason': repr(e)})
    try:
        unreal.EditorLevelLibrary.save_current_level()
        out['saved'] = True
    except Exception as e:
        out['save_err'] = repr(e)
    out['status'] = 'OK' if (len(out['fixed']) == len(FIXES) and out['saved']) else 'PARTIAL'
except Exception as e:
    out['error'] = repr(e)

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
unreal.log('PILLAR_PIT_MATFIX status=%s fixed=%d failed=%d saved=%s'
           % (out['status'], len(out['fixed']), len(out['failed']), out['saved']))
# fresh readback verify (same-session cache can lie; re-read the slots)
try:
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        try:
            lbl = a.get_actor_label()
        except Exception:
            continue
        if lbl in FIXES:
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
            m = comp.get_material(0) if comp else None
            unreal.log('[VERIFY] %s mat0=%s' % (lbl, m.get_name() if m else '<none>'))
except Exception as e:
    unreal.log('verify failed %r' % (e,))
# quit cleanly — a commandlet that loads the map and does NOT call
# quit_editor() leaves a zombie UnrealEditor-Cmd holding the .umap, which
# blocks the NEXT commandlet's save with MoveFile Error 32 (sharing violation).
try:
    unreal.SystemLibrary.quit_editor()
except Exception:
    pass