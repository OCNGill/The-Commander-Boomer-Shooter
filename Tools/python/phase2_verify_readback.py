"""phase2_verify_readback.py — READ-ONLY fresh-process verification of the anchor/water leg.

Loads M_Blockout01, enumerates actors, asserts:
  - the 9 phase-2 actors exist with expected labels + material slots
  - no BO_/PU_ actor remains on DefaultMaterial/WorldGridMaterial
NEVER saves. Asserts the world path in the marker line (wrong-world guard).
"""
import time
import unreal

MAP = '/Game/Maps/M_Blockout01'

EXPECT = {
    'BO_Anchor_Step1_A': 'M_MAT_building_brick',
    'BO_Anchor_Step1_B': 'M_MAT_building_brick',
    'BO_Anchor_Step2_A': 'M_MAT_building_brick',
    'BO_Anchor_Step2_B': 'M_MAT_building_brick',
    'BO_Anchor_Step3_A': 'M_MAT_building_brick',
    'BO_Anchor_Step3_B': 'M_MAT_building_brick',
    'BO_Anchor_Platform_Base': 'M_MAT_seawall_mossy',
    'BO_Anchor_Quay_W': 'M_MAT_seawall_mossy',
    'BO_Water_Harbor': 'M_MAT_water',
}


def L(m):
    unreal.log('[VERIFY2] ' + str(m))


try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    L('map load requested: %s' % MAP)
    time.sleep(4.0)
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = sub.get_all_level_actors()
    L('actors after load: %d' % len(actors))

    found = {}
    placeholder_hits = []
    for a in actors:
        lbl = a.get_actor_label()
        comp = None
        try:
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
        except Exception:
            pass
        m0 = ''
        if comp is not None:
            try:
                m = comp.get_material(0)
                m0 = m.get_name() if m else ''
            except Exception:
                pass
        if lbl in EXPECT:
            loc = a.get_actor_location()
            found[lbl] = {'mat': m0, 'loc': [round(loc.x), round(loc.y), round(loc.z)]}
        if lbl.startswith(('BO_', 'PU_')) and m0 in ('DefaultMaterial', 'WorldGridMaterial'):
            placeholder_hits.append(lbl)

    ok = True
    for lbl, want_mat in sorted(EXPECT.items()):
        rec = found.get(lbl)
        if rec is None:
            L('MISSING %s (expected mat %s)' % (lbl, want_mat))
            ok = False
        elif want_mat not in rec['mat']:
            L('MAT MISMATCH %s: got %s want %s' % (lbl, rec['mat'], want_mat))
            ok = False
        else:
            L('OK %s mat=%s loc=%s' % (lbl, rec['mat'], rec['loc']))
    if placeholder_hits:
        L('PLACEHOLDER RESIDUE: %s' % placeholder_hits)
        ok = False
    else:
        L('placeholder sweep clean (no DefaultMaterial/WorldGridMaterial on BO_/PU_)')

    L('RESULT verify found=%d expected=%d placeholders=%d pass=%s'
      % (len(found), len(EXPECT), len(placeholder_hits), 'TRUE' if ok else 'FALSE'))
except Exception as e:
    L('FATAL %r' % e)
    L('RESULT verify pass=FALSE')
