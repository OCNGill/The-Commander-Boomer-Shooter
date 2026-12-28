"""verify_identity_place.py — READ-ONLY fresh-process readback of the harbor kit placement.

Asserts all 9 IDN_ actors exist with correct material slot 0; never saves.
"""
import time
import unreal

MAP = '/Game/Maps/M_Blockout01'

EXPECT = {
    'IDN_Shore_Pad': 'M_MAT_ground_dirt',
    'IDN_Lighthouse': 'M_MAT_building_plaster',
    'IDN_Dock_A': 'M_MAT_building_wood',
    'IDN_Dock_B': 'M_MAT_building_wood',
    'IDN_Dock_C': 'M_MAT_building_wood',
    'IDN_Seawall_N': 'M_MAT_seawall_mossy',
    'IDN_Seawall_S': 'M_MAT_seawall_mossy',
    'IDN_FishShack': 'M_MAT_building_wood',
    'IDN_Props_Tray': 'M_MAT_building_wood',
}


def L(m):
    unreal.log('[IDNVERIFY] ' + str(m))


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
    ok = True
    found = {}
    for a in actors:
        lbl = a.get_actor_label()
        if lbl in EXPECT:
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
            loc = a.get_actor_location()
            found[lbl] = {'mat': m0, 'loc': [round(loc.x), round(loc.y), round(loc.z)]}
    for lbl, want in sorted(EXPECT.items()):
        rec = found.get(lbl)
        if rec is None:
            L('MISSING %s' % lbl)
            ok = False
        elif want not in rec['mat']:
            L('MAT MISMATCH %s: got %s want %s' % (lbl, rec['mat'], want))
            ok = False
        else:
            L('OK %s mat=%s loc=%s' % (lbl, rec['mat'], rec['loc']))
    L('RESULT idn_place verify found=%d expected=%d pass=%s'
      % (len(found), len(EXPECT), 'TRUE' if ok else 'FALSE'))
except Exception as e:
    L('FATAL %r' % e)
    L('RESULT idn_place verify pass=FALSE')
