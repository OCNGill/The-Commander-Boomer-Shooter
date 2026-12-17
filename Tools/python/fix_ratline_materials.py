"""fix_ratline_materials.py — Ratline white-render fix (graytide-v2 pattern).

Round-026 forensics (zoom-identified): the standing white figure with boxy
skull+snout, rib plates, and rod+sphere-knob pistol IS the Ratline (corpse of
type-1 ...371, 3.7s post-death — corpses persist standing-ish). Graytide's
identical fix CONFIRMED colored in the same package (shot_01 type-0 target:
dark olive chitin + oxblood + yellow-green emissive). Drifter (teal) and
Harrower (tan) render colored (round-025 shot_02). White set = {Graytide,
Ratline} — same MIC family, cook-side tint break; swap to proven renderers.

Map: Ratline's 5 slots -> Harrower's 5 MICs (IDENTICAL slot names, 1:1):
  PLATE / CHITIN / PLATE_DARK / CHITIN_BONE / ACCENT_EMISSIVE
Harrower MICs are proven colored in-package (round-025 shot_02 tan figure).
Identity cost: Ratline wears Harrower's tan-chitin palette; distinct from
Graytide's Bulwark olive/oxblood. Proper tints = follow-up job.

Persistence pattern (proven twice): resolve targets FIRST, set_material(i,
target) per slot, modify(), forced save. Verify = FRESH-PROCESS probe.
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'ratline_matfix_report.json')
B = '/Game/Enemies/BESTIARY/'
MESH = B + 'BESTIARY_Ratline.BESTIARY_Ratline'

SWAP = {
    'BESTIARY_Ratline_PLATE':           B + 'BESTIARY_Harrower_PLATE.BESTIARY_Harrower_PLATE',
    'BESTIARY_Ratline_CHITIN':          B + 'BESTIARY_Harrower_CHITIN.BESTIARY_Harrower_CHITIN',
    'BESTIARY_Ratline_PLATE_DARK':      B + 'BESTIARY_Harrower_PLATE_DARK.BESTIARY_Harrower_PLATE_DARK',
    'BESTIARY_Ratline_CHITIN_BONE':     B + 'BESTIARY_Harrower_CHITIN_BONE.BESTIARY_Harrower_CHITIN_BONE',
    'BESTIARY_Ratline_ACCENT_EMISSIVE': B + 'BESTIARY_Harrower_ACCENT_EMISSIVE.BESTIARY_Harrower_ACCENT_EMISSIVE',
}


def L(m):
    unreal.log('[MATFIXR] ' + str(m))


def main():
    report = {'status': 'FAIL'}
    try:
        mesh = unreal.EditorAssetLibrary.load_asset(MESH)
        if mesh is None:
            raise RuntimeError('mesh load None')
        slots = mesh.get_editor_property('static_materials')
        resolved = []
        plan = []
        for i, s in enumerate(slots):
            try:
                mi = s.get_editor_property('material_interface')
                nm = mi.get_name() if mi else ''
            except Exception:
                nm = ''
            tpath = SWAP.get(nm)
            if not tpath:
                plan.append('slot%d:%s:SKIP' % (i, nm))
                resolved.append(None)
                continue
            target = unreal.EditorAssetLibrary.load_asset(tpath)
            if target is None:
                plan.append('slot%d:%s:TARGET-NONE' % (i, nm))
                resolved.append(None)
                continue
            plan.append('slot%d:%s->%s' % (i, nm, target.get_name()))
            resolved.append(target)
        try:
            mesh.set_editor_property('static_materials', slots)
        except Exception as e:
            plan.append('writeback-fail:%r' % (e,))
        for i, target in enumerate(resolved):
            if target is None:
                continue
            try:
                mesh.set_material(i, target)
                plan.append('slot%d:set_material-ok' % i)
            except Exception as e:
                plan.append('slot%d:set_material-FAIL:%r' % (i, e))
        mesh.modify()
        res = unreal.EditorAssetLibrary.save_asset(MESH, only_if_is_dirty=False)
        report['save'] = str(res)
        report['plan'] = plan
        swapped = sum(1 for p in plan if '->' in p)
        setok = sum(1 for p in plan if 'set_material-ok' in p)
        report['swapped'] = swapped
        report['set_material_ok'] = setok
        L('plan=%s save=%s swapped=%d setok=%d' % (plan, res, swapped, setok))
        report['status'] = 'OK' if (swapped == 5 and setok == 5) else 'PARTIAL'
    except Exception as e:
        report['error'] = repr(e)
        L('FAIL: %r' % (e,))
        unreal.log(traceback.format_exc())
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, 'w') as f:
            json.dump(report, f, indent=2)
        L('report %s' % REPORT)
    except Exception as e:
        L('report write failed: %r' % (e,))
    L('MATFIXR_DONE status=%s' % report['status'])


main()