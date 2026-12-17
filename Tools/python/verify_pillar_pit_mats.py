"""verify_pillar_pit_mats.py — FRESH-PROCESS readback of the 7 pillar/pit
actors' slot-0 materials. The persistence law: same-session set+save reports
can be cache-stale; only a fresh process loading the saved .umap sees truth.
quit_editor() at the end so we do not leave a zombie holding the .umap."""
import unreal, os, json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'pillar_pit_verify.json')
MAP = '/Game/Maps/M_Blockout01'
WATCH = ['BO_Pillar_Center', 'BO_PitFloor', 'BO_PitRim_W', 'BO_PitRim_N',
         'BO_PitRim_S', 'BO_PitRim_E1', 'BO_PitRim_E2']

out = {'read': [], 'status': 'FAIL'}
try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        try:
            lbl = a.get_actor_label()
        except Exception:
            continue
        if lbl not in WATCH:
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
        m = comp.get_material(0) if comp else None
        out['read'].append({'label': lbl, 'mat0': m.get_name() if m else '<none>'})
    out['status'] = 'OK' if len(out['read']) == len(WATCH) else 'PARTIAL'
except Exception as e:
    out['error'] = repr(e)

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
try:
    unreal.SystemLibrary.quit_editor()
except Exception:
    pass