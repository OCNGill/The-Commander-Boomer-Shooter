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

# index-order slot map (proven FBX order) -> raw proven material
SLOT_MATERIALS = [
    ('MAT_undersuit', B + 'XCOM_Chitin_Dark.XCOM_Chitin_Dark'),
    ('MAT_armor_dark', B + 'XCOM_Chitin_Dark.XCOM_Chitin_Dark'),
    ('MAT_hose', B + 'XCOM_Chitin_Mid.XCOM_Chitin_Mid'),
    ('MAT_visor_red', B + 'XCOM_Chryssalid_ACCENT_EMISSIVE.XCOM_Chryssalid_ACCENT_EMISSIVE'),
    ('MAT_metal', B + 'XCOM_Armor_Plate.XCOM_Armor_Plate'),
    ('MAT_cyan_led', B + 'XCOM_Chryssalid_ACCENT_EMISSIVE.XCOM_Chryssalid_ACCENT_EMISSIVE'),
    ('MAT_backpack_yellow', None),  # KEEP the working yellow MIC
    ('MAT_armor_rust', B + 'XCOM_Armor_Accent.XCOM_Armor_Accent'),
    ('MAT_coat', B + 'XCOM_Chitin_Dark.XCOM_Chitin_Dark'),
    ('MAT_stripe_red', B + 'XCOM_Armor_Accent.XCOM_Armor_Accent'),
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
