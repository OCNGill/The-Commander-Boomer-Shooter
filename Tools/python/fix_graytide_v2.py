"""fix_graytide_v2.py — Graytide white-render fix, PROVEN persistence pattern.

Run-1 lesson: set_editor_property on static_materials struct entries +
writeback was a NO-OP on disk (fresh-process probe read the old Graytide
material names back). The density import's pattern is the proven one: hold
resolved TARGET assets in a list, writeback the struct array, then
mesh.set_material(i, resolved_target) per slot, modify(), forced save.

Swap map (Graytide slot -> proven COLORED Bulwark MIC set, verified in the
packaged build by round-025 shot_00 mechas):
  PLATE            -> BESTIARY_Bulwark_PLATE
  CHITIN           -> BESTIARY_Bulwark_CHITIN
  CHITIN_BONE      -> BESTIARY_Bulwark_PLATE_OXBLOOD  (identity accent)
  PLATE_DARK       -> BESTIARY_Bulwark_PLATE_DARK
  ACCENT_EMISSIVE  -> BESTIARY_Bulwark_ACCENT_EMISSIVE

Verification is a SEPARATE fresh-process probe (probe_graytide_slots.py) —
same-session verify is cache-stale (run-1 proved it).
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'graytide_matfix_v2_report.json')
B = '/Game/Enemies/BESTIARY/'
MESH = B + 'BESTIARY_Graytide.BESTIARY_Graytide'

SWAP = {
    'BESTIARY_Graytide_PLATE':           B + 'BESTIARY_Bulwark_PLATE.BESTIARY_Bulwark_PLATE',
    'BESTIARY_Graytide_CHITIN':          B + 'BESTIARY_Bulwark_CHITIN.BESTIARY_Bulwark_CHITIN',
    'BESTIARY_Graytide_CHITIN_BONE':     B + 'BESTIARY_Bulwark_PLATE_OXBLOOD.BESTIARY_Bulwark_PLATE_OXBLOOD',
    'BESTIARY_Graytide_PLATE_DARK':      B + 'BESTIARY_Bulwark_PLATE_DARK.BESTIARY_Bulwark_PLATE_DARK',
    'BESTIARY_Graytide_ACCENT_EMISSIVE': B + 'BESTIARY_Bulwark_ACCENT_EMISSIVE.BESTIARY_Bulwark_ACCENT_EMISSIVE',
}


def L(m):
    unreal.log('[MATFIX2] ' + str(m))


def main():
    report = {'status': 'FAIL'}
    try:
        mesh = unreal.EditorAssetLibrary.load_asset(MESH)
        if mesh is None:
            raise RuntimeError('mesh load None')
        slots = mesh.get_editor_property('static_materials')
        # 1. resolve targets FIRST (loaded asset objects, held in a list)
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
        # 2. writeback struct array (belt)
        try:
            mesh.set_editor_property('static_materials', slots)
        except Exception as e:
            plan.append('writeback-fail:%r' % (e,))
        # 3. set_material per slot with RESOLVED targets (braces — proven path)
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
        report['status'] = 'OK' if (swapped == 5 and setok == 5 and res == 'True') else 'PARTIAL'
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
    L('MATFIX2_DONE status=%s' % report['status'])


main()