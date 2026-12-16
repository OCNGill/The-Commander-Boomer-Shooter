"""assign_raw_fallback.py — LAST RESORT: assign the PROVEN raw XCOM bestiary
materials directly to WRAITH07 slots (index order). These render in-game today
(bestiary creatures: brown chitin, gray armor, emissive accents). If micfix v8's
ambient-kill still leaves figures white, this guarantees a colored, shaded,
game-ready character. Identity compromise: rust->accent, visor/LED->emissive.
Backpack keeps its WORKING yellow MIC.

Run: UnrealEditor-Cmd -run=pythonscript -script=assign_raw_fallback.py -nullrhi ...
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'raw_fallback_report.json')
WRA_MESH = '/Game/Characters/WRAITH07/WRAITH07_Mesh.WRAITH07_Mesh'
B = '/Game/Enemies/BESTIARY/'

# index-order slot map (proven FBX order) -> PROVEN per-creature MICs
# (probe_creature_mats: the rendering bestiary creatures carry BESTIARY_<name>_*
# MICs — NOT the legacy XCOM_* assets, one of which renders WHITE).
# Bulwark set FULLY confirmed in probe output (PLATE/CHITIN/PLATE_OXBLOOD/
# PLATE_DARK/ACCENT_EMISSIVE) — using it for every slot to avoid unverified paths.
B_BUL = B + 'BESTIARY_Bulwark_'
SLOT_MATERIALS = [
    ('MAT_undersuit', B_BUL + 'CHITIN.BESTIARY_Bulwark_CHITIN'),                    # brown chitin
    ('MAT_armor_dark', B_BUL + 'CHITIN.BESTIARY_Bulwark_CHITIN'),                   # brown chitin
    ('MAT_hose', B_BUL + 'PLATE_DARK.BESTIARY_Bulwark_PLATE_DARK'),                 # dark gray
    ('MAT_visor_red', B_BUL + 'ACCENT_EMISSIVE.BESTIARY_Bulwark_ACCENT_EMISSIVE'),  # glow
    ('MAT_metal', B_BUL + 'PLATE.BESTIARY_Bulwark_PLATE'),                          # gray plate
    ('MAT_cyan_led', B_BUL + 'ACCENT_EMISSIVE.BESTIARY_Bulwark_ACCENT_EMISSIVE'),   # glow
    ('MAT_backpack_yellow', None),  # KEEP the working yellow MIC
    ('MAT_armor_rust', B_BUL + 'PLATE_OXBLOOD.BESTIARY_Bulwark_PLATE_OXBLOOD'),     # dark red
    ('MAT_coat', B_BUL + 'PLATE_DARK.BESTIARY_Bulwark_PLATE_DARK'),                 # dark gray coat
    ('MAT_stripe_red', B_BUL + 'PLATE_OXBLOOD.BESTIARY_Bulwark_PLATE_OXBLOOD'),     # dark red
]


def L(m):
    unreal.log('[RAWFB] ' + str(m))


def main():
    report = {'assigned': [], 'status': 'FAIL'}
    try:
        mesh = unreal.EditorAssetLibrary.load_asset(WRA_MESH)
        if mesh is None:
            raise RuntimeError('mesh load failed')
        n = 0
        for i, (name, path) in enumerate(SLOT_MATERIALS):
            if path is None:
                report['assigned'].append('slot%d:%s:KEEP_MIC' % (i, name))
                continue
            try:
                mat = unreal.EditorAssetLibrary.load_asset(path)
                if mat is None:
                    report['assigned'].append('slot%d:%s:MAT-NONE' % (i, name))
                    continue
                mesh.set_material(i, mat)
                n += 1
                report['assigned'].append('slot%d:%s->%s' % (i, name, mat.get_name()))
            except Exception as e:
                report['assigned'].append('slot%d:%s:fail:%r' % (i, name, e))
        # forced save (struct-mutation-does-not-dirty lesson)
        try:
            mesh.modify()
        except Exception:
            pass
        res = unreal.EditorAssetLibrary.save_asset(WRA_MESH, only_if_is_dirty=False)
        report['save'] = str(res)
        report['status'] = 'OK' if n >= 8 else 'PARTIAL'
        L('assigned %d slots, save=%s, status=%s' % (n, res, report['status']))
    except Exception as e:
        report['error'] = repr(e)
        L('FAIL: %r' % (e,))
        unreal.log(traceback.format_exc())
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, 'w') as fh:
            json.dump(report, fh, indent=2)
        L('report: %s' % REPORT)
    except Exception as e:
        L('report write failed: %r' % (e,))
    L('SUMMARY status=%s' % report['status'])


main()
